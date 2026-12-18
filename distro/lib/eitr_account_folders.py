"""Shared Git and AI account folder choices and Walker confirmation."""
from pathlib import Path
import subprocess

from eitr_paths import code
from eitr_i18n import tr


def project_folders():
    """Likely project folders: ~/Development and the folders directly inside it."""
    base = Path.home() / 'Development'
    found = [base] if base.is_dir() else []
    if base.is_dir():
        found += sorted((path for path in base.iterdir() if path.is_dir() and not path.name.startswith('.')),
                        key=lambda path: path.name.casefold())
    return [str(path) for path in found]


def short(path):
    path = Path(path)
    return str(Path('~') / path.relative_to(Path.home())) if path.is_relative_to(Path.home()) else str(path)


def walker(options, placeholder):
    """Choose with Walker's dmenu; None when dismissed."""
    result = subprocess.run([str(code('walker/bin/walker')), '--dmenu', '--placeholder', placeholder,
                             '--width', '600', '--minheight', '100'],
                            input=''.join(option + '\n' for option in options), text=True, capture_output=True)
    answer = result.stdout.strip()
    return answer if result.returncode == 0 and answer in options else None


def approved(question, picker=None):
    return (picker or walker)([tr('Cancel'), tr('Confirm')], question) == tr('Confirm')
