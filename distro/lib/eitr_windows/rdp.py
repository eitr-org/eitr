"""FreeRDP 3 desktop launch, RDP readiness wait and active-session detection."""
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import time
import urllib.request

from eitr_app import app_command
from eitr_i18n import tr
from eitr_paths import code as code_path, config as config_path, state
from .config import (
    RDP_HOST,
    RDP_PORT,
    data_dir,
    installing_marker,
    is_installed,
    load_config,
    read_password,
)
from .runtime import (
    container_state,
    get_status,
    notify,
    probe_rdp,
    record_active,
    start_vm,
)

FREERDP_CLIENTS = ("sdl-freerdp3", "xfreerdp3", "wlfreerdp3")
SDL_SHORTCUTS_TEMPLATE = "distro/system/freerdp-sdl.json"
# Files earlier Eitr versions wrote; they are replaced, never a file the user wrote.
PREVIOUS_SDL_SHORTCUTS = ({"SDL_KeyModMask": ["SDL_KMOD_LCTRL", "SDL_KMOD_LALT"]},)


def sdl_shortcut_config():
    """FreeRDP's SDL client reads its shortcuts only from this per-user file."""
    return config_path("freerdp/sdl-freerdp.json")


def ensure_sdl_shortcuts(target=None, template=None):
    """Give FreeRDP's SDL client Eitr's Ctrl+Shift shortcuts unless the user already has
    their own file, which is kept; a file an earlier Eitr wrote is replaced. True when
    Eitr's modifiers are the ones in effect."""
    target = Path(target) if target else sdl_shortcut_config()
    template = Path(template) if template else code_path(SDL_SHORTCUTS_TEMPLATE)
    try:
        wanted = json.loads(template.read_text(encoding="utf-8"))
        current = json.loads(target.read_text(encoding="utf-8")) if target.exists() else None
        if current is None or current in PREVIOUS_SDL_SHORTCUTS:
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            target.write_text(json.dumps(wanted, indent=2) + "\n", encoding="utf-8")
            current = wanted
    except (OSError, ValueError):
        return False
    return isinstance(current, dict) and current.get("SDL_KeyModMask") == wanted.get("SDL_KeyModMask")


def wait_for_rdp(base=None, timeout=120, interval=1.0, rdp_probe=None, runner=subprocess.run, sleeper=time.sleep):
    probe = rdp_probe or probe_rdp
    deadline = time.monotonic() + timeout
    while True:
        if probe():
            installing_marker(base).unlink(missing_ok=True)
            return True
        state, exit_code, error_text = container_state(runner=runner)
        if state != "running":
            raise RuntimeError(
                tr("Windows stopped while starting (exit code {code}): {detail}", code=exit_code, detail=error_text)
            )
        if time.monotonic() >= deadline:
            return False
        sleeper(interval)


def freerdp_binary(which=shutil.which):
    for candidate in FREERDP_CLIENTS:
        if which(candidate):
            return candidate
    return None


def freerdp_command(settings, client="sdl-freerdp3"):
    argv = [
        client,
        f"/v:{RDP_HOST}:{RDP_PORT}",
        f"/u:{settings['username']}",
        "/d:",
        "/from-stdin:force",
        "/t:Windows",
    ]
    if client in ("sdl-freerdp3", "xfreerdp3"):
        argv.append("/wm-class:eitr-windows")
    argv.extend([
        "/cert:tofu",
        # Local accounts only: skip the Kerberos attempt and its errors.
        "/auth-pkg-list:!kerberos",
        "/log-level:WARN",
        "+dynamic-resolution",
        "/clipboard",
        "/sound:sys:pulse",
        f"/drive:Windows,{settings['shared_dir']}",
        "+auto-reconnect",
    ])
    return argv


def desktop_shortcuts(client, eitr_shortcuts=True):
    if client == "sdl-freerdp3" and not eitr_shortcuts:
        return tr("Windows desktop"), tr("Shortcuts follow ~/.config/freerdp/sdl-freerdp.json.")
    if client == "sdl-freerdp3":
        return tr("Windows · Hold Ctrl+Shift"), tr("G Windows keys on/off · Enter fullscreen · D disconnect")
    if client == "xfreerdp3":
        return tr("Windows · Close window to disconnect"), tr("Right Ctrl release · Ctrl+Alt+Enter fullscreen")
    return tr("Windows desktop"), tr("Close the window to disconnect.")


def launch_freerdp_argv(argv, password, popen=subprocess.Popen, log_name="eitr/windows-rdp.log"):
    read_fd, write_fd = os.pipe()
    try:
        os.write(write_fd, (password + "\n").encode("utf-8"))
    finally:
        os.close(write_fd)
    log = state(log_name)
    log.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # FreeRDP's diagnostics go to a private log instead of the terminal that launched it.
    log_fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        return popen(argv, stdin=read_fd, stdout=log_fd, stderr=log_fd, start_new_session=True)
    finally:
        os.close(read_fd)
        os.close(log_fd)


def launch_freerdp(settings, password, client=None, popen=subprocess.Popen, which=shutil.which, notifier=None):
    selected = client or freerdp_binary(which=which)
    if not selected:
        raise RuntimeError(tr("FreeRDP 3 is not installed. Install the freerdp package and try again."))
    argv = freerdp_command(settings, client=selected)
    eitr_shortcuts = ensure_sdl_shortcuts() if selected == "sdl-freerdp3" else True
    process = launch_freerdp_argv(argv, password, popen=popen, log_name="eitr/windows-rdp.log")
    if notifier is not None:
        notifier(*desktop_shortcuts(selected, eitr_shortcuts))
    return process


def has_active_rdp_session(port=RDP_PORT, proc_net_tcp=Path("/proc/net/tcp"), proc_net_tcp6=Path("/proc/net/tcp6")):
    loopback_v4 = f"{struct.unpack('=I', socket.inet_aton('127.0.0.1'))[0]:08X}"
    port_hex = f"{port:04X}"
    targets_v4 = {f"{loopback_v4}:{port_hex}"}
    targets_v6 = {f"0000000000000000FFFF0000{loopback_v4}:{port_hex}", f"00000000000000000000000001000000:{port_hex}"}
    for path, targets in ((proc_net_tcp, targets_v4), (proc_net_tcp6, targets_v6)):
        try:
            lines = Path(path).read_text(encoding="utf-8").splitlines()[1:]
        except OSError:
            continue
        for line in lines:
            fields = line.split()
            if len(fields) >= 4 and fields[3] == "01" and (fields[1] in targets or fields[2] in targets):
                return True
    return False


def launch_install_terminal(popen=subprocess.Popen, which=shutil.which):
    terminal = which("kitty")
    if not terminal:
        return False
    presenter = code_path("walker/scripts/actions/task-terminal.py")
    helper = which("eitr-windows") or str(code_path("distro/bin/eitr-windows"))
    popen([terminal, "--class", "eitr-software", "-e", "python3", str(presenter), helper, "install"], start_new_session=True)
    return True


def rdp_certificate_path():
    """FreeRDP's trust-on-first-use copy of this Windows' certificate."""
    return config_path(f"freerdp/server/{RDP_HOST}_{RDP_PORT}.pem")


def forget_rdp_certificate():
    """A new Windows has a new certificate; forgetting the old one avoids FreeRDP's "has changed" warning."""
    rdp_certificate_path().unlink(missing_ok=True)


def open_viewer(url, popen=subprocess.Popen):
    """Show the VM's screen in the default browser: the container serves it while it installs."""
    popen(app_command(["xdg-open", url]), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
          stderr=subprocess.DEVNULL, start_new_session=True)


def open_viewer_when_ready(url, timeout=30, popen=subprocess.Popen, fetch=urllib.request.urlopen, sleeper=time.sleep):
    """Wait for the container to serve its screen, so the browser does not open on a refused page."""
    for _attempt in range(timeout):
        try:
            with fetch(url, timeout=2):
                break
        except (OSError, ValueError):
            sleeper(1)
    open_viewer(url, popen=popen)


def ensure_running(root, current, message, notifier, runner=subprocess.run, which=shutil.which,
                   kvm_device=Path("/dev/kvm"), rdp_probe=None, wait_timeout=120, sleeper=time.sleep):
    """Start a stopped Windows, or wait for a starting one, until RDP answers; the notification
    says what is being waited for."""
    if current["state"] not in ("stopped", "starting"):
        return
    notifier(tr("Starting Windows..."), message)
    if current["state"] == "stopped":
        start_vm(root, runner=runner, which=which, kvm_device=kvm_device)
    if not wait_for_rdp(root, timeout=wait_timeout, rdp_probe=rdp_probe, runner=runner, sleeper=sleeper):
        raise RuntimeError(tr("Timed out waiting for Windows RDP on {address}.", address=current["rdp_address"]))


def open_desktop(
    base=None,
    close_apps=False,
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
    from .remoteapp import load_sessions, record_session, terminate_pids

    root = Path(base) if base else data_dir()
    if not is_installed(root):
        return "not_installed"

    sessions = load_sessions(root, pid_probe=pid_probe)
    if sessions["apps"]:
        if close_apps:
            terminate_pids(
                [entry["pid"] for entry in sessions["apps"]],
                killer=killer,
                pid_probe=pid_probe,
                sleeper=sleeper,
            )
        else:
            names = ", ".join(entry.get("name") or entry.get("id") or "app" for entry in sessions["apps"])
            message = tr(
                "Windows apps are currently open ({apps}). Close them first before opening the full "
                "Windows desktop, or pass --close-apps.",
                apps=names,
            )
            notifier(tr("Windows apps are open"), message)
            raise RuntimeError(message)

    current = get_status(root, runner=runner, rdp_probe=rdp_probe, which=which)
    if current["state"] == "error":
        raise RuntimeError(current["detail"] or tr("Windows is in an error state."))
    if current["state"] == "installing":
        open_viewer(current["web_url"], popen=popen)
        notifier(
            tr("Windows is still installing"),
            tr("Its screen opens in your browser. Installation takes 20–40 minutes."),
        )
        return "installing"
    ensure_running(root, current, tr("Waiting for the Windows desktop to become ready."), notifier,
                   runner=runner, which=which, kvm_device=kvm_device, rdp_probe=rdp_probe,
                   wait_timeout=wait_timeout, sleeper=sleeper)

    settings = load_config(root)
    password = read_password(root)
    record_active(root)
    process = launch_freerdp(settings, password, popen=popen, which=which, notifier=notifier)
    pid = getattr(process, "pid", None)
    if isinstance(pid, int):
        record_session("desktop", pid, base=root, pid_probe=pid_probe)
    return "launched"
