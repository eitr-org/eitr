"""Files Eitr places in the shared Windows folder, which Windows can also write.

Windows could leave a link where Eitr expects its own file or folder, so nothing here
follows one: Eitr's `.eitr` folder must be a real folder, files are opened without
following a final link, and a folder Eitr clears is unlinked rather than entered.
"""
import os
from pathlib import Path
import shutil
import stat

from eitr_i18n import tr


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


def read_shared_file(path, limit):
    """At most `limit` bytes of a regular file, opened without following a link; larger
    files, links and anything else are refused with ValueError."""
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK)
    except OSError as error:
        raise ValueError(f"{path} is not a file Windows wrote.") from error
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        raise ValueError(f"{path} is not a regular file.")
    with os.fdopen(descriptor, "rb") as handle:
        data = handle.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"{path} is larger than {limit} bytes.")
    return data


def shared_folder_problem(path):
    """Why `path` cannot be the folder shared with Windows, or None. A link would share
    whatever it points to, so only a real folder (or one Eitr will create) is accepted."""
    folder = Path(path)
    if folder.is_symlink():
        return tr("{path} is a link; Windows would get whatever it points to. Replace it with a real folder.", path=str(folder))
    if folder.exists() and not folder.is_dir():
        return tr("{path} exists and is not a folder; move it so Eitr can create the shared folder.", path=str(folder))
    return None


def existing_items(path):
    """How many entries the folder already holds (0 when it does not exist yet)."""
    try:
        return sum(1 for _entry in os.scandir(path))
    except FileNotFoundError:
        return 0
