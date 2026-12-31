"""One serialized launch queue per redirected Windows drive."""
from contextlib import suppress
import fcntl
import json
from pathlib import Path
import secrets
import time

from eitr_paths import state
from .apps import DRIVE_SHARE_NAME
from .config import write_private
from .shared_folder import eitr_folder

PROGRAM = r"C:\Windows\System32\wscript.exe"
COMMAND = rf"//B //NoLogo \\tsclient\{DRIVE_SHARE_NAME}\.eitr\agent.vbs"
LOG = "eitr/windows-apps-rdp.log"


def dispatch(root, shared, exe, args, live, connect, sleeper):
    with (root / "app-launch.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        reuse = live()
        folder = eitr_folder(shared)
        queue = folder / "launch"
        if queue.is_symlink():
            raise ValueError("Invalid Windows app queue directory.")
        queue.mkdir(mode=0o700, parents=True, exist_ok=True)
        for item in queue.iterdir():
            if item.suffix not in (".json", ".ack", ".running") or item.is_dir():
                continue
            with suppress(FileNotFoundError):
                if not reuse or time.time() - item.stat(follow_symlinks=False).st_mtime > 120:
                    item.unlink(missing_ok=True)

        token = secrets.token_hex(16)
        request = queue / f"{token}.json"
        ack = request.with_suffix(".ack")
        payload = json.dumps({"token": token, "exe": exe, "args": args})
        write_private(request, payload)
        try:
            if reuse:
                for attempt in range(50):
                    sleeper(0.1)
                    if ack.is_file():
                        return None
                # The guest may have rejected or consumed the request without acknowledging it.
                if not request.exists() and not request.with_suffix(".json.running").exists():
                    write_private(request, payload)
            for name in ("agent.ps1", "agent.vbs"):
                write_private(folder / name, Path(__file__).with_name(name).read_text())
            process = connect(PROGRAM, COMMAND)
            if reuse:
                with state(LOG).open("a") as log:
                    log.write("No RemoteApp acknowledgement after 5 seconds. Started a new connection.\n")
            return process
        except Exception:
            request.unlink(missing_ok=True)
            raise
        finally:
            ack.unlink(missing_ok=True)
