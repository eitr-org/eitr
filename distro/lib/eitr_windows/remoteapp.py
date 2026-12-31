"""FreeRDP 3 RemoteApp launch, session conflict tracking and guest app discovery runner."""
from contextlib import suppress
import json
import os
from pathlib import Path
import secrets
import shutil
import signal
import subprocess
import time

from eitr_i18n import tr
from . import agent, workarea
from .apps import (
    DISCOVERY_DIR_REL,
    DISCOVERY_SCRIPT_REL,
    DRIVE_SHARE_NAME,
    parse_discovery_json,
    sessions_path,
    sync_remoteapp_enabled,
    translate_linux_path,
)
from .launchers import find_app, store_discovered_apps
from .shared_folder import clear_shared_dir, eitr_folder, write_shared_file
from .config import (
    RDP_HOST,
    RDP_PORT,
    data_dir,
    is_installed,
    load_config,
    read_password,
    write_private,
)
from .rdp import (
    launch_freerdp_argv,
    wait_for_rdp,
)
from .runtime import get_status, notify, record_active, start_vm

POWERSHELL_EXE = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
# FreeRDP's SDL client connects for RemoteApp but never maps the app windows (its RAIL
# support is experimental), so single apps always use the X11 client.
REMOTEAPP_CLIENT = "xfreerdp3"
EITR_CLIENT = "/usr/lib/eitr/freerdp/xfreerdp3-eitr"


def remoteapp_binary(which=shutil.which):
    if which(EITR_CLIENT):
        return EITR_CLIENT
    if not which(REMOTEAPP_CLIENT):
        raise RuntimeError(tr("Windows apps need xfreerdp3 from the freerdp package. Install freerdp and try again."))
    return REMOTEAPP_CLIENT


DISCOVERY_SCRIPT_SOURCE = Path(__file__).with_name("discover-apps.ps1")


def _pid_is_freerdp(pid, proc_root=Path("/proc")):
    if not isinstance(pid, int) or pid <= 0:
        return False
    cmdline = Path(proc_root) / str(pid) / "cmdline"
    try:
        raw = cmdline.read_bytes()
    except OSError:
        return False
    if not raw:
        return False
    argv0 = raw.split(b"\x00", 1)[0].decode("utf-8", errors="ignore")
    return "freerdp" in Path(argv0).name.lower()


def load_sessions(base=None, pid_probe=None):
    """Load tracked desktop and RemoteApp FreeRDP sessions, pruning exited processes."""
    probe = pid_probe or _pid_is_freerdp
    path = sessions_path(base)
    if not path.is_file():
        return {"desktop": None, "apps": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"desktop": None, "apps": []}
    if not isinstance(data, dict):
        return {"desktop": None, "apps": []}

    desktop = data.get("desktop")
    if not (isinstance(desktop, dict) and probe(desktop.get("pid"))):
        desktop = None
    live_apps = []
    for entry in data.get("apps") or []:
        if isinstance(entry, dict) and probe(entry.get("pid")):
            live_apps.append(entry)
    return {"desktop": desktop, "apps": live_apps}


def _save_sessions(data, base=None):
    write_private(sessions_path(base), json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def record_session(kind, pid, base=None, app_id="", name="", now=None, pid_probe=None):
    """Record a newly launched desktop or RemoteApp FreeRDP PID."""
    if not isinstance(pid, int) or pid <= 0:
        return
    stamp = time.time() if now is None else now
    current = load_sessions(base, pid_probe=pid_probe)
    if kind == "desktop":
        current["desktop"] = {"pid": pid, "started": stamp}
    else:
        current["apps"] = [entry for entry in current["apps"] if entry.get("pid") != pid]
        current["apps"].append({"pid": pid, "id": app_id, "name": name, "started": stamp})
    _save_sessions(current, base)


def has_live_tracked_session(base=None, pid_probe=None):
    current = load_sessions(base, pid_probe=pid_probe)
    return bool(current["desktop"] or current["apps"])


def terminate_pids(pids, killer=os.kill, pid_probe=None, sleeper=time.sleep, timeout=5.0):
    probe = pid_probe or _pid_is_freerdp
    targets = [pid for pid in pids if isinstance(pid, int) and pid > 0]
    for pid in targets:
        try:
            killer(pid, signal.SIGTERM)
        except OSError:
            pass
    deadline = time.monotonic() + timeout
    while targets and time.monotonic() < deadline:
        targets = [pid for pid in targets if probe(pid)]
        if targets:
            sleeper(0.1)


def _refuse_control_characters(key, value):
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        raise ValueError(f"Control characters are not allowed in RDP option {key}.")


def quote_windows_arg(value):
    """Quote one argument for Windows CommandLineToArgvW when needed."""
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        raise ValueError("Control characters are not allowed in Windows arguments.")
    if value and not any(character in value for character in (' ', '\t', '"')):
        return value
    escaped = value.replace('"', '\\"')
    if escaped.endswith("\\"):
        escaped += "\\"
    return f'"{escaped}"'


def format_windows_cmd(app_args="", win_paths=()):
    parts = []
    if app_args and app_args.strip():
        parts.append(app_args.strip())
    for path in win_paths:
        parts.append(quote_windows_arg(path))
    return " ".join(parts)


def format_remoteapp_arg(exe, name, cmd=""):
    """Build FreeRDP 3's /app: option as tested against xfreerdp3 and Windows 11.

    WinPR splits the value at commas outside double quotes and passes cmd: on with
    its quotes intact, so file arguments keep Windows quoting ("a, b" stays one
    argument). A quoted program: path is not launched at all, so the program path
    is passed bare and one containing a comma is refused; name: is only a label.
    A cmd: value that starts with a quote is rejected by WinPR, so it gets a leading
    space, which Windows ignores when it splits the command line.
    """
    for key, value in (("program", exe), ("name", name), ("cmd", cmd)):
        _refuse_control_characters(key, value)
    if "," in exe or '"' in exe:
        raise ValueError(f"Windows program paths with commas or quotes cannot be opened as apps: {exe}")
    label = " ".join(name.replace(",", " ").replace('"', "").split()) or "Windows app"
    parts = [f"program:{exe}", f"name:{label}"]
    if cmd:
        parts.append(f"cmd: {cmd}" if cmd.startswith('"') else f"cmd:{cmd}")
    return "/app:" + ",".join(parts)


def freerdp_remoteapp_command(
    settings,
    exe,
    name,
    cmd="",
    app_id="",
    client="sdl-freerdp3",
    interactive=True,
):
    argv = [
        client,
        f"/v:{RDP_HOST}:{RDP_PORT}",
        f"/u:{settings['username']}",
        "/d:",
        "/from-stdin:force",
    ]
    if client in ("sdl-freerdp3", REMOTEAPP_CLIENT, EITR_CLIENT):
        wm_class = f"eitr-windows-app-{app_id}" if app_id else "eitr-windows-app"
        argv.append(f"/wm-class:{wm_class}")
    argv.extend([
        "-decorations",
        format_remoteapp_arg(exe, name, cmd=cmd),
        "/cert:tofu",
        "/auth-pkg-list:!kerberos",
        "/log-level:WARN",
        "+dynamic-resolution",
        "/clipboard",
        f"/drive:{DRIVE_SHARE_NAME},{settings['shared_dir']}",
    ])
    if interactive:
        argv.extend([
            "/sound:sys:pulse",
            "+auto-reconnect",
        ])
    return argv


def _ensure_remoteapp_ready(root):
    if not is_installed(root):
        raise RuntimeError(tr("Windows is not set up yet. Run eitr-windows install first."))
    if not sync_remoteapp_enabled(root):
        raise RuntimeError(
            tr("Windows apps (RemoteApp) is not enabled in Windows yet. Run 'eitr-windows apps enable' first.")
        )


def _check_desktop_conflict(root, close_desktop=False, pid_probe=None, killer=os.kill, sleeper=time.sleep, notifier=None):
    sessions = load_sessions(root, pid_probe=pid_probe)
    desktop = sessions.get("desktop")
    if not desktop:
        return
    if close_desktop:
        terminate_pids([desktop["pid"]], killer=killer, pid_probe=pid_probe, sleeper=sleeper)
        sessions["desktop"] = None
        _save_sessions(sessions, root)
        return
    message = tr(
        "A full Windows desktop session is already open. Close the Windows desktop window first, "
        "or pass --close-desktop to switch to app windows."
    )
    if notifier is not None:
        notifier(tr("Windows desktop is open"), message)
    raise RuntimeError(message)


def open_remoteapp(
    app_id,
    files=(),
    base=None,
    close_desktop=False,
    runner=subprocess.run,
    popen=subprocess.Popen,
    rdp_probe=None,
    which=shutil.which,
    notifier=notify,
    kvm_device=Path("/dev/kvm"),
    wait_timeout=120,
    sleeper=time.sleep,
    pid_probe=None,
    killer=os.kill,
):
    root = Path(base) if base else data_dir()
    _ensure_remoteapp_ready(root)
    settings = load_config(root)
    app = find_app(app_id, root)
    win_paths = [translate_linux_path(item, settings["shared_dir"]) for item in files]
    cmd = format_windows_cmd(app.get("args", ""), win_paths)

    current = get_status(root, runner=runner, rdp_probe=rdp_probe, which=which)
    if current["state"] == "error":
        raise RuntimeError(current["detail"] or tr("Windows is in an error state."))
    if current["state"] == "installing":
        message = tr("Installation takes 20–40 minutes. Check progress at {url}.", url=current["web_url"])
        notifier(tr("Windows is still installing"), message)
        raise RuntimeError(message)
    if current["state"] == "stopped":
        notifier(tr("Starting Windows..."), tr("Starting Windows to open {app}.", app=app["name"]))
        start_vm(root, runner=runner, which=which, kvm_device=kvm_device)
        if not wait_for_rdp(root, timeout=wait_timeout, rdp_probe=rdp_probe, runner=runner, sleeper=sleeper):
            raise RuntimeError(tr("Timed out waiting for Windows RDP on {address}.", address=current["rdp_address"]))
    elif current["state"] == "starting":
        notifier(tr("Starting Windows..."), tr("Starting Windows to open {app}.", app=app["name"]))
        if not wait_for_rdp(root, timeout=wait_timeout, rdp_probe=rdp_probe, runner=runner, sleeper=sleeper):
            raise RuntimeError(tr("Timed out waiting for Windows RDP on {address}.", address=current["rdp_address"]))

    _check_desktop_conflict(root, close_desktop=close_desktop, pid_probe=pid_probe, killer=killer, sleeper=sleeper, notifier=notifier)

    _refuse_control_characters("cmd", cmd)
    record_active(root)

    def connect(program, command):
        argv = freerdp_remoteapp_command(
            settings, program, app["name"], cmd=command, app_id=app["id"],
            client=remoteapp_binary(which=which),
        )
        # A stale agent can delay reconnection by five seconds.
        workarea.sync()
        process = launch_freerdp_argv(argv, read_password(root), popen=popen, log_name=agent.LOG)
        record_session("app", getattr(process, "pid", None), base=root, app_id=app["id"],
                       name=app["name"], pid_probe=pid_probe)
        return process

    # Dispatch starts the connection itself when no agent is running.
    workarea.sync()
    return agent.dispatch(root, settings["shared_dir"], app["exe"], cmd,
                          lambda: load_sessions(root, pid_probe=pid_probe)["apps"], connect, sleeper)


def refresh_apps(
    base=None,
    close_desktop=False,
    runner=subprocess.run,
    popen=subprocess.Popen,
    rdp_probe=None,
    which=shutil.which,
    timeout=90,
    sleeper=time.sleep,
    pid_probe=None,
    killer=os.kill,
    token_factory=None,
):
    """Run guest PowerShell discovery over RemoteApp, validate JSON and store icons/apps."""
    root = Path(base) if base else data_dir()
    _ensure_remoteapp_ready(root)
    settings = load_config(root)

    current = get_status(root, runner=runner, rdp_probe=rdp_probe, which=which)
    if current["state"] == "error":
        raise RuntimeError(current["detail"] or tr("Windows is in an error state."))
    if current["state"] == "installing":
        raise RuntimeError(tr("Windows is still installing. Refresh apps after installation finishes."))
    if current["state"] == "stopped":
        raise RuntimeError(tr("Windows is stopped. Start Windows first with 'eitr-windows start'."))
    if current["state"] != "running":
        raise RuntimeError(tr("Windows is starting and RDP is not ready yet. Wait a moment and try again."))

    _check_desktop_conflict(root, close_desktop=close_desktop, pid_probe=pid_probe, killer=killer, sleeper=sleeper)

    client = remoteapp_binary(which=which)

    shared = Path(settings["shared_dir"])
    eitr_folder(shared)
    script_dest = shared / DISCOVERY_SCRIPT_REL
    discovery_dir = shared / DISCOVERY_DIR_REL
    clear_shared_dir(discovery_dir)
    discovery_dir.mkdir()
    write_shared_file(script_dest, DISCOVERY_SCRIPT_SOURCE.read_bytes())

    token = token_factory() if token_factory else secrets.token_hex(12)
    win_script = f"\\\\tsclient\\{DRIVE_SHARE_NAME}\\.eitr\\discover-apps.ps1"
    win_out = f"\\\\tsclient\\{DRIVE_SHARE_NAME}\\.eitr\\discovery"
    ps_cmd = (
        f"-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden "
        f"-File {quote_windows_arg(win_script)} -OutputDir {quote_windows_arg(win_out)} -Token {token}"
    )
    argv = freerdp_remoteapp_command(
        settings,
        POWERSHELL_EXE,
        "Eitr App Discovery",
        cmd=ps_cmd,
        app_id="discovery",
        client=client,
        interactive=False,
    )
    password = read_password(root)
    record_active(root)

    done_file = discovery_dir / f"done.{token}"
    error_file = discovery_dir / f"error.{token}"
    output_json = discovery_dir / "apps.json"

    process = launch_freerdp_argv(argv, password, popen=popen, log_name="eitr/windows-apps-rdp.log")
    try:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if done_file.is_file() or error_file.is_file():
                break
            if process.poll() is not None and not output_json.is_file():
                break
            sleeper(0.5)
        if process.poll() is None:
            try:
                process.terminate()
            except OSError:
                pass
        if error_file.is_file():
            detail = error_file.read_text(encoding="utf-8", errors="replace").strip()
            raise RuntimeError(tr("Windows app discovery failed: {detail}", detail=detail or tr("unknown error")))
        if not done_file.is_file() or not output_json.is_file():
            raise RuntimeError(
                tr(
                    "Timed out waiting for Windows app discovery. Sign out of the Windows desktop "
                    "and make sure RemoteApp is enabled in Windows."
                )
            )
        discovered = parse_discovery_json(output_json.read_text(encoding="utf-8"), expected_token=token)
        return store_discovered_apps(discovered, source_icons_dir=discovery_dir / "icons", base=root)
    finally:
        script_dest.unlink(missing_ok=True)
        with suppress(OSError):
            clear_shared_dir(discovery_dir)
