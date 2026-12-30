"""Windowed CLI, theme projection and plugin compatibility, with no compositor."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import eitr_windowed as mode

original = mode.hide_app_buttons
from eitr_paths import config, write_settings

ROOT = Path(__file__).resolve().parents[2]


class WindowedTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.enterContext(patch.dict(os.environ, HOME=temporary.name, XDG_CONFIG_HOME=temporary.name,
                                     XDG_STATE_HOME=temporary.name, HYPRLAND_INSTANCE_SIGNATURE="test"))
        self.enterContext(patch.object(mode, "PLUGIN", self.folder))
        self.hypr = self.enterContext(patch.object(mode, "Hypr")).return_value
        # Never touch the running session's GNOME settings.
        self.layouts = self.enterContext(patch.object(mode, "hide_app_buttons"))
        self.hypr.query.return_value = {"commit": "a" * 40}
        self.folder.joinpath("hyprland-commit").write_text("a" * 40 + "\n")
        self.folder.joinpath("hyprbars.so").touch()

    def test_scope_and_status_survive_independent_changes(self):
        self.assertFalse(mode.active(mode.preferences()))
        mode.main(["toggle", "--workspace", "12"])
        mode.main(["on", "--workspace", "12"])
        mode.main(["buttons", "mac"])
        mode.main(["autohide", "on"])
        self.assertEqual(mode.preferences(), dict(desktop=False, exceptions=[12], buttons="mac", autoHide=True,
                                                  snap=True, snapLayouts=True, snapAssist=True))
        for arguments, expected in [([], "on"), (["--desktop"], "off"), (["--workspace", "12"], "on")]:
            with redirect_stdout(StringIO()) as output:
                mode.main(["status", *arguments])
            self.assertEqual(output.getvalue().strip(), expected)
        mode.main(["on", "--desktop"])
        mode.main(["off", "--workspace", "3"])
        self.assertTrue(mode.selected(mode.preferences(), 12))
        self.assertFalse(mode.selected(mode.preferences(), 3))
        mode.main(["off"])
        self.assertFalse(mode.active(mode.preferences()))
        self.assertEqual(mode.preferences()["buttons"], "mac")
        self.hypr.run.assert_called_with("reload", "config-only")

    def test_snap_switches_are_independent_and_default_on(self):
        self.assertTrue(all(mode.preferences()[option] for option in mode.SNAP_OPTIONS))
        for option in mode.SNAP_OPTIONS:
            mode.main([option, "off"])
        self.hypr.run.assert_not_called()
        mode.main(["on", "--workspace", "3"])
        mode.main(["snapAssist", "on"])
        self.hypr.run.assert_called_with("reload", "config-only")
        result = mode.projection(mode.preferences())
        self.assertTrue(result["snapAssist"])
        self.assertFalse(result["snap"] or result["snapLayouts"])
        self.assertTrue(mode.selected(mode.preferences(), 3))

    def test_public_command_read_only_and_rejects_invalid_scope(self):
        for args, code in [(["status"], 0), (["on", "--workspace", "0"], 2),
                           (["off", "--workspace", "1", "--desktop"], 2)]:
            run = subprocess.run([str(ROOT / "distro/bin/eitr"), "windowed", *args], capture_output=True, text=True)
            self.assertEqual(run.returncode, code, run.stderr)
            if not code:
                self.assertEqual(run.stdout.strip(), "off")
        self.assertFalse(config(mode.PREFERENCE).exists())

    def test_exact_commit_and_session_required(self):
        mode.main(["on"])
        self.assertTrue(mode.projection(mode.preferences())["verified"])
        with patch.dict(os.environ, HYPRLAND_INSTANCE_SIGNATURE="other"):
            self.assertFalse(mode.projection(mode.preferences())["verified"])
            self.assertTrue(mode.projection(mode.preferences())["probe"])
        with patch.object(mode.subprocess, "run") as notify:
            notify.return_value.returncode = 0
            for commit in ("b" * 40, "a" * 8, ""):
                self.folder.joinpath("hyprland-commit").write_text(commit)
                mode.main(["on"])
                self.assertFalse(mode.projection(mode.preferences())["verified"])
            notify.assert_called_once()
        self.assertTrue(mode.active(mode.preferences()))

    def test_theme_projection_reads_current_inputs_each_reload(self):
        mode.main(["on"])
        palette = config("theme/current/colors.toml")
        palette.parent.mkdir(parents=True)
        write_settings(config("eitr/font.json"), {"family": "Test Font"})
        write_settings(config("quickshell/desktop-bar/bar-settings.json"), {"appearance": "transparent"})
        for color in ("123456", "abcdef"):
            palette.write_text(f'background = "#{color}"\n')
            result = mode.projection(mode.preferences())
            self.assertEqual(result["background"], color)
            self.assertEqual(result["font"], "Test Font")
            self.assertTrue(result["blur"])
            self.assertEqual(result["alpha"], "61")
        # Title bars follow every bar appearance, including the website palette in both modes.
        for appearance, expected in (("solid", ("abcdef", "ff", False)), ("clear", ("abcdef", "61", True)),
                                     ("website", ("130f0f", "ff", False))):
            write_settings(config("quickshell/desktop-bar/bar-settings.json"), {"appearance": appearance})
            result = mode.projection(mode.preferences())
            self.assertEqual((result["background"], result["alpha"], result["blur"]), expected)
        config("theme/current/light.mode").touch()
        result = mode.projection(mode.preferences())
        self.assertEqual((result["background"], result["foreground"]), ("fbf6ed", "292521"))

    def test_missing_binary_unreadable_metadata_and_failed_queries_skip_plugin(self):
        self.folder.joinpath("hyprbars.so").unlink()
        self.assertFalse(mode.compatible("a" * 40))
        self.folder.joinpath("hyprbars.so").touch()
        self.folder.joinpath("hyprland-commit").write_bytes(b"\xff")
        self.assertFalse(mode.compatible("a" * 40))
        self.folder.joinpath("hyprland-commit").write_text("a" * 40)
        self.hypr.query.side_effect = [subprocess.TimeoutExpired("version", 15), None, {"commit": "a" * 8}]
        with patch.object(mode.subprocess, "run") as notify:
            notify.return_value.returncode = 0
            for _ in range(3):
                mode.main(["on"])
                self.assertFalse(mode.projection(mode.preferences())["verified"])
            notify.assert_called_once()

    def test_menu_rows_and_anchors(self):
        rows = json.loads((ROOT / "elephant/menu-rows/style.json").read_text())
        self.assertFalse(any(row.get("submenu") == "windowed" for row in rows))
        rows = json.loads((ROOT / "elephant/menu-rows/window-layout.json").read_text())
        self.assertEqual(next(row for row in rows if row["submenu"] == "windowed")["subtext"], ">")
        mode.main(["on", "--desktop"])
        mode.main(["off", "--workspace", "2"])
        script = """
        jsonDecode = function(raw)
            if raw:find('exceptions') then return {desktop=true, exceptions={2}} end
            return {}
        end
        dofile("elephant/menus/windowed.lua")
        assert(Parent=="window-layout")
        local rows = {}
        for _,entry in ipairs(GetEntries("")) do rows[entry.Text]=entry end
        assert(rows["Workspace 2"].State[1]=="current")
        assert(rows["Workspace 2"].Actions.open=="eitr windowed toggle --workspace 2")
        assert(rows["Workspace 1"].State[1]==nil and rows["Windows (right)"].State[1]=="current")
        dofile("elephant/menus/bar-dock.lua")
        local dock=GetEntries("")
        assert(#dock==1 and dock[1].State[1]=="current" and dock[1].Actions.open=="true")
        """
        subprocess.run(["lua", "-e", script], cwd=ROOT, check=True)

    def test_app_frames_are_synced_on_every_compositor_load_only(self):
        mode.main(["on", "--desktop"])
        self.layouts.assert_not_called()
        mode.main(["frames"])
        self.layouts.assert_called_once_with()

    def test_app_buttons_are_hidden_unless_the_person_chose_a_layout(self):
        def gsettings(current):
            calls = []
            def run(command, **options):
                calls.append(command[1:])
                return subprocess.CompletedProcess(command, 0, stdout=f"'{current}'\n")
            return calls, run
        for current, expected in (("appmenu:close", True), ("close,minimize,maximize:", True),
                                  (":minimize,maximize,close", True), (":", False), ("close:", False)):
            calls, run = gsettings(current)
            with self.subTest(current=current), patch.object(mode.subprocess, "run", run):
                original()
                self.assertEqual(calls[1:], [["set", *mode.BUTTON_SCHEMA, ":"]] if expected else [])
        with patch.object(mode.subprocess, "run", side_effect=FileNotFoundError):
            original()
