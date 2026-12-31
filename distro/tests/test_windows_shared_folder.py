"""Windows can write the shared folder, so Eitr never follows a link it finds there."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "walker/tests"))
from home_isolation import setUpModule, tearDownModule  # noqa: F401, E402

from eitr_windows import apps, launchers, shared_folder  # noqa: E402
from test_windows_apps import VALID_PNG, install_vm  # noqa: E402


class SharedFolderTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, {"HOME": str(self.home), "XDG_DATA_HOME": str(self.home / ".local/share")}))
        self.outside = self.home / "outside"
        self.outside.mkdir()
        self.secret = self.outside / "secret"
        self.secret.write_text("keep\n")

    def test_a_linked_eitr_folder_is_refused(self):
        shared = self.home / "Windows"
        shared.mkdir()
        (shared / ".eitr").symlink_to(self.outside)
        with self.assertRaises(ValueError):
            shared_folder.eitr_folder(shared)
        real = self.home / "Real"
        self.assertTrue(shared_folder.eitr_folder(real).is_dir())

    def test_files_are_not_written_through_a_link(self):
        link = self.home / "script.cmd"
        link.symlink_to(self.secret)
        with self.assertRaises(OSError):
            shared_folder.write_shared_file(link, "echo replaced\n")
        self.assertEqual(self.secret.read_text(), "keep\n")

    def test_clearing_a_linked_folder_removes_only_the_link(self):
        link = self.home / "discovery"
        link.symlink_to(self.outside)
        shared_folder.clear_shared_dir(link)
        self.assertFalse(link.exists() or link.is_symlink())
        self.assertEqual(self.secret.read_text(), "keep\n")

    def test_enable_script_is_not_written_through_a_link(self):
        base, shared = install_vm(self.home, remoteapp_enabled=False)
        apps.enable_script_path(shared).symlink_to(self.secret)
        with self.assertRaises(OSError):
            apps.enable_remoteapp(base)
        self.assertEqual(self.secret.read_text(), "keep\n")

    def test_linked_or_oversized_icons_are_not_copied(self):
        base, _ = install_vm(self.home, remoteapp_enabled=True)
        icons = self.home / "icons"
        icons.mkdir()
        target = self.outside / "real.png"
        target.write_bytes(VALID_PNG)
        (icons / "linked.png").symlink_to(target)
        (icons / "huge.png").write_bytes(VALID_PNG + b"\x00" * launchers.MAX_ICON_BYTES)
        (icons / "fine.png").write_bytes(VALID_PNG)
        entries = [
            {"id": name, "name": name.title(), "exe": rf"C:\{name}.exe", "args": "", "description": "", "icon": f"{name}.png"}
            for name in ("linked", "huge", "fine")
        ]
        stored = launchers.store_discovered_apps(entries, source_icons_dir=icons, base=base)
        self.assertEqual([bool(entry["icon"]) for entry in stored], [False, False, True])


if __name__ == "__main__":
    unittest.main()
