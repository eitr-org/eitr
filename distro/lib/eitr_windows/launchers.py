"""Windows app catalog storage, icon caching, .desktop launcher sync and Settings summary."""
import json
import os
from pathlib import Path
import re
import shutil
import stat

from eitr_i18n import tr
from eitr_paths import data as user_data
from .apps import (
    APP_DESKTOP_PREFIX,
    PNG_HEADER,
    apps_path,
    enable_script_path,
    icons_dir,
    sync_remoteapp_enabled,
)
from .config import data_dir, is_installed, load_config, write_private

MAX_ICON_BYTES = 512 * 1024


def applications_dir():
    return user_data("applications")


def app_desktop_id(app_id):
    return f"{APP_DESKTOP_PREFIX}{app_id}.desktop"


def app_desktop_path(app_id):
    return applications_dir() / app_desktop_id(app_id)


def load_apps(base=None):
    path = apps_path(base)
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("apps"), list):
        raise ValueError(f"Unsupported Windows apps catalog: {path}")
    return data["apps"]


def save_apps(entries, base=None):
    payload = {"version": 1, "apps": entries}
    write_private(apps_path(base), json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return entries


def find_app(app_id, base=None):
    needle = str(app_id).strip()
    for entry in load_apps(base):
        if entry.get("id") == needle:
            return entry
    raise ValueError(
        tr("Unknown Windows app '{app_id}'. Run 'eitr-windows apps refresh' to update the list.", app_id=needle)
    )


def _is_icon_file(path):
    """A regular file of at most MAX_ICON_BYTES: Windows writes these icons, so a link
    or an oversized file is never copied."""
    try:
        info = Path(path).lstat()
    except OSError:
        return False
    return stat.S_ISREG(info.st_mode) and info.st_size <= MAX_ICON_BYTES


def _is_valid_png(path):
    try:
        with Path(path).open("rb") as handle:
            return handle.read(len(PNG_HEADER)) == PNG_HEADER
    except OSError:
        return False


def store_discovered_apps(discovered, source_icons_dir=None, base=None):
    """Merge discovered apps with existing launcher toggles, cache PNG icons and sync launchers."""
    root = Path(base) if base else data_dir()
    previous = {entry["id"]: bool(entry.get("enabled")) for entry in load_apps(root)}
    previous_by_exe = {
        (entry.get("name", "").casefold(), entry.get("exe", "").casefold()): bool(entry.get("enabled"))
        for entry in load_apps(root)
    }
    target_icons = icons_dir(root)
    target_icons.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(target_icons, 0o700)

    keep_icons = set()
    merged = []
    for entry in discovered:
        icon_dest = ""
        icon_name = entry.get("icon") or ""
        if icon_name and source_icons_dir is not None:
            candidate = Path(source_icons_dir) / icon_name
            if _is_icon_file(candidate) and _is_valid_png(candidate):
                cached = target_icons / f"{entry['id']}.png"
                shutil.copyfile(candidate, cached)
                os.chmod(cached, 0o600)
                icon_dest = str(cached)
                keep_icons.add(cached.name)
        enabled = previous.get(
            entry["id"],
            previous_by_exe.get((entry["name"].casefold(), entry["exe"].casefold()), False),
        )
        merged.append({
            "id": entry["id"],
            "name": entry["name"],
            "exe": entry["exe"],
            "args": entry.get("args", ""),
            "description": entry.get("description", ""),
            "icon": icon_dest,
            "enabled": enabled,
        })

    for stale in target_icons.glob("*.png"):
        if stale.name not in keep_icons:
            stale.unlink(missing_ok=True)

    save_apps(merged, root)
    sync_app_launchers(root)
    return merged


def render_app_desktop_entry(app):
    """Build a .desktop file for one Windows app; Exec only carries the validated slug ID."""
    app_id = app["id"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", app_id):
        raise ValueError(f"Unsafe Windows app id: {app_id!r}")
    name = app["name"].replace("\n", " ").replace("\r", " ").strip()
    comment = (app.get("description") or "Windows app").replace("\n", " ").replace("\r", " ").strip()
    icon = app.get("icon") or ""
    icon_value = icon if (icon and Path(icon).is_file()) else "application-x-executable"
    keyword_slug = re.sub(r"[^a-z0-9]+", ";", name.casefold()).strip(";")
    keywords = f"windows;remoteapp;{keyword_slug};" if keyword_slug else "windows;remoteapp;"
    lines = [
        "[Desktop Entry]",
        "Type=Application",
        f"Name=Windows · {name}",
        f"Comment={comment}",
        f"Exec=/usr/share/eitr/walker/bin/app-launch eitr-windows app {app_id} %F",
        f"Icon={icon_value}",
        "Categories=Utility;",
        f"Keywords={keywords}",
        "StartupNotify=false",
        f"X-Eitr-Windows-App={app_id}",
        "",
    ]
    return "\n".join(lines)


def sync_app_launchers(base=None):
    """Write .desktop files for enabled Windows apps and remove stale ones."""
    root = Path(base) if base else data_dir()
    apps = load_apps(root) if is_installed(root) else []
    enabled = [entry for entry in apps if entry.get("enabled")]
    expected_files = {app_desktop_id(entry["id"]) for entry in enabled}

    target_dir = applications_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    for existing in target_dir.glob(f"{APP_DESKTOP_PREFIX}*.desktop"):
        if existing.name not in expected_files:
            existing.unlink(missing_ok=True)

    for entry in enabled:
        target = target_dir / app_desktop_id(entry["id"])
        temporary = target.with_name(target.name + ".tmp")
        temporary.write_text(render_app_desktop_entry(entry), encoding="utf-8")
        os.replace(temporary, target)
    return sorted(expected_files)


def remove_all_app_launchers():
    target_dir = applications_dir()
    if not target_dir.is_dir():
        return
    for existing in target_dir.glob(f"{APP_DESKTOP_PREFIX}*.desktop"):
        existing.unlink(missing_ok=True)


def set_app_enabled(app_id, enabled, base=None):
    root = Path(base) if base else data_dir()
    if not is_installed(root):
        raise RuntimeError(tr("Windows is not set up yet. Run eitr-windows install first."))
    entries = load_apps(root)
    updated = None
    for entry in entries:
        if entry.get("id") == app_id:
            entry["enabled"] = bool(enabled)
            updated = entry
            break
    if updated is None:
        raise ValueError(
            tr("Unknown Windows app '{app_id}'. Run 'eitr-windows apps refresh' to update the list.", app_id=app_id)
        )
    save_apps(entries, root)
    sync_app_launchers(root)
    return updated


def apps_summary(base=None, status_fn=None):
    """Combined Windows VM and RemoteApp status for Settings and CLI."""
    from .runtime import get_status

    root = Path(base) if base else data_dir()
    if is_installed(root):
        sync_remoteapp_enabled(root)
    status = (status_fn or get_status)(root)
    if not status.get("installed"):
        return {
            **status,
            "remoteapp_enabled": False,
            "remoteapp_pending": False,
            "enable_script": "",
            "apps": [],
        }
    settings = load_config(root)
    shared = Path(settings["shared_dir"])
    enabled = bool(settings.get("remoteapp_enabled", False))
    script = enable_script_path(shared)
    apps = load_apps(root)
    return {
        **status,
        "remoteapp_enabled": enabled,
        "remoteapp_pending": (not enabled) and script.is_file(),
        "enable_script": str(script),
        "apps": [
            {
                "id": entry["id"],
                "name": entry["name"],
                "exe": entry["exe"],
                "description": entry.get("description", ""),
                "icon": entry.get("icon", ""),
                "enabled": bool(entry.get("enabled", False)),
            }
            for entry in apps
        ],
    }
