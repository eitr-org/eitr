"""Files Eitr places in the shared Windows folder, which Windows can also write.

Windows could leave a link where Eitr expects its own file or folder, so nothing here
follows one: Eitr's `.eitr` folder must be a real folder, files are opened without
following a final link, and a folder Eitr clears is unlinked rather than entered.
"""
import os
from pathlib import Path
import shutil


def eitr_folder(shared):
    """The shared folder's `.eitr`, created when missing; refused when it is a link."""
    folder = Path(shared) / ".eitr"
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise ValueError(f"{folder} is not a folder Eitr created.")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def write_shared_file(path, content):
    """Replace a file's content without following a link at its path."""
    data = content.encode("utf-8") if isinstance(content, str) else content
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW | os.O_CLOEXEC
    descriptor = os.open(path, flags, 0o644)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(data)


def clear_shared_dir(path):
    """Remove a folder Eitr fills, or the link Windows left in its place."""
    target = Path(path)
    if target.is_symlink() or target.is_file():
        target.unlink()
    elif target.exists():
        shutil.rmtree(target)
