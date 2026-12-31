"""Lock files for root-only Eitr state.

The locks live in /var/lib/eitr, which other accounts can list. A lock file they could open
would let them take the lock (flock works on a read-only descriptor) and stall System Update
or the boot guard, so every open makes the file root-only and refuses a symlink.
"""
import contextlib
import fcntl
import os

FLAGS = os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC


def _open(path, create=True):
    descriptor = os.open(path, FLAGS | (os.O_CREAT if create else 0), 0o600)
    os.fchmod(descriptor, 0o600)
    return descriptor


@contextlib.contextmanager
def held(path, blocking=True):
    """Hold an exclusive lock on path; BlockingIOError when blocking is False and it is taken."""
    descriptor = _open(path)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        yield
    finally:
        os.close(descriptor)


def is_held(path):
    """Whether another process holds the lock; a missing lock file is not held."""
    try:
        descriptor = _open(path, create=False)
    except FileNotFoundError:
        return False
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return False
    except BlockingIOError:
        return True
    finally:
        os.close(descriptor)
