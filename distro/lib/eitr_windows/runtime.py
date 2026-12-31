"""Container lifecycle, log-based status parsing and 15-minute idle shutdown."""
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time

from eitr_i18n import tr
from .config import (
    CONTAINER_NAME,
    DEFAULT_IDLE_MINUTES,
    PROJECT_NAME,
    RDP_HOST,
    RDP_PORT,
    WEB_PORT,
    compose_path,
    data_dir,
    idle_path,
    installing_marker,
    is_installed,
    load_config,
    pending_marker,
    sync_compose,
    write_private,
)
from .preflight import check_docker, check_kvm

IDLE_TIMER = "eitr-windows-idle.timer"

_ERROR_PATTERN = re.compile(
    r"(?:\bERROR:|KVM acceleration not available|Failed to download|"
    r"Not enough free space|Cannot open /dev/kvm|Could not allocate)",
    re.IGNORECASE,
)
_BOOTED_PATTERN = re.compile(
    r"(?:Windows started successfully|You can now view the screen)",
    re.IGNORECASE,
)
_BOOTING_PATTERN = re.compile(r"(?:Booting Windows|Starting Windows|Starting QEMU)", re.IGNORECASE)
_INSTALL_PATTERN = re.compile(
    r"(?:Downloading|Requesting Windows|Extracting|Building Windows|"
    r"Adding drivers|Creating a \d+[GM] growable disk|Installing Windows|Preparing)",
    re.IGNORECASE,
)
_PERCENT_PATTERN = re.compile(r"\b(\d{1,3})(?:\.\d+)?%")


def notify(title, body, runner=subprocess.run, which=shutil.which):
    if not which("notify-send"):
        return
    try:
        runner(["notify-send", "-a", "Windows", title, body], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        pass


def compose_command(action, base=None):
    return [
        "docker",
        "compose",
        "-f",
        str(compose_path(base)),
        "-p",
        PROJECT_NAME,
        *action,
    ]


_TERMINAL_ESCAPE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def parse_install_log(log_text):
    """Extract phase, progress percentage and detail from dockur/windows container logs."""
    plain = _TERMINAL_ESCAPE.sub("", log_text or "")
    lines = [line.strip().lstrip("❯").strip() for line in plain.splitlines() if line.strip()]
    for line in reversed(lines):
        if _ERROR_PATTERN.search(line):
            return {"phase": "error", "detail": line, "progress": None}
        if _BOOTED_PATTERN.search(line):
            return {"phase": "booted", "detail": line, "progress": 100}
        if _BOOTING_PATTERN.search(line):
            return {"phase": "booting", "detail": line, "progress": None}
        if _INSTALL_PATTERN.search(line):
            match = _PERCENT_PATTERN.search(line)
            progress = min(100, int(match.group(1))) if match else None
            return {"phase": "installing", "detail": line, "progress": progress}
        match = _PERCENT_PATTERN.search(line)
        if match:
            return {"phase": "installing", "detail": line, "progress": min(100, int(match.group(1)))}
    return {"phase": "unknown", "detail": lines[-1] if lines else "", "progress": None}


# TPKT header and X.224 Connection Request with an RDP negotiation request (TLS and
# CredSSP). Docker's port proxy accepts TCP before Windows listens, so
# only an X.224 Connection Confirm from the server proves RDP is ready.
RDP_CONNECTION_REQUEST = bytes.fromhex("030000130ee000000000000100080003000000")


def probe_rdp(host=RDP_HOST, port=RDP_PORT, timeout=2.0):
    try:
        with socket.create_connection((host, port), timeout=timeout) as connection:
            connection.sendall(RDP_CONNECTION_REQUEST)
            reply = connection.recv(64)
    except OSError:
        return False
    return len(reply) >= 6 and reply[0] == 0x03 and reply[5] & 0xF0 == 0xD0


def container_state(runner=subprocess.run):
    try:
        result = runner(
            ["docker", "inspect", "--format", "{{.State.Status}}|{{.State.ExitCode}}|{{.State.Error}}", CONTAINER_NAME],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError) as error:
        return "docker_error", 1, str(error)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        lowered = detail.lower()
        if "no such object" in lowered or "no such container" in lowered:
            return "absent", 0, ""
        return "docker_error", result.returncode, detail
    parts = (result.stdout.strip().split("|", 2) + ["", "", ""])[:3]
    try:
        exit_code = int(parts[1]) if parts[1] else 0
    except ValueError:
        exit_code = 1
    return parts[0], exit_code, parts[2]


def _container_logs(runner=subprocess.run, tail=200):
    try:
        result = runner(
            ["docker", "logs", "--tail", str(tail), CONTAINER_NAME],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return (result.stdout or "") + "\n" + (result.stderr or "")
    except (OSError, subprocess.SubprocessError):
        return ""


def get_status(base=None, runner=subprocess.run, rdp_probe=None, which=shutil.which):
    root = Path(base) if base else data_dir()
    base_info = {
        "state": "not_installed",
        "detail": "",
        "progress": None,
        "installed": False,
        "web_url": f"http://{RDP_HOST}:{WEB_PORT}",
        "rdp_address": f"{RDP_HOST}:{RDP_PORT}",
    }
    if not is_installed(root):
        return base_info

    settings = load_config(root)
    base_info.update({
        "installed": True,
        "edition": settings["edition"],
        "ram_gb": settings["ram_gb"],
        "cores": settings["cores"],
        "disk_gb": settings["disk_gb"],
        "username": settings["username"],
        "shared_dir": settings["shared_dir"],
        "idle_minutes": settings.get("idle_minutes", DEFAULT_IDLE_MINUTES),
        "pending": pending_marker(root).exists(),
        "remoteapp_enabled": bool(settings.get("remoteapp_enabled", False)),
    })

    docker_state, exit_code, error_text = container_state(runner=runner)
    if docker_state == "docker_error":
        docker = check_docker(runner=runner, which=which)
        base_info["state"] = "error"
        base_info["detail"] = docker.reason if not docker.ok else error_text
        return base_info
    if docker_state == "absent":
        base_info["state"] = "stopped"
        return base_info
    if docker_state != "running":
        if exit_code not in (0, 143):
            parsed = parse_install_log(_container_logs(runner=runner))
            base_info["state"] = "error"
            base_info["detail"] = error_text or parsed["detail"] or tr("Container exited with code {code}.", code=exit_code)
        else:
            base_info["state"] = "stopped"
        return base_info

    logs = _container_logs(runner=runner)
    parsed = parse_install_log(logs)
    if parsed["phase"] == "error":
        base_info["state"] = "error"
        base_info["detail"] = parsed["detail"]
        return base_info

    rdp_ready = (rdp_probe or probe_rdp)()
    marker = installing_marker(root)
    if rdp_ready:
        marker.unlink(missing_ok=True)
        base_info["state"] = "running"
        base_info["progress"] = 100
        return base_info

    if marker.exists() or parsed["phase"] == "installing":
        base_info["state"] = "installing"
        base_info["progress"] = parsed["progress"]
        base_info["detail"] = parsed["detail"] or tr("Installing Windows (view progress at {url}).", url=base_info["web_url"])
        return base_info

    base_info["state"] = "starting"
    base_info["detail"] = parsed["detail"] or tr("Starting Windows...")
    return base_info


def enable_idle_timer(runner=subprocess.run):
    try:
        runner(["systemctl", "--user", "enable", "--now", IDLE_TIMER], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        pass


def disable_idle_timer(runner=subprocess.run):
    try:
        runner(["systemctl", "--user", "disable", "--now", IDLE_TIMER], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        pass


def _write_idle_state(state_data, base=None):
    write_private(idle_path(base), json.dumps(state_data, indent=2) + "\n")


def _read_idle_state(base=None):
    path = idle_path(base)
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def record_active(base=None, now=None):
    stamp = time.time() if now is None else now
    _write_idle_state({"last_active": stamp, "idle_since": None}, base)


def start_vm(base=None, runner=subprocess.run, which=shutil.which, kvm_device=Path("/dev/kvm"), now=None):
    root = Path(base) if base else data_dir()
    if not is_installed(root):
        raise RuntimeError(tr("Windows is not set up yet. Run eitr-windows install first."))
    kvm_ok, kvm_message = check_kvm(kvm_device)
    if not kvm_ok:
        raise RuntimeError(kvm_message)
    docker = check_docker(runner=runner, which=which)
    if not docker.ok:
        raise RuntimeError(docker.reason)
    if container_state(runner=runner)[0] != "running":
        # compose.yml may differ from the running container (the install-time console port,
        # resources saved while Windows ran), so only a stopped container picks it up; starting
        # a running Windows never recreates it, and pending resources wait for that start.
        sync_compose(root)
        result = runner(compose_command(["up", "-d"], root), capture_output=True, text=True, timeout=180)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "").strip()
            raise RuntimeError(tr("Could not start Windows: {detail}", detail=detail))
        pending_marker(root).unlink(missing_ok=True)
    enable_idle_timer(runner=runner)
    record_active(root, now=now)


def stop_vm(base=None, runner=subprocess.run):
    root = Path(base) if base else data_dir()
    if not is_installed(root):
        return
    result = runner(compose_command(["stop"], root), capture_output=True, text=True, timeout=150)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(tr("Could not stop Windows: {detail}", detail=detail))
    idle_path(root).unlink(missing_ok=True)


def idle_check(
    base=None,
    now=None,
    runner=subprocess.run,
    rdp_probe=None,
    session_probe=None,
    notifier=notify,
    which=shutil.which,
):
    from .rdp import has_active_rdp_session
    from .remoteapp import has_live_tracked_session

    root = Path(base) if base else data_dir()
    if not is_installed(root):
        return "not_installed"
    settings = load_config(root)
    idle_minutes = int(settings.get("idle_minutes", DEFAULT_IDLE_MINUTES))
    current = get_status(root, runner=runner, rdp_probe=rdp_probe, which=which)
    stamp = time.time() if now is None else now

    if current["state"] == "installing":
        record_active(root, now=stamp)
        return "installing"
    if current["state"] not in ("running", "starting"):
        idle_path(root).unlink(missing_ok=True)
        return "stopped"

    if session_probe is not None:
        active = session_probe()
    else:
        active = has_active_rdp_session() or has_live_tracked_session(root)
    if active:
        record_active(root, now=stamp)
        return "active"

    record = _read_idle_state(root)
    idle_since = record.get("idle_since")
    if idle_since is None:
        _write_idle_state({"last_active": record.get("last_active", stamp), "idle_since": stamp}, root)
        return "idle_waiting"
    if stamp - float(idle_since) >= idle_minutes * 60:
        stop_vm(root, runner=runner)
        notifier(
            tr("Windows stopped"),
            tr("Stopped after {minutes} minutes with no active desktop session.", minutes=idle_minutes),
        )
        return "stopped_idle"
    return "idle_waiting"
