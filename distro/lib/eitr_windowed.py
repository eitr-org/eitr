"""Windowed layout preferences, compositor projection and session ABI check."""
import argparse
import fcntl
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib

from eitr_focus import Hypr, lua_value
from eitr_i18n import tr
from eitr_paths import config, read_settings, state, write_settings

PLUGIN = Path('/usr/lib/eitr/hyprbars')
PREFERENCE = 'eitr/windowed.json'
SESSION = 'eitr/windowed-session.json'
SNAP_OPTIONS = ('snap', 'snapLayouts', 'snapAssist')


def preferences():
    saved = read_settings(config(PREFERENCE))
    exceptions = saved.get('exceptions', [])
    if not isinstance(exceptions, list) or any(type(number) is not int or not 0 < number <= 2147483647
                                                for number in exceptions):
        raise ValueError('Invalid Windowed workspace list')
    return dict(desktop=saved.get('desktop') is True, exceptions=sorted(set(exceptions)),
                buttons='mac' if saved.get('buttons') == 'mac' else 'windows',
                autoHide=saved.get('autoHide') is True,
                **{option: saved.get(option) is not False for option in SNAP_OPTIONS})


def active(settings):
    return settings['desktop'] or bool(settings['exceptions'])


def refresh_style():
    if active(preferences()):
        from eitr_appearance import reload_compositor
        reload_compositor()


# Apps drawing their own frame (Chrome, GTK apps) take their buttons from this GNOME key.
# Eitr shows none there: Tiling and Scrolling need none, and Windowed gives those apps its
# own title bar like every other window. Only GNOME's default and values an earlier Eitr
# wrote are replaced, never a layout the person chose.
BUTTON_SCHEMA = ('org.gnome.desktop.wm.preferences', 'button-layout')
NO_BUTTONS = ':'
REPLACEABLE = {'appmenu:close', 'close,minimize,maximize:', ':minimize,maximize,close'}


def hide_app_buttons():
    try:
        current = subprocess.run(['gsettings', 'get', *BUTTON_SCHEMA], capture_output=True, text=True,
                                 timeout=5, check=True).stdout.strip().strip("'")
        if current in REPLACEABLE:
            subprocess.run(['gsettings', 'set', *BUTTON_SCHEMA, NO_BUTTONS], timeout=5, check=True)
    except (OSError, subprocess.SubprocessError):
        pass


def selected(settings, workspace):
    return settings['desktop'] != (workspace in settings['exceptions'])


def session_commit():
    session = os.environ.get('HYPRLAND_INSTANCE_SIGNATURE')
    cached = read_settings(state(SESSION))
    if session and cached.get('session') == session:
        return cached.get('commit', '')
    return ''


def compatible(commit):
    if not isinstance(commit, str) or not re.fullmatch('[0-9a-f]{40}', commit):
        return False
    try:
        built = (PLUGIN / 'hyprland-commit').read_text().strip()
    except (OSError, UnicodeError):
        return False
    return commit == built and (PLUGIN / 'hyprbars.so').is_file()


def probe(hypr):
    # Never run synchronous IPC from the config parser. The compositor cannot
    # service it until the reload finishes. Cache only for this exact instance.
    session = os.environ.get('HYPRLAND_INSTANCE_SIGNATURE')
    if not session:
        raise RuntimeError('Windowed requires a Hyprland session')
    try:
        version = hypr.query('version')
        commit = version.get('commit') if isinstance(version, dict) else None
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        commit = ''
    if not isinstance(commit, str) or not re.fullmatch('[0-9a-f]{40}', commit):
        commit = 'unknown'
    previous = read_settings(state(SESSION))
    warned = previous.get('session') == session and previous.get('warned') is True
    if not compatible(commit) and not warned:
        message = tr('Title bars will return after the next Eitr update. You can still move, resize and minimize windows.')
        try:
            warned = subprocess.run(['notify-send', 'Eitr', message], timeout=5).returncode == 0
        except (OSError, subprocess.SubprocessError):
            warned = False
    write_settings(state(SESSION), dict(session=session, commit=commit, warned=warned))
    return compatible(commit)


def projection(settings):
    result = dict(settings, enabled=active(settings), exceptions={str(number): number for number in settings["exceptions"]})
    if not result['enabled']:
        return result
    commit = session_commit()
    verified = compatible(commit)
    result.update(verified=verified, probe=not verified and
                  (not commit or not read_settings(state(SESSION)).get('warned')))
    try:
        palette = tomllib.loads(config('theme/current/colors.toml').read_text())
    except (OSError, ValueError):
        palette = {}
    defaults = dict(background='#191b25', foreground='#e4e5ef', accent='#87b0ff',
                    color1='#e05c68', color2='#85bf89', color3='#e5a03c')
    for key, fallback in defaults.items():
        color = palette.get(key)
        result[key] = color[1:] if isinstance(color, str) and re.fullmatch('#[a-fA-F0-9]{6}', color) else fallback[1:]
    family = read_settings(config('eitr/font.json')).get('family')
    result['font'] = family if isinstance(family, str) and family else 'JetBrainsMono Nerd Font'
    result.update(bar_surface(read_settings(config('quickshell/desktop-bar/bar-settings.json')).get('appearance')))
    return result


# Title bars follow the desktop bar's appearance as its panels do (shell.qml barBackground):
# Blur and Clear tint the theme background at 38% over blur, Website uses the site's card and ink.
SITE_COLORS = {False: ('130f0f', 'e4dcd2'), True: ('fbf6ed', '292521')}


def bar_surface(appearance):
    if appearance == 'website':
        background, foreground = SITE_COLORS[config('theme/current/light.mode').exists()]
        return dict(background=background, foreground=foreground, alpha='ff', blur=False)
    if appearance in ('transparent', 'clear'):
        return dict(alpha='61', blur=True)
    return dict(alpha='ff', blur=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['on', 'off', 'toggle', 'status', 'config', 'frames', 'probe', 'buttons', 'autohide', *SNAP_OPTIONS])
    parser.add_argument('value', nargs='?')
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument('--workspace', type=int)
    scope.add_argument('--desktop', action='store_true')
    args = parser.parse_args(argv)
    workspace = args.workspace
    if workspace is not None and not 0 < workspace <= 2147483647:
        parser.error('expected a positive workspace number')
    choices = {'buttons': ('mac', 'windows'), **{name: ('on', 'off') for name in ('autohide', *SNAP_OPTIONS)}}
    if args.value not in choices.get(args.action, (None,)):
        parser.error('invalid Windowed option')
    if args.action == 'config':
        print('return ' + lua_value(projection(preferences())))
        return 0
    if args.action == 'frames':
        hide_app_buttons()
        return 0
    if args.action == 'status':
        settings = preferences()
        enabled = active(settings)
        if workspace:
            enabled = selected(settings, workspace)
        elif args.desktop:
            enabled = settings['desktop'] and not settings['exceptions']
        print('on' if enabled else 'off')
        return 0
    lock = state('eitr/windowed.lock')
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open('w') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        hypr = Hypr()
        settings = preferences()
        if args.action == 'probe':
            if active(settings) and not compatible(session_commit()) and probe(hypr):
                hypr.run('reload', 'config-only')
            return 0
        if args.action == 'buttons':
            settings['buttons'] = args.value
        elif args.action == 'autohide':
            settings['autoHide'] = args.value == 'on'
        elif args.action in SNAP_OPTIONS:
            settings[args.action] = args.value == 'on'
        elif workspace:
            enabled = selected(settings, workspace)
            if args.action == 'toggle' or enabled != (args.action == 'on'):
                settings['exceptions'] = sorted(set(settings['exceptions']) ^ {workspace})
        else:
            enabled = (settings['desktop'] and not settings['exceptions']) if args.desktop else active(settings)
            settings['desktop'] = not enabled if args.action == 'toggle' else args.action == 'on'
            settings['exceptions'] = []
        write_settings(config(PREFERENCE), settings)
        if args.action == 'autohide' or (args.action in ('buttons', *SNAP_OPTIONS) and not active(settings)):
            return 0
        if active(settings):
            probe(hypr)
        hypr.run('reload', 'config-only')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
