"""Windows RemoteApp guest setup, discovery JSON validation and shared-folder path translation."""
import json
from pathlib import Path
import re

from eitr_i18n import tr
from .config import (
    data_dir,
    is_installed,
    load_config,
    write_settings,
)
from .shared_folder import eitr_folder, write_shared_file

DRIVE_SHARE_NAME = "Windows"
ENABLE_SCRIPT_NAME = "Enable Windows Apps.cmd"
ENABLE_MARKER_REL = Path(".eitr/remoteapp-enabled.json")
DISCOVERY_DIR_REL = Path(".eitr/discovery")
DISCOVERY_SCRIPT_REL = Path(".eitr/discover-apps.ps1")
# Windows writes these discovery files; 500 apps with descriptions fit well inside the listing cap.
DISCOVERY_JSON_BYTES = 4 * 1024 * 1024
DISCOVERY_ERROR_BYTES = 16 * 1024
APP_DESKTOP_PREFIX = "eitr-windows-app-"
MAX_DISCOVERED_APPS = 500
PNG_HEADER = b"\x89PNG\r\n\x1a\n"

_SAFE_ICON_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.png$")
_WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:\\")
_FORBIDDEN_EXE_CHARS = set('<>:"/|?*;$`&')

TS_ALLOWLIST_KEY = r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Terminal Server\TSAppAllowList"
TS_POLICY_KEY = r"HKLM\SOFTWARE\Policies\Microsoft\Windows NT\Terminal Services"
# A signed-in console session keeps RemoteApp connections from showing any window,
# so the automatic sign-in the unattended install sets up is turned off.
WINLOGON_KEY = r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon"


def apps_path(base=None):
    return (Path(base) if base else data_dir()) / "apps.json"


def icons_dir(base=None):
    return (Path(base) if base else data_dir()) / "icons"


def sessions_path(base=None):
    return (Path(base) if base else data_dir()) / "sessions.json"


def remoteapp_reg_commands():
    """Registry values that allow RemoteApp connections on Windows 10/11 Pro."""
    return (
        f'reg add "{TS_ALLOWLIST_KEY}" /v fDisabledAllowList /t REG_DWORD /d 1 /f\r\n'
        f'reg add "{TS_POLICY_KEY}" /v fAllowUnlistedRemotePrograms /t REG_DWORD /d 1 /f\r\n'
        f'reg add "{WINLOGON_KEY}" /v AutoAdminLogon /t REG_SZ /d 0 /f\r\n'
    )


def render_enable_script():
    """Self-elevating helper dropped into the shared Windows folder for existing installs."""
    lines = [
        "@echo off",
        "setlocal",
        "net session >nul 2>&1",
        "if errorlevel 1 (",
        '  powershell -NoProfile -Command "Start-Process -FilePath \'%~f0\' -Verb RunAs"',
        "  exit /b",
        ")",
        f'reg add "{TS_ALLOWLIST_KEY}" /v fDisabledAllowList /t REG_DWORD /d 1 /f',
        "if errorlevel 1 exit /b 1",
        f'reg add "{TS_POLICY_KEY}" /v fAllowUnlistedRemotePrograms /t REG_DWORD /d 1 /f',
        "if errorlevel 1 exit /b 1",
        f'reg add "{WINLOGON_KEY}" /v AutoAdminLogon /t REG_SZ /d 0 /f',
        'if not exist "%~dp0.eitr" mkdir "%~dp0.eitr"',
        'echo {"enabled": true}> "%~dp0.eitr\\remoteapp-enabled.json"',
        "echo.",
        "echo Windows apps (RemoteApp) are now enabled for Eitr.",
        "echo Windows signs out in 15 seconds: apps only open while no one is signed in here.",
        "echo Then refresh apps in Eitr Settings.",
        "timeout /t 15",
        "shutdown /l",
        "",
    ]
    return "\r\n".join(lines)


def enable_script_path(shared_dir):
    return Path(shared_dir) / ENABLE_SCRIPT_NAME


def enable_marker_path(shared_dir):
    return Path(shared_dir) / ENABLE_MARKER_REL


def check_enable_marker(shared_dir):
    marker = enable_marker_path(shared_dir)
    if not marker.is_file():
        return False
    try:
        data = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and data.get("enabled") is True


def sync_remoteapp_enabled(base=None):
    """Promote remoteapp_enabled in config.json once the guest script writes its marker."""
    root = Path(base) if base else data_dir()
    if not is_installed(root):
        return False
    settings = load_config(root)
    if settings.get("remoteapp_enabled"):
        return True
    shared = Path(settings["shared_dir"])
    if not check_enable_marker(shared):
        return False
    write_settings(dict(settings, remoteapp_enabled=True), root)
    enable_script_path(shared).unlink(missing_ok=True)
    return True


def enable_remoteapp(base=None, mark_enabled=False, open_desktop_fn=None):
    """Prepare one-time guest RemoteApp setup or record it as enabled."""
    root = Path(base) if base else data_dir()
    if not is_installed(root):
        raise RuntimeError(tr("Windows is not set up yet. Run eitr-windows install first."))
    settings = load_config(root)
    shared = Path(settings["shared_dir"])
    if sync_remoteapp_enabled(root):
        return {"status": "already_enabled", "script": str(enable_script_path(shared))}
    if mark_enabled:
        write_settings(dict(settings, remoteapp_enabled=True), root)
        enable_script_path(shared).unlink(missing_ok=True)
        return {"status": "enabled", "script": str(enable_script_path(shared))}

    shared.mkdir(parents=True, exist_ok=True)
    eitr_folder(shared)
    script = enable_script_path(shared)
    write_shared_file(script, render_enable_script())
    if open_desktop_fn is not None:
        open_desktop_fn(root)
    return {"status": "script_ready", "script": str(script)}


def _has_control_chars(value):
    return any(ord(character) < 32 or ord(character) == 127 for character in value)


def slugify_app_id(name, existing=None):
    slug = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-")
    if not slug:
        slug = "app"
    slug = slug[:48].strip("-") or "app"
    if existing is None or slug not in existing:
        return slug
    suffix = 2
    while f"{slug}-{suffix}" in existing:
        suffix += 1
    return f"{slug}-{suffix}"


def validate_windows_exe(value):
    if not isinstance(value, str):
        raise ValueError("Windows executable path must be a string.")
    cleaned = value.strip()
    if not cleaned or len(cleaned) > 512 or _has_control_chars(cleaned):
        raise ValueError("Invalid Windows executable path.")
    if not _WINDOWS_DRIVE.match(cleaned):
        raise ValueError(f"Windows executable path must start with a drive letter: {cleaned!r}")
    rest = cleaned[3:]
    if not rest or any(character in _FORBIDDEN_EXE_CHARS for character in rest):
        raise ValueError(f"Windows executable path contains disallowed characters: {cleaned!r}")
    segments = rest.split("\\")
    if any(segment in ("", ".", "..") for segment in segments):
        raise ValueError(f"Windows executable path contains invalid segments: {cleaned!r}")
    if not segments[-1].casefold().endswith(".exe"):
        raise ValueError(f"Windows executable path must end with .exe: {cleaned!r}")
    return cleaned


def validate_icon_name(value):
    if value in (None, ""):
        return ""
    if not isinstance(value, str):
        raise ValueError("Icon name must be a string.")
    if not _SAFE_ICON_NAME.fullmatch(value) or ".." in value:
        raise ValueError(f"Invalid icon filename: {value!r}")
    return value


def parse_discovery_json(raw_text, expected_token=None):
    """Strictly parse and validate the app list produced inside Windows."""
    try:
        data = json.loads(raw_text)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Malformed Windows app discovery JSON: {error}") from error
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Unsupported Windows app discovery format.")
    if expected_token is not None and data.get("token") != expected_token:
        raise ValueError("Windows app discovery token did not match this request.")
    raw_apps = data.get("apps")
    if not isinstance(raw_apps, list):
        raise ValueError("Windows app discovery list is missing.")
    if len(raw_apps) > MAX_DISCOVERED_APPS:
        raise ValueError("Windows app discovery returned too many entries.")

    parsed = []
    seen = set()
    used_ids = set()
    for item in raw_apps:
        if not isinstance(item, dict):
            raise ValueError("Windows app entry must be an object.")
        name = item.get("name")
        if not isinstance(name, str) or _has_control_chars(name):
            raise ValueError("Windows app name is invalid.")
        name = name.strip()
        if not name or len(name) > 120:
            raise ValueError("Windows app name must be 1 to 120 characters.")
        exe = validate_windows_exe(item.get("exe"))
        args = item.get("args", "")
        if not isinstance(args, str) or len(args) > 512 or _has_control_chars(args):
            raise ValueError("Windows app arguments are invalid.")
        description = item.get("description", "")
        if not isinstance(description, str) or len(description) > 200 or _has_control_chars(description):
            raise ValueError("Windows app description is invalid.")
        icon = validate_icon_name(item.get("icon", ""))

        dedupe_key = (name.casefold(), exe.casefold())
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)
        app_id = slugify_app_id(name, used_ids)
        used_ids.add(app_id)
        parsed.append({
            "id": app_id,
            "name": name,
            "exe": exe,
            "args": args.strip(),
            "description": description.strip(),
            "icon": icon,
        })

    parsed.sort(key=lambda entry: entry["name"].casefold())
    return parsed


def translate_linux_path(linux_path, shared_dir):
    """Map a Linux path inside the shared folder to \\\\tsclient\\Windows\\...; refuse anything outside."""
    if not isinstance(linux_path, (str, Path)) or not str(linux_path).strip():
        raise ValueError(tr("File path cannot be empty."))
    raw = str(linux_path)
    if _has_control_chars(raw):
        raise ValueError(tr("File path contains invalid characters."))
    shared_root = Path(shared_dir).expanduser().resolve()
    resolved = Path(raw).expanduser().resolve()
    if not resolved.is_relative_to(shared_root):
        raise ValueError(
            tr(
                "'{path}' is outside the Windows shared folder ({shared}). "
                "Move or copy it into {shared} to open it in a Windows app.",
                path=raw,
                shared=str(shared_root),
            )
        )
    relative = resolved.relative_to(shared_root)
    if not relative.parts:
        return f"\\\\tsclient\\{DRIVE_SHARE_NAME}"
    return f"\\\\tsclient\\{DRIVE_SHARE_NAME}\\" + "\\".join(relative.parts)
