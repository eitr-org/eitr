"""A plugin's own saved data: one folder per plugin that removal offers to delete."""
import os
import shutil
import stat

from eitr_paths import data
from eitr_plugin_manifest import identifier

# Counting stops here so a folder with a huge number of files cannot stall the Store.
COUNT_LIMIT = 200_000


def folder(plugin_id):
    """$XDG_DATA_HOME/eitr/plugin-data/<id>: widget instance data and anything the plugin saves."""
    return data('eitr/plugin-data') / identifier(plugin_id)


def size(plugin_id):
    """Bytes stored in the plugin's data folder, without following symlinks; 0 when it has none."""
    root = folder(plugin_id)
    if root.is_symlink() or not root.is_dir():
        return 0
    total = counted = 0
    for directory, _folders, files in os.walk(root):
        for name in files:
            counted += 1
            if counted > COUNT_LIMIT:
                return total
            try:
                info = os.lstat(os.path.join(directory, name))
            except OSError:
                continue
            total += info.st_size if stat.S_ISREG(info.st_mode) else 0
    return total


def size_text(num_bytes):
    value = float(num_bytes)
    for unit in ('B', 'KiB', 'MiB', 'GiB'):
        if value < 1024 or unit == 'GiB':
            return f'{int(value)} B' if unit == 'B' else f'{value:.1f} {unit}'
        value /= 1024


def delete(plugin_id):
    """Delete the data folder; rmtree removes symlinks inside it without following them."""
    root = folder(plugin_id)
    if root.is_symlink():
        raise ValueError('Plugin data folder must not be a symlink')
    if root.is_dir():
        shutil.rmtree(root)
