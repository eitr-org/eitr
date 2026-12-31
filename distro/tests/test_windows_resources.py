#!/usr/bin/env python3
import contextlib
import io
import os
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "walker/tests"))
sys.path.insert(0, str(ROOT / "distro/lib"))
from home_isolation import setUpModule, tearDownModule  # noqa: F401, E402
from eitr_windows import cli, config, resources, runtime, wizard  # noqa: E402

SETTINGS = dict(edition="11", ram_gb=6, cores=4, disk_gb=64, username="alice", language="English",
                region="en-US", keyboard="en-US", idle_minutes=15)


class DiskChoiceTests(unittest.TestCase):
    def test_disk_only_grows_and_fits_the_free_space(self):
        self.assertEqual(resources.disk_choices(64, 200), [64, 96, 128, 192])
        self.assertEqual(resources.disk_choices(128, 30), [128])
        self.assertEqual(resources.disk_choices(100, 1000), [100, 128, 192, 256, 384, 512])

    def test_growth_is_measured_against_the_applied_disk(self):
        self.assertEqual(resources.disk_choices(128, 74, applied=64), [128])
        self.assertEqual(resources.disk_choices(128, 200, applied=64), [128, 192])

    def test_steps_keep_current_values_beyond_todays_caps(self):
        steps = resources.resource_steps(dict(SETTINGS, ram_gb=24, cores=12), total_ram=16, total_cores=8, free_gb=30)
        values = {step.key: [value for _, value in step.options] for step in steps}
        self.assertIn(24, values["ram_gb"])
        self.assertIn(12, values["cores"])
        self.assertEqual(values["disk_gb"], [64])
        self.assertEqual({step.key: step.default for step in steps}, {"ram_gb": 24, "cores": 12, "disk_gb": 64})


class ResourceFlowTests(unittest.TestCase):
    def install(self):
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        base = home / "windows"
        config.write_installation(dict(SETTINGS, shared_dir=str(home / "Windows")), "secret", base)
        return base

    def run_flow(self, base, answers, state="stopped", confirmed=True):
        calls = {"stop": Mock(), "start": Mock(), "confirm": Mock(return_value=confirmed)}
        collector = answers if callable(answers) else Mock(return_value=answers) if not isinstance(answers, BaseException) else Mock(side_effect=answers)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = resources.run_resources(
                base, collector=collector, confirm_fn=calls["confirm"], status_fn=lambda root: {"state": state},
                start_fn=calls["start"], stop_fn=calls["stop"], steps_fn=lambda settings: [])
        return status, calls, output.getvalue()

    def test_stopped_windows_saves_new_resources_and_keeps_the_password(self):
        base = self.install()
        status, calls, output = self.run_flow(base, {"ram_gb": 8, "cores": 6, "disk_gb": 128})
        self.assertEqual(status, 0)
        saved = config.load_config(base)
        self.assertEqual((saved["ram_gb"], saved["cores"], saved["disk_gb"]), (8, 6, 128))
        compose = (base / "compose.yml").read_text()
        self.assertIn('RAM_SIZE: "8G"', compose)
        self.assertIn('CPU_CORES: "6"', compose)
        self.assertIn('DISK_SIZE: "128G"', compose)
        self.assertEqual(config.read_password(base), "secret")
        self.assertIn("Extend Volume", output)
        calls["stop"].assert_not_called()
        calls["start"].assert_not_called()

    def test_running_windows_restarts_only_when_confirmed(self):
        base = self.install()
        status, calls, _ = self.run_flow(base, {"ram_gb": 8, "cores": 4, "disk_gb": 64}, state="running")
        self.assertEqual(status, 0)
        calls["stop"].assert_called_once_with(base)
        calls["start"].assert_called_once_with(base)
        base = self.install()
        status, calls, output = self.run_flow(base, {"ram_gb": 8, "cores": 4, "disk_gb": 64}, state="running", confirmed=False)
        self.assertEqual(status, 0)
        calls["stop"].assert_not_called()
        self.assertIn("next time it starts", output)
        self.assertEqual(config.load_config(base)["ram_gb"], 8)

    def test_unchanged_cancelled_installing_and_missing_change_nothing(self):
        base = self.install()
        before = (base / "compose.yml").read_text()
        self.assertEqual(self.run_flow(base, {"ram_gb": 6, "cores": 4, "disk_gb": 64})[0], 0)
        self.assertEqual(self.run_flow(base, KeyboardInterrupt())[0], 130)
        status, calls, output = self.run_flow(base, {"ram_gb": 8, "cores": 4, "disk_gb": 64}, state="installing")
        self.assertEqual(status, 1)
        self.assertIn("still installing", output)
        self.assertEqual((base / "compose.yml").read_text(), before)
        missing = Path(self.enterContext(tempfile.TemporaryDirectory())) / "none"
        self.assertEqual(self.run_flow(missing, {"ram_gb": 8, "cores": 4, "disk_gb": 64})[0], 1)

    def test_running_windows_declined_marks_resources_pending(self):
        base = self.install()
        self.run_flow(base, {"ram_gb": 8, "cores": 4, "disk_gb": 64}, state="running", confirmed=False)
        self.assertTrue(config.pending_marker(base).exists())
        with patch("eitr_windows.runtime.check_kvm", return_value=(True, "")), \
                patch("eitr_windows.runtime.check_docker", return_value=Mock(ok=True)), \
                patch("eitr_windows.runtime.enable_idle_timer"):
            runtime.start_vm(base, runner=Mock(return_value=Mock(returncode=0, stdout="", stderr="")))
        self.assertFalse(config.pending_marker(base).exists())

    def start(self, base, state):
        def runner(command, **_):
            if command[:2] == ["docker", "inspect"]:
                return Mock(returncode=0, stdout=f"{state}|0|", stderr="")
            return Mock(returncode=0, stdout="", stderr="")
        with patch("eitr_windows.runtime.check_kvm", return_value=(True, "")), \
                patch("eitr_windows.runtime.check_docker", return_value=Mock(ok=True)), \
                patch("eitr_windows.runtime.enable_idle_timer"):
            runtime.start_vm(base, runner=runner)

    def test_starting_a_running_windows_never_recreates_it(self):
        base = self.install()
        self.run_flow(base, {"ram_gb": 8, "cores": 4, "disk_gb": 64}, state="running", confirmed=False)
        calls = []
        def runner(command, **_):
            calls.append(command)
            if command[:2] == ["docker", "inspect"]:
                return Mock(returncode=0, stdout="running|0|", stderr="")
            return Mock(returncode=0, stdout="", stderr="")
        with patch("eitr_windows.runtime.check_kvm", return_value=(True, "")), \
                patch("eitr_windows.runtime.check_docker", return_value=Mock(ok=True)), \
                patch("eitr_windows.runtime.enable_idle_timer"):
            runtime.start_vm(base, runner=runner)
        self.assertFalse(any("compose" in command for command in calls))
        self.assertTrue(config.pending_marker(base).exists())

    def test_browser_console_port_is_published_only_while_installing(self):
        base = self.install()
        config.write_private(config.installing_marker(base), "installing\n")
        self.assertTrue(config.sync_compose(base))
        self.assertIn('"127.0.0.1:8006:8006"', (base / "compose.yml").read_text())
        self.start(base, "running")
        config.installing_marker(base).unlink()
        self.start(base, "running")
        self.assertIn("8006", (base / "compose.yml").read_text())
        self.start(base, "exited")
        self.assertNotIn("8006", (base / "compose.yml").read_text())
        self.assertFalse(config.sync_compose(base))

    def test_a_new_install_publishes_the_browser_console(self):
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        base = home / "windows"
        answers = dict(SETTINGS, shared_dir=str(home / "Windows"))
        runner = Mock(return_value=Mock(returncode=0, stdout="", stderr=""))
        with patch.object(wizard, "forget_rdp_certificate"), patch.object(wizard, "enable_idle_timer"), \
                patch.object(wizard, "show_launcher"):
            wizard.apply_install(answers, base=base, runner=runner, notifier=Mock())
        self.assertIn('"127.0.0.1:8006:8006"', (base / "compose.yml").read_text())

    def test_changes_made_during_the_review_win(self):
        base = self.install()
        def bump(title, steps):
            config.write_settings(dict(config.load_config(base), disk_gb=128), base)
            return {"ram_gb": 8, "cores": 4, "disk_gb": 96}
        status, _, output = self.run_flow(base, bump)
        self.assertEqual(status, 1)
        self.assertIn("changed while you were choosing", output)
        self.assertEqual(config.load_config(base)["disk_gb"], 128)
        def remove(title, steps):
            shutil.rmtree(base)
            return {"ram_gb": 8, "cores": 4, "disk_gb": 64}
        base = self.install()
        self.assertEqual(self.run_flow(base, remove)[0], 1)
        self.assertFalse(base.exists())

    def test_interrupted_save_is_repaired(self):
        base = self.install()
        (base / "compose.yml").write_text("RAM_SIZE: stale\n")
        self.assertEqual(self.run_flow(base, {"ram_gb": 6, "cores": 4, "disk_gb": 64})[0], 0)
        self.assertEqual((base / "compose.yml").read_text(), config.compose_text(config.load_config(base), base))

    def test_remove_keeps_files_when_docker_cannot_stop_the_container(self):
        base = self.install()
        runner = Mock(return_value=Mock(returncode=1, stderr="Cannot connect to the Docker daemon", stdout=""))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            status = wizard.run_remove(base, runner=runner, confirm_fn=lambda question: True,
                                       prompt_fn=lambda prompt: wizard.REMOVE_CONFIRMATION)
        self.assertEqual(status, 1)
        self.assertTrue(config.is_installed(base))

    def test_shrinking_the_disk_is_refused(self):
        base = self.install()
        with self.assertRaises(ValueError):
            self.run_flow(base, {"ram_gb": 6, "cores": 4, "disk_gb": 32})
        self.assertEqual(config.load_config(base)["disk_gb"], 64)


class ReinstallTests(unittest.TestCase):
    def test_setup_runs_only_after_removal_succeeds(self):
        install = Mock(return_value=0)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(resources.run_reinstall("base", remove_fn=Mock(return_value=130), install_fn=install), 130)
            install.assert_not_called()
            self.assertEqual(resources.run_reinstall("base", remove_fn=Mock(return_value=0), install_fn=install), 0)
        install.assert_called_once_with("base")

    def test_cli_offers_both_commands(self):
        commands = cli.build_parser()._subparsers._group_actions[0].choices
        self.assertIn("resources", commands)
        self.assertIn("reinstall", commands)


class LauncherMigrationTests(unittest.TestCase):
    def run_migration(self, directory, existing, installed=False):
        system = Path(directory) / "system"
        (system / "applications").mkdir(parents=True)
        (system / "applications" / config.LAUNCHER_ID).write_text(
            "[Desktop Entry]\nName=Windows\nExec=new-window\nNoDisplay=true\n")
        environment = {"XDG_DATA_DIRS": str(system), "XDG_DATA_HOME": str(Path(directory) / "home")}
        with patch.dict(os.environ, environment):
            if installed:
                config.data_dir().mkdir(parents=True)
                config.compose_path().write_text("services: {}\n")
                config.config_path().write_text("{}\n")
            if existing:
                config.launcher_path().parent.mkdir(parents=True)
                config.launcher_path().write_text(existing)
            runpy.run_path(str(ROOT / "distro/migrations/20261228213000-windows-launcher.py"))
            return config.launcher_path().read_text() if config.launcher_path().exists() else None

    def test_existing_launcher_opens_the_window(self):
        with tempfile.TemporaryDirectory() as directory:
            text = self.run_migration(directory, existing="[Desktop Entry]\nName=Windows\nExec=eitr-windows desktop\n")
        self.assertIn("Exec=new-window", text)
        self.assertNotIn("NoDisplay", text)

    def test_homes_without_windows_get_no_launcher(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertIsNone(self.run_migration(directory, existing=None))

    def test_installed_windows_without_a_launcher_gets_one(self):
        with tempfile.TemporaryDirectory() as directory:
            text = self.run_migration(directory, existing=None, installed=True)
        self.assertIn("Exec=new-window", text)
        self.assertNotIn("NoDisplay", text)

    def test_hidden_or_custom_launchers_are_kept(self):
        for entry in ("[Desktop Entry]\nName=Windows\nExec=eitr-windows desktop\nHidden=true\n",
                      "[Desktop Entry]\nName=My Windows\nExec=my-own-command\n"):
            with self.subTest(entry=entry), tempfile.TemporaryDirectory() as directory:
                self.assertEqual(self.run_migration(directory, existing=entry), entry)


if __name__ == "__main__":
    unittest.main()
