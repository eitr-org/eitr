"""Root-only lock files: other accounts can neither open nor redirect them."""
import os
from pathlib import Path
import stat
import tempfile
import unittest

import eitr_root_lock


class RootLockTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def mode(self, path):
        return stat.S_IMODE(path.stat().st_mode)

    def test_new_and_existing_lock_files_become_owner_only(self):
        fresh = self.root / "fresh.lock"
        with eitr_root_lock.held(fresh):
            self.assertEqual(self.mode(fresh), 0o600)
        old = self.root / "old.lock"
        old.touch(mode=0o644)
        os.chmod(old, 0o644)
        with eitr_root_lock.held(old):
            pass
        self.assertEqual(self.mode(old), 0o600)
        old.chmod(0o644)
        self.assertFalse(eitr_root_lock.is_held(old))
        self.assertEqual(self.mode(old), 0o600)

    def test_symlinked_lock_file_is_refused(self):
        target = self.root / "elsewhere"
        target.write_text("keep")
        os.chmod(target, 0o644)
        link = self.root / "update.lock"
        link.symlink_to(target)
        with self.assertRaises(OSError), eitr_root_lock.held(link):
            pass
        with self.assertRaises(OSError):
            eitr_root_lock.is_held(link)
        self.assertEqual(self.mode(target), 0o644)

    def test_held_reports_contention_and_missing_files(self):
        lock = self.root / "update.lock"
        self.assertFalse(eitr_root_lock.is_held(lock))
        self.assertFalse(lock.exists())
        with eitr_root_lock.held(lock):
            self.assertTrue(eitr_root_lock.is_held(lock))
            with self.assertRaises(BlockingIOError), eitr_root_lock.held(lock, blocking=False):
                pass
        self.assertFalse(eitr_root_lock.is_held(lock))


if __name__ == "__main__":
    unittest.main()
