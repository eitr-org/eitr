"""Keep tests that fake the home folder away from the real one.

A desktop session exports XDG_CONFIG_HOME, XDG_CACHE_HOME and friends, and
eitr_paths prefers them over Path.home(). A test run outside tools/check.sh
would then write its fixtures into the owner's real config and cache, for
example pointing the saved wallpaper at a deleted temporary image. Import
setUpModule and tearDownModule from here in any test module that patches
Path.home(). HOME itself also points at a throwaway folder for the module, so a
test that forgets to patch it still cannot reach the real home.
"""
import os
import tempfile
from unittest.mock import patch

_XDG_FOLDERS = patch.dict(os.environ, {name: "" for name in (
    "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME", "XDG_DATA_HOME")})


_HOME = None
_HOME_FOLDER = None


def setUpModule():
    global _HOME, _HOME_FOLDER
    _XDG_FOLDERS.start()
    _HOME = tempfile.TemporaryDirectory(prefix="eitr-test-home-")
    _HOME_FOLDER = patch.dict(os.environ, {"HOME": _HOME.name})
    _HOME_FOLDER.start()


def tearDownModule():
    _HOME_FOLDER.stop()
    _HOME.cleanup()
    _XDG_FOLDERS.stop()
