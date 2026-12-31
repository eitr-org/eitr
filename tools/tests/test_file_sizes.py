"""Source files over the size limit are a recorded decision, never an accident.

tools/file-size-baseline.json holds the limit and every file allowed above it, each
with its current size and a one-line reason. A file over the limit must be listed;
a listed file may grow only when the same change updates its size (and reason).
"""
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "tools/file-size-baseline.json"
EXTENSIONS = {".qml", ".js", ".py", ".lua", ".sh"}
SHEBANG = re.compile(rb"^#!.*(?:/|\s)(?:python3?|bash|sh)(?:\s|$)")
# Files written by generators from their own sources.
GENERATED = {"quickshell/Eitr/Catalogs.js", "quickshell/desktop-bar/ChoiceLists.js",
             "distro/lib/eitr_choice_lists.py", "elephant/choice-lists.lua"}
# Translation tables written by tools/i18n-build.py.
GENERATED_FOLDERS = ("i18n/",)


def is_script_without_extension(path):
    if path.suffix:
        return False
    with path.open("rb") as handle:
        return bool(SHEBANG.match(handle.readline(256)))


def source_files(root=ROOT):
    listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                            cwd=root, capture_output=True, text=True, check=True).stdout.split("\0")
    for name in listed:
        if not name:
            continue
        path = root / name
        # Test runs leave tmp* folders in the checkout while they run.
        if ("/tests/" in name or name.startswith(("website/", "tmp", *GENERATED_FOLDERS)) or name in GENERATED
                or path.is_symlink() or not path.is_file()):
            continue
        if path.suffix not in EXTENSIONS and not is_script_without_extension(path):
            continue
        with path.open(errors="ignore") as handle:
            lines = sum(1 for _ in handle)
        yield name, lines


class FileSizeTests(unittest.TestCase):
    def test_large_files_are_listed_with_a_reason(self):
        baseline = json.loads(BASELINE.read_text())
        limit, allowed = baseline["limit"], baseline["files"]
        problems = []
        for name, lines in source_files():
            entry = allowed.get(name)
            if lines <= limit:
                continue
            if entry is None:
                problems.append(f"{name} has {lines} lines: split it by responsibility, or list it "
                                f"in tools/file-size-baseline.json with its size and the reason it stays whole")
            elif lines > entry["lines"]:
                problems.append(f"{name} grew to {lines} lines (recorded {entry['lines']}): "
                                "update its entry if growing it was intended")
        self.assertEqual(problems, [], "\n".join(problems))

    def test_every_entry_has_a_reason(self):
        for name, entry in json.loads(BASELINE.read_text())["files"].items():
            with self.subTest(file=name):
                self.assertIsInstance(entry["lines"], int)
                self.assertTrue(entry.get("reason", "").strip())

    def test_extensionless_scripts_with_shebangs_are_checked(self):
        tracked = dict(source_files())
        self.assertIn("distro/bin/eitr-config", tracked)
        self.assertIn("distro/archinstall/eitr-guided-install", tracked)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            (root / "distro/bin").mkdir(parents=True)
            (root / "walker/bin").mkdir(parents=True)
            (root / "distro/bin/tool-py").write_text("#!/usr/bin/env python3\nprint('ok')\n")
            (root / "walker/bin/tool-bash").write_text("#!/usr/bin/env bash\necho ok\n")
            (root / "walker/bin/tool-sh").write_text("#!/bin/sh\necho ok\n")
            (root / "distro/bin/README").write_text("plain text\nno shebang\n")
            found = dict(source_files(root))
            self.assertEqual(found, {
                "distro/bin/tool-py": 2,
                "walker/bin/tool-bash": 2,
                "walker/bin/tool-sh": 2,
            })


if __name__ == "__main__":
    unittest.main()
