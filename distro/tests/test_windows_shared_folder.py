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


    def test_reads_are_capped_and_never_follow_a_link(self):
        listing = self.home / "apps.json"
        listing.write_bytes(b"x" * 10)
        self.assertEqual(shared_folder.read_shared_file(listing, 10), b"x" * 10)
        with self.assertRaises(ValueError):
            shared_folder.read_shared_file(listing, 9)
        link = self.home / "linked.json"
        link.symlink_to(self.secret)
        with self.assertRaises(ValueError):
            shared_folder.read_shared_file(link, 1024)
        with self.assertRaises(ValueError):
            shared_folder.read_shared_file(self.outside, 1024)

    def test_an_enabled_launcher_keeps_its_program_when_a_same_named_app_goes(self):
        base, _ = install_vm(self.home, remoteapp_enabled=True)
        first = {"name": "Editor", "exe": r"C:\\one\\editor.exe", "args": "", "description": "", "icon": ""}
        second = {"name": "Editor", "exe": r"C:\\two\\editor.exe", "args": "", "description": "", "icon": ""}
        stored = launchers.store_discovered_apps([dict(first, id="editor"), dict(second, id="editor-2")], base=base)
        self.assertEqual([app["id"] for app in stored], ["editor", "editor-2"])
        launchers.set_app_enabled("editor", True, base=base)
        refreshed = launchers.store_discovered_apps([dict(second, id="editor")], base=base)
        self.assertEqual(refreshed[0]["id"], "editor-2")
        self.assertFalse(refreshed[0]["enabled"])
        self.assertIsNone(next((app for app in refreshed if app["id"] == "editor"), None))
        moved = launchers.store_discovered_apps([dict(first, id="editor-2"), dict(second, id="editor")], base=base)
        self.assertEqual({app["exe"]: app["id"] for app in moved}, {first["exe"]: "editor", second["exe"]: "editor-2"})
        self.assertFalse(any(app["enabled"] for app in moved))

    def test_setup_refuses_a_linked_shared_folder_and_shows_existing_files(self):
        from eitr_windows import preflight, wizard
        shared = self.home / "Windows"
        shared.symlink_to(self.outside)
        self.assertIn("is a link", shared_folder.shared_folder_problem(shared))
        with patch.object(preflight, "check_kvm", return_value=(True, "")), \
                patch.object(preflight, "check_docker", return_value=preflight.DockerStatus(ok=True, mode="system")):
            report = preflight.run_preflight(target=self.home, shared=shared)
        self.assertFalse(report.ok)
        with self.assertRaises(RuntimeError):
            wizard.apply_install({"shared_dir": str(shared)}, base=self.home / "windows")
        self.assertFalse((self.home / "windows").exists())
        shared.unlink()
        shared.mkdir()
        (shared / "notes.txt").write_text("mine\n")
        with patch.object(wizard, "shared_dir", return_value=shared):
            steps = wizard.build_steps(report, environment={"LANG": "en_US.UTF-8"},
                                       hypr_state=Path("/nonexistent"), vconsole=Path("/nonexistent"))
        step = next(step for step in steps if step.key == "shared_dir")
        self.assertEqual(step.default, str(shared))
        self.assertIn("Items already in this folder: 1.", step.description)

if __name__ == "__main__":
    unittest.main()
