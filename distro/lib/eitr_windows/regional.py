"""Windows language, keyboard and account-name choices, defaulting to the Eitr user's own."""
import getpass
from pathlib import Path
import re

from eitr_i18n import system_locale
from eitr_paths import config as user_config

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
