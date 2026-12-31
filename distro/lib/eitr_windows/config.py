"""Paths, defaults, validation and atomic 0600 compose/config generation."""
import getpass
import json
import os
from pathlib import Path
import re
import secrets
import string
import subprocess
import tempfile

from eitr_i18n import mark, system_locale
from eitr_paths import config as user_config, data as user_data

IMAGE = "dockurr/windows"
CONTAINER_NAME = "eitr-windows"
PROJECT_NAME = "eitr-windows"
RDP_HOST = "127.0.0.1"
RDP_PORT = 3389
WEB_PORT = 8006
DEFAULT_DISK_GB = 64
DISK_RESERVE_GB = 10
DEFAULT_RAM_GB = 6
MIN_RAM_GB = 2
WARN_HOST_RAM_GB = 16
DEFAULT_CORES = 4
DEFAULT_IDLE_MINUTES = 15
LOCALTIME = Path("/etc/localtime")
ZONEINFO = Path("/usr/share/zoneinfo")

# Documented dockur/windows VERSION codes offered without a licence key (Pro ships RDP).
EDITIONS = (
    ("11", mark("Windows 11 Pro, not activated (default)")),
    ("10", mark("Windows 10 Pro (out of support since October 2025)")),
)
VALID_EDITIONS = frozenset(code for code, _ in EDITIONS)

LANGUAGES = (
    ("English", "en-US", "English"),
    ("Portuguese", "pt-BR", "Português (Brasil)"),
    ("Spanish", "es-ES", "Español"),
    ("German", "de-DE", "Deutsch"),
    ("French", "fr-FR", "Français"),
    ("Japanese", "ja-JP", "日本語"),
    ("Korean", "ko-KR", "한국어"),
    ("Chinese", "zh-CN", "简体中文"),
)

KEYBOARDS = (
    ("en-US", "English (US)"),
    ("en-GB", "English (UK)"),
    ("pt-BR", "Português (Brasil)"),
    ("pt-PT", "Português (Portugal)"),
    ("es-ES", "Español (España)"),
    ("es-MX", "Español (Latinoamérica)"),
    ("de-DE", "Deutsch"),
    ("de-CH", "Deutsch (Schweiz)"),
    ("fr-FR", "Français"),
    ("it-IT", "Italiano"),
    ("nl-NL", "Nederlands"),
    ("pl-PL", "Polski"),
    ("sv-SE", "Svenska"),
    ("nb-NO", "Norsk"),
    ("da-DK", "Dansk"),
    ("fi-FI", "Suomi"),
    ("ja-JP", "日本語"),
    ("ko-KR", "한국어"),
    ("zh-CN", "简体中文"),
)

_LOCALE_TO_LANGUAGE = {
    "en": ("English", "en-US"),
    "pt": ("Portuguese", "pt-BR"),
    "es": ("Spanish", "es-ES"),
    "de": ("German", "de-DE"),
    "fr": ("French", "fr-FR"),
    "ja": ("Japanese", "ja-JP"),
    "ko": ("Korean", "ko-KR"),
    "zh": ("Chinese", "zh-CN"),
}

_XKB_TO_KEYBOARD = {
    "us": "en-US",
    "gb": "en-GB",
    "uk": "en-GB",
    "br": "pt-BR",
    "pt": "pt-PT",
    "es": "es-ES",
    "latam": "es-MX",
    "de": "de-DE",
    "ch": "de-CH",
    "fr": "fr-FR",
    "it": "it-IT",
    "nl": "nl-NL",
    "pl": "pl-PL",
    "se": "sv-SE",
    "no": "nb-NO",
    "dk": "da-DK",
    "fi": "fi-FI",
    "jp": "ja-JP",
    "kr": "ko-KR",
    "cn": "zh-CN",
}

_RESERVED_USERNAMES = frozenset({
    "administrator", "guest", "defaultaccount", "wdagutilityaccount",
    "con", "prn", "aux", "nul",
    *(f"com{index}" for index in range(1, 10)),
    *(f"lpt{index}" for index in range(1, 10)),
})

_PASSWORD_ALPHABET = string.ascii_letters + string.digits


def data_dir():
    return user_data("eitr/windows")


def storage_dir(base=None):
    return (Path(base) if base else data_dir()) / "storage"


def shared_dir():
    return Path.home() / "Windows"


def compose_path(base=None):
    return (Path(base) if base else data_dir()) / "compose.yml"


def env_path(base=None):
    return (Path(base) if base else data_dir()) / "windows.env"


def password_path(base=None):
    return (Path(base) if base else data_dir()) / "password"


def config_path(base=None):
    return (Path(base) if base else data_dir()) / "config.json"


def idle_path(base=None):
    return (Path(base) if base else data_dir()) / "idle.json"


def pending_marker(base=None):
    """Saved resources a running Windows has not picked up yet; the next start clears it."""
    return (Path(base) if base else data_dir()) / "resources-pending"


def disk_image(base=None):
    return storage_dir(base) / "data.img"


def installing_marker(base=None):
    return (Path(base) if base else data_dir()) / "installing"


def is_installed(base=None):
    root = Path(base) if base else data_dir()
    return compose_path(root).is_file() and config_path(root).is_file()


def generate_password(length=24):
    return "".join(secrets.choice(_PASSWORD_ALPHABET) for _ in range(length))


def valid_username(value):
    if not isinstance(value, str):
        return False
    stripped = value.strip()
    if not (1 <= len(stripped) <= 20):
        return False
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", stripped):
        return False
    return stripped.casefold() not in _RESERVED_USERNAMES


def default_username():
    try:
        candidate = getpass.getuser()
    except (OSError, KeyError):
        candidate = "user"
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "", candidate)[:20]
    return cleaned if valid_username(cleaned) else "eitr"


def default_language(environment=None):
    locale = system_locale(environment)
    base = locale.split("_", 1)[0]
    return _LOCALE_TO_LANGUAGE.get(base, ("English", "en-US"))


def detect_xkb_layout(hypr_state=None, vconsole=Path("/etc/vconsole.conf")):
    state_file = Path(hypr_state) if hypr_state else user_config("hypr/keyboard-layouts.lua")
    try:
        text = state_file.read_text()
        match = re.search(r'layout\s*=\s*"([^"]+)"', text)
        if match:
            first = match.group(1).split(",", 1)[0].strip().lower()
            if first:
                return first
    except OSError:
        pass
    try:
        for line in Path(vconsole).read_text().splitlines():
            stripped = line.strip()
            if stripped.startswith("KEYMAP="):
                keymap = stripped.split("=", 1)[1].strip().strip('"').strip("'")
                if keymap:
                    return keymap.split("-", 1)[0].split("_", 1)[0].lower()
    except OSError:
        pass
    return ""


def default_keyboard(environment=None, hypr_state=None, vconsole=Path("/etc/vconsole.conf")):
    layout = detect_xkb_layout(hypr_state=hypr_state, vconsole=vconsole)
    if layout in _XKB_TO_KEYBOARD:
        return _XKB_TO_KEYBOARD[layout]
    _, region = default_language(environment)
    known = {code for code, _ in KEYBOARDS}
    return region if region in known else "en-US"


def yaml_quote(value):
    return json.dumps(str(value), ensure_ascii=False)


def render_compose(settings, console=False):
    """compose.yml for settings. The console's web view (dockur's noVNC, which has no password)
    is published only while Windows installs; console says whether it is."""
    shared = str(Path(settings["shared_dir"]))
    lines = [
        "services:",
        "  windows:",
        f"    image: {IMAGE}",
        f"    container_name: {CONTAINER_NAME}",
        "    env_file:",
        "      - windows.env",
        "    environment:",
        f"      VERSION: {yaml_quote(settings['edition'])}",
        f"      RAM_SIZE: {yaml_quote(str(settings['ram_gb']) + 'G')}",
        f"      CPU_CORES: {yaml_quote(str(settings['cores']))}",
        f"      DISK_SIZE: {yaml_quote(str(settings['disk_gb']) + 'G')}",
        f"      USERNAME: {yaml_quote(settings['username'])}",
        f"      LANGUAGE: {yaml_quote(settings['language'])}",
        f"      REGION: {yaml_quote(settings['region'])}",
        f"      KEYBOARD: {yaml_quote(settings['keyboard'])}",
        "    devices:",
        "      - /dev/kvm",
        "      - /dev/net/tun",
        "    cap_add:",
        "      - NET_ADMIN",
        "    ports:",
        *([f"      - {yaml_quote(f'{RDP_HOST}:{WEB_PORT}:{WEB_PORT}')}"] if console else []),
        f"      - {yaml_quote(f'{RDP_HOST}:{RDP_PORT}:{RDP_PORT}/tcp')}",
        f"      - {yaml_quote(f'{RDP_HOST}:{RDP_PORT}:{RDP_PORT}/udp')}",
        "    volumes:",
        "      - ./storage:/storage",
        "      - ./oem:/oem:ro",
        f"      - {yaml_quote(f'{shared}:/shared')}",
        '    restart: "no"',
        "    stop_grace_period: 2m",
        "",
    ]
    return "\n".join(lines)


def compose_text(settings, base=None):
    return render_compose(settings, console=installing_marker(base).exists())


def sync_compose(base=None):
    """Bring compose.yml in line with config.json and the install state, such as dropping the
    console's web view once Windows has installed. The container picks it up at its next start."""
    root = Path(base) if base else data_dir()
    settings = load_config(root)
    if settings is None:
        return False
    expected = compose_text(settings, root)
    try:
        if compose_path(root).read_text(encoding="utf-8") == expected:
            return False
    except OSError:
        pass
    write_private(compose_path(root), expected)
    return True


def write_private(path, content):
    """Write a file atomically with mode 0600 inside a 0700 parent directory."""
    target = Path(path)
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(target.parent, 0o700)
    descriptor, temporary = tempfile.mkstemp(prefix="." + target.name + "-", dir=target.parent)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return target


LAUNCHER_ID = "eitr-windows.desktop"


def launcher_path():
    return user_data("applications") / LAUNCHER_ID


def show_launcher(visible):
    """The packaged entry is hidden (NoDisplay); a user copy without it shows Windows in
    SUPER+Space from the moment an install starts until Windows is removed."""
    target = launcher_path()
    if not visible:
        target.unlink(missing_ok=True)
        return
    directories = os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share"
    candidates = [Path(directory) / "applications" / LAUNCHER_ID for directory in directories.split(":") if directory]
    source = next((path for path in candidates if path.is_file()), None)
    if source is None:
        return
    lines = [line for line in source.read_text().splitlines() if not line.startswith("NoDisplay=")]
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text("\n".join(lines) + "\n")
    os.replace(temporary, target)


def disable_copy_on_write(directory, runner=subprocess.run):
    """On btrfs, files created later in the folder (the Windows disk) skip copy-on-write,
    which dockur warns can break Windows Setup. Other filesystems ignore the request."""
    try:
        runner(["chattr", "+C", str(directory)], capture_output=True, check=False, timeout=10)
    except (OSError, subprocess.SubprocessError):
        pass


def time_zone_script():
    """Use only a bundled Windows ID in the unattended install command."""
    try:
        zone = LOCALTIME.resolve(strict=True).relative_to(ZONEINFO)
    except (OSError, ValueError):
        return ""
    zones = json.loads(Path(__file__).with_name("windows-zones.json").read_text(encoding="utf-8"))
    name = zones.get(str(zone))
    return f'tzutil /s "{name}"\r\n' if name else ""


def oem_install_script():
    """Time zone plus RemoteApp registry keys applied during unattended Windows setup."""
    from .apps import remoteapp_reg_commands

    return time_zone_script() + remoteapp_reg_commands()


def write_settings(settings, base=None):
    """Validate and save config.json and compose.yml; the container reads them at its next start."""
    root = Path(base) if base else data_dir()
    edition = str(settings["edition"])
    if edition not in VALID_EDITIONS:
        raise ValueError(f"Unsupported Windows edition: {edition}")
    safe_settings = {
        "version": 1,
        "edition": edition,
        "ram_gb": int(settings["ram_gb"]),
        "cores": int(settings["cores"]),
        "disk_gb": int(settings["disk_gb"]),
        "username": str(settings["username"]),
        "language": str(settings["language"]),
        "region": str(settings["region"]),
        "keyboard": str(settings["keyboard"]),
        "shared_dir": str(settings["shared_dir"]),
        "idle_minutes": int(settings.get("idle_minutes", DEFAULT_IDLE_MINUTES)),
        "remoteapp_enabled": bool(settings.get("remoteapp_enabled", False)),
    }
    write_private(compose_path(root), compose_text(safe_settings, root))
    write_private(config_path(root), json.dumps(safe_settings, ensure_ascii=False, indent=2) + "\n")
    return safe_settings


def write_installation(settings, password, base=None):
    """Persist machine-local config, password, env and compose files with 0600 permissions."""
    root = Path(base) if base else data_dir()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(root, 0o700)
    storage_dir(root).mkdir(mode=0o700, parents=True, exist_ok=True)
    disable_copy_on_write(storage_dir(root))
    Path(settings["shared_dir"]).mkdir(parents=True, exist_ok=True)
    if str(settings["edition"]) not in VALID_EDITIONS:
        raise ValueError(f"Unsupported Windows edition: {settings['edition']}")
    write_private(root / "oem/install.bat", oem_install_script())
    write_private(password_path(root), password + "\n")
    write_private(env_path(root), f"PASSWORD={password}\n")
    return write_settings(dict(settings, remoteapp_enabled=settings.get("remoteapp_enabled", True)), root)


def load_config(base=None):
    path = config_path(base)
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError(f"Unsupported Windows configuration: {path}")
    return data


def read_password(base=None):
    path = password_path(base)
    if not path.is_file():
        raise FileNotFoundError(f"Missing Windows credentials file: {path}")
    return path.read_text(encoding="utf-8").splitlines()[0]
