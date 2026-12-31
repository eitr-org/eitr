"""Own idle timings and project them onto the shipped hypridle configuration."""
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from eitr_choice_lists import IDLE_DURATIONS
from eitr_paths import code, code_root, config, read_settings, write_settings

PREFERENCE = 'eitr/idle-settings.json'
GENERATED = 'eitr/hypridle.conf'
STEPS = {'dim': 840, 'lock': 900, 'screenOff': 1800, 'suspend': 3600}
MINUTES = {int(choice['value']) / 60: int(choice['value']) for choice in IDLE_DURATIONS}
LISTENER = re.compile(r'^listener \{\n    timeout = (\d+)\n.*?^\}\n', re.M | re.S)


def defaults():
    return {step: {'enabled': True, 'minutes': seconds / 60} for step, seconds in STEPS.items()}


def valid_minutes(value):
    return type(value) in (int, float) and value in MINUTES


def ordered(settings):
    seconds = [MINUTES[settings[step]['minutes']] for step in STEPS if settings[step]['enabled']]
    return all(earlier < later for earlier, later in zip(seconds, seconds[1:]))


def load(path):
    settings = defaults()
    try:
        saved = read_settings(path)
    except ValueError:
        return settings
    for step, fallback in settings.items():
        entry = saved.get(step)
        if isinstance(entry, dict):
            enabled, minutes = entry.get('enabled'), entry.get('minutes')
            if type(enabled) is bool:
                fallback['enabled'] = enabled
            if valid_minutes(minutes):
                fallback['minutes'] = minutes
    return settings if ordered(settings) else defaults()


def validate(settings):
    if (not isinstance(settings, dict) or set(settings) != set(STEPS)
            or any(not isinstance(entry, dict) or type(entry.get('enabled')) is not bool
                   or not valid_minutes(entry.get('minutes')) for entry in settings.values())):
        raise ValueError('Invalid idle settings')
    if not ordered(settings):
        raise ValueError('Enabled idle steps must have increasing delays')


def render(template, settings):
    validate(settings)
    listeners = list(LISTENER.finditer(template))
    if [int(listener[1]) for listener in listeners] != list(STEPS.values()):
        raise ValueError('Unexpected shipped hypridle listeners')
    general = template[:listeners[0].start()]
    blocks = [listener[0].replace(f'    timeout = {STEPS[step]}\n',
                                 f"    timeout = {MINUTES[settings[step]['minutes']]}\n", 1)
              for step, listener in zip(STEPS, listeners) if settings[step]['enabled']]
    return general + '\n'.join(blocks)


def project(path, content):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, prefix='.' + path.name,
                                     delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(content)
            output.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def locked(directory):
    # Both files share this directory. Serialize saves and launch-time projection.
    descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        os.close(descriptor)


def launch_config(root=None, *, generate=False):
    preference, generated = config(PREFERENCE), config(GENERATED)
    if not generate and not preference.is_file():
        # Until timings are saved, keep a hand-edited copy in ~/.config/hypr as before.
        legacy = config('hypr/hypridle.conf')
        return next((path for path in (generated, legacy) if path.is_file()), code('hypr/hypridle.conf', root))
    shipped = code_root(root) / 'hypr/hypridle.conf'
    preference.parent.mkdir(parents=True, exist_ok=True)
    with locked(preference.parent):
        project(generated, render(shipped.read_text(), load(preference)))
    return generated


def save(settings):
    preference, generated = config(PREFERENCE), config(GENERATED)
    content = render((code_root() / 'hypr/hypridle.conf').read_text(), settings)
    preference.parent.mkdir(parents=True, exist_ok=True)
    with locked(preference.parent):
        try:
            write_settings(preference, settings)
        except ValueError:
            # An unreadable schema or malformed JSON should not prevent recovery.
            project(preference, json.dumps({**settings, 'version': 1}, indent=2) + '\n')
        project(generated, content)
        subprocess.run(['bash', str(code('walker/scripts/actions/toggle/idle-lock.sh')),
                        'restart-if-running'], check=True, timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('summary')
    commands.add_parser('generate')
    commands.add_parser('save').add_argument('settings')
    arguments = parser.parse_args()
    if arguments.command == 'summary':
        print(json.dumps({'steps': load(config(PREFERENCE))}))
    elif arguments.command == 'generate':
        print(launch_config(generate=True))
    else:
        save(json.loads(arguments.settings))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
