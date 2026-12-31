"""Mocked unit tests for Windows on Eitr (helper, preflight, wizard, RDP, idle stop, remove)."""
import contextlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "walker/tests"))
from home_isolation import setUpModule, tearDownModule  # noqa: F401, E402

from eitr_wizard import Cancelled, SetupWizard  # noqa: E402
from eitr_windows import cli, config, preflight, rdp, regional, runtime, wizard  # noqa: E402


def completed(returncode=0, stdout="", stderr=""):
    return subprocess.CompletedProcess([], returncode, stdout=stdout, stderr=stderr)


class WindowsConfigTests(unittest.TestCase):
    def use_zone(self, home, name):
        zoneinfo = home / "zoneinfo"
        target = zoneinfo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.touch()
        localtime = home / "localtime"
        localtime.symlink_to(target.relative_to(home))
        self.enterContext(patch.object(config, "ZONEINFO", zoneinfo))
        self.enterContext(patch.object(config, "LOCALTIME", localtime))

    def test_write_installation_creates_private_files_and_loopback_compose(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.use_zone(home, "America/Sao_Paulo")
            base = home / ".local/share/eitr/windows"
            shared = home / "Windows"
            secret = "Sup3rS3cretP4ssword12345"
            settings = {
                "edition": "11",
                "ram_gb": 6,
                "cores": 4,
                "disk_gb": 64,
                "username": "alice",
                "language": "English",
                "region": "en-US",
                "keyboard": "en-US",
                "shared_dir": str(shared),
            }
            config.write_installation(settings, secret, base=base)

            self.assertEqual(stat.S_IMODE(base.stat().st_mode), 0o700)
            oem = base / "oem"
            self.assertEqual(stat.S_IMODE(oem.stat().st_mode), 0o700)
            self.assertEqual(list(oem.iterdir()), [oem / "install.bat"])
            self.assertEqual(
                (oem / "install.bat").read_bytes(),
                (
                    'tzutil /s "E. South America Standard Time"\r\n'
                    'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Terminal Server\\TSAppAllowList" '
                    '/v fDisabledAllowList /t REG_DWORD /d 1 /f\r\n'
                    'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows NT\\Terminal Services" '
                    '/v fAllowUnlistedRemotePrograms /t REG_DWORD /d 1 /f\r\n'
                    'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Winlogon" '
                    '/v AutoAdminLogon /t REG_SZ /d 0 /f\r\n'
                ).encode("utf-8"),
            )
            self.assertTrue(config.load_config(base)["remoteapp_enabled"])
            self.assertTrue(shared.is_dir())
            for filename in ("compose.yml", "windows.env", "password", "config.json", "oem/install.bat"):
                target = base / filename
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600, filename)

            compose = (base / "compose.yml").read_text()
            self.assertNotIn("#", compose)
            self.assertNotIn(secret, compose)
            self.assertNotIn(secret, (base / "config.json").read_text())
            self.assertRegex(compose, r"image: dockurr/windows:[0-9.]+@sha256:[0-9a-f]{64}\n")
            self.assertNotIn("8006", compose)
            self.assertIn('"127.0.0.1:3389:3389/tcp"', compose)
            self.assertIn('"127.0.0.1:3389:3389/udp"', compose)
            volumes = compose.split("    volumes:\n")[1].split("    restart:")[0]
            self.assertEqual(volumes.splitlines(), [
                "      - ./storage:/storage",
                "      - ./oem:/oem:ro",
                f'      - "{shared}:/shared"',
            ])
            self.assertIn('restart: "no"', compose)
            self.assertIn("stop_grace_period: 2m", compose)
            self.assertEqual((base / "windows.env").read_text(), f"PASSWORD={secret}\n")
            self.assertEqual(config.read_password(base), secret)

    def test_install_skips_unknown_zone_and_does_not_reconfigure_existing_vm(self):
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.use_zone(home, 'Unknown/Zone" & echo unexpected')
        base = home / "windows"
        answers = dict(edition="11", ram_gb=6, cores=4, username="alice", language="English",
                       keyboard="en-US", shared_dir=home / "Windows")
        config.write_installation(dict(answers, disk_gb=64, region="en-US"), "secret", base)
        script = base / "oem/install.bat"
        self.assertNotIn(b"tzutil", script.read_bytes())
        self.assertIn(b"fDisabledAllowList", script.read_bytes())
        self.assertIn(b"fAllowUnlistedRemotePrograms", script.read_bytes())
        script.unlink()
        compose = base / "compose.yml"
        compose.write_text("existing compose file\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(wizard.run_install_wizard(base, preflight_fn=Mock(side_effect=AssertionError)), 0)
        self.assertFalse(script.exists())
        self.assertEqual(compose.read_text(), "existing compose file\n")

    def test_time_zone_handles_secondary_names_aliases_and_missing_localtime(self):
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.use_zone(home, "America/Recife")
        self.assertEqual(config.time_zone_script(), 'tzutil /s "SA Eastern Standard Time"\r\n')
        config.LOCALTIME.unlink()
        self.assertEqual(config.time_zone_script(), "")
        self.use_zone(home, "Asia/Kolkata")
        self.assertEqual(config.time_zone_script(), 'tzutil /s "India Standard Time"\r\n')

    def test_defaults_follow_eitr_locale_and_keyboard_layout(self):
        with tempfile.TemporaryDirectory() as directory:
            hypr_state = Path(directory) / "keyboard-layouts.lua"
            hypr_state.write_text('return { layout = "br,us", variant = "," }\n')
            self.assertEqual(regional.default_language({"LANG": "pt_BR.UTF-8"}), ("Portuguese", "pt-BR"))
            self.assertEqual(regional.default_keyboard({"LANG": "en_US.UTF-8"}, hypr_state=hypr_state), "pt-BR")

            vconsole = Path(directory) / "vconsole.conf"
            vconsole.write_text("KEYMAP=de-latin1\n")
            self.assertEqual(
                regional.default_keyboard({"LANG": "en_US.UTF-8"}, hypr_state=Path(directory) / "missing.lua", vconsole=vconsole),
                "de-DE",
            )

    def test_username_validation_rejects_reserved_and_bad_names(self):
        self.assertTrue(regional.valid_username("alice"))
        self.assertTrue(regional.valid_username("dev_01-user"))
        for bad in ("", "Administrator", "CON", "1user", "bad name", "a" * 21, "user;rm"):
            self.assertFalse(regional.valid_username(bad), bad)

    def test_editions_offer_only_unactivated_11_pro_and_out_of_support_10_pro(self):
        codes = [code for code, _ in config.EDITIONS]
        labels = [label for _, label in config.EDITIONS]
        self.assertEqual(codes, ["11", "10"])
        self.assertIn("Windows 11 Pro, not activated", labels[0])
        self.assertIn("Windows 10 Pro", labels[1])
        self.assertIn("out of support since October 2025", labels[1])
        joined = " ".join(labels).casefold()
        for forbidden in ("home", "enterprise", "ltsc", "evaluation"):
            self.assertNotIn(forbidden, joined)

        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "windows"
            for unsupported in ("11e", "11l", "11h", "10e", "10l"):
                with self.assertRaises(ValueError):
                    config.write_installation(
                        {
                            "edition": unsupported,
                            "ram_gb": 6,
                            "cores": 4,
                            "disk_gb": 64,
                            "username": "alice",
                            "language": "English",
                            "region": "en-US",
                            "keyboard": "en-US",
                            "shared_dir": str(Path(directory) / "Windows"),
                        },
                        "SecretPass12345678901234",
                        base=base,
                    )


class WindowsPreflightTests(unittest.TestCase):
    def test_refuses_missing_kvm_low_disk_and_missing_docker(self):
        with tempfile.TemporaryDirectory() as directory:
            meminfo = Path(directory) / "meminfo"
            meminfo.write_text("MemTotal:       33554432 kB\n")
            missing_kvm = Path(directory) / "no-kvm"

            def docker_inactive(args, **kwargs):
                if args[:2] == ["docker", "info"]:
                    return completed(1, stderr="Cannot connect to the Docker daemon at unix:///var/run/docker.sock")
                return completed(3)

            with patch.object(preflight, "free_disk_gb", return_value=40):
                report = preflight.run_preflight(
                    target=Path(directory),
                    kvm_device=missing_kvm,
                    meminfo=meminfo,
                    runner=docker_inactive,
                    which=lambda name: "/usr/bin/docker" if name == "docker" else None,
                )
            self.assertFalse(report.ok)
            joined = "\n".join(report.errors)
            self.assertIn("/dev/kvm", joined)
            self.assertIn("BIOS/UEFI", joined)
            self.assertIn("74 GB", joined)
            self.assertIn("docker.service", joined)
            self.assertEqual(report.docker.mode, "inactive")
            self.assertTrue(any("rootless" in line for line in report.docker.guidance))

    def test_docker_permission_denied_explains_root_equivalent_group(self):
        def denied(args, **kwargs):
            return completed(1, stderr="permission denied while trying to connect to the Docker daemon socket")

        with patch.object(preflight, "_user_in_group", return_value=False):
            status = preflight.check_docker(runner=denied, which=lambda name: "/usr/bin/docker")
        self.assertFalse(status.ok)
        self.assertEqual(status.mode, "no_permission")
        self.assertIn("root-equivalent", status.reason)

    def test_warns_below_16gb_ram_and_caps_at_half_host_resources(self):
        with tempfile.TemporaryDirectory() as directory:
            meminfo = Path(directory) / "meminfo"
            meminfo.write_text("MemTotal:       12582912 kB\n")
            fake_kvm = Path(directory) / "kvm"
            fake_kvm.write_text("")
            with patch.object(preflight, "free_disk_gb", return_value=120), \
                    patch.object(preflight, "host_cores", return_value=6), \
                    patch.object(preflight.os, "access", return_value=True):
                report = preflight.run_preflight(
                    target=Path(directory),
                    kvm_device=fake_kvm,
                    meminfo=meminfo,
                    runner=lambda args, **kwargs: completed(0),
                    which=lambda name: "/usr/bin/docker",
                )
            self.assertTrue(report.ok)
            self.assertEqual(report.host_ram_gb, 12)
            self.assertEqual(report.max_ram_gb, 6)
            self.assertEqual(report.default_ram_gb, 6)
            self.assertEqual(report.max_cores, 3)
            self.assertEqual(report.default_cores, 3)
            self.assertEqual(len(report.warnings), 1)
            self.assertIn("under 16 GB", report.warnings[0])


class WindowsStatusAndIdleTests(unittest.TestCase):
    def make_installed(self, root):
        base = root / "windows"
        config.write_installation(
            {
                "edition": "11",
                "ram_gb": 6,
                "cores": 4,
                "disk_gb": 64,
                "username": "alice",
                "language": "English",
                "region": "en-US",
                "keyboard": "en-US",
                "shared_dir": str(root / "Windows"),
            },
            "SecretPass99999999999999",
            base=base,
        )
        return base

    def test_parse_install_log_variants(self):
        downloading = runtime.parse_install_log("Requesting Windows 11...\nDownloading Windows 11... 47%\n")
        self.assertEqual(downloading["phase"], "installing")
        self.assertEqual(downloading["progress"], 47)

        booted = runtime.parse_install_log("Booting Windows...\nWindows started successfully, visit http://127.0.0.1:8006\n")
        self.assertEqual(booted["phase"], "booted")
        self.assertEqual(booted["progress"], 100)

        errored = runtime.parse_install_log("Starting...\nERROR: KVM acceleration not available\n")
        self.assertEqual(errored["phase"], "error")
        self.assertIn("KVM acceleration", errored["detail"])

    def test_status_states_and_no_password_in_json(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base = root / "windows"
            self.assertEqual(runtime.get_status(base)["state"], "not_installed")

            self.make_installed(root)
            config.write_private(config.installing_marker(base), "installing\n")

            def installing_runner(args, **kwargs):
                if args[:2] == ["docker", "inspect"]:
                    return completed(0, stdout="running|0|\n")
                return completed(0, stdout="Downloading Windows 11... 63%\n")

            info = runtime.get_status(base, runner=installing_runner, rdp_probe=lambda: False)
            self.assertEqual(info["state"], "installing")
            self.assertEqual(info["progress"], 63)
            self.assertNotIn("SecretPass", json.dumps(info))

            running = runtime.get_status(base, runner=installing_runner, rdp_probe=lambda: True)
            self.assertEqual(running["state"], "running")
            self.assertFalse(config.installing_marker(base).exists())

            def starting_runner(args, **kwargs):
                if args[:2] == ["docker", "inspect"]:
                    return completed(0, stdout="running|0|\n")
                return completed(0, stdout="Booting Windows...\n")

            starting = runtime.get_status(base, runner=starting_runner, rdp_probe=lambda: False)
            self.assertEqual(starting["state"], "starting")

            stopped = runtime.get_status(
                base,
                runner=lambda args, **kwargs: completed(0, stdout="exited|0|\n"),
                rdp_probe=lambda: False,
            )
            self.assertEqual(stopped["state"], "stopped")

            failed = runtime.get_status(
                base,
                runner=lambda args, **kwargs: completed(0, stdout="exited|1|boom\n") if args[:2] == ["docker", "inspect"] else completed(0),
                rdp_probe=lambda: False,
            )
            self.assertEqual(failed["state"], "error")

    def test_idle_stop_respects_installing_active_sessions_and_15_min_threshold(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base = self.make_installed(root)
            calls = []
            notices = []

            def runner(args, **kwargs):
                calls.append(args)
                if args[:2] == ["docker", "inspect"]:
                    return completed(0, stdout="running|0|\n")
                if args[:2] == ["docker", "logs"]:
                    return completed(0, stdout="Windows started successfully\n")
                return completed(0)

            # While installing, never stop even with no RDP session.
            config.write_private(config.installing_marker(base), "installing\n")
            self.assertEqual(
                runtime.idle_check(base, now=1000, runner=runner, rdp_probe=lambda: False, session_probe=lambda: False),
                "installing",
            )
            config.installing_marker(base).unlink()

            # Active RDP session resets idle tracking.
            self.assertEqual(
                runtime.idle_check(base, now=1000, runner=runner, rdp_probe=lambda: True, session_probe=lambda: True),
                "active",
            )
            # First check after disconnect records idle_since.
            self.assertEqual(
                runtime.idle_check(base, now=1100, runner=runner, rdp_probe=lambda: True, session_probe=lambda: False),
                "idle_waiting",
            )
            # 14 minutes later: still waiting.
            self.assertEqual(
                runtime.idle_check(base, now=1100 + 14 * 60, runner=runner, rdp_probe=lambda: True, session_probe=lambda: False),
                "idle_waiting",
            )
            self.assertFalse(any("stop" in call for call in calls))

            # 15 minutes later: stops container and notifies.
            outcome = runtime.idle_check(
                base,
                now=1100 + 15 * 60,
                runner=runner,
                rdp_probe=lambda: True,
                session_probe=lambda: False,
                notifier=lambda title, body: notices.append((title, body)),
            )
            self.assertEqual(outcome, "stopped_idle")
            self.assertTrue(any(call[:2] == ["docker", "compose"] and call[-1] == "stop" for call in calls))
            self.assertEqual(len(notices), 1)

    def test_proc_net_tcp_detects_established_loopback_rdp_session(self):
        with tempfile.TemporaryDirectory() as directory:
            tcp = Path(directory) / "tcp"
            tcp6 = Path(directory) / "tcp6"
            tcp.write_text(
                "  sl  local_address rem_address   st\n"
                "   0: 0100007F:0D3D 00000000:0000 0A\n"
            )
            self.assertFalse(rdp.has_active_rdp_session(proc_net_tcp=tcp, proc_net_tcp6=tcp6))
            tcp.write_text(
                "  sl  local_address rem_address   st\n"
                "   0: 0100007F:0D3D 0100007F:C123 01\n"
            )
            self.assertTrue(rdp.has_active_rdp_session(proc_net_tcp=tcp, proc_net_tcp6=tcp6))


class WindowsLauncherTests(unittest.TestCase):
    def test_launcher_shows_only_from_install_until_remove(self):
        with tempfile.TemporaryDirectory() as directory:
            system = Path(directory) / "system"
            (system / "applications").mkdir(parents=True)
            (system / "applications" / config.LAUNCHER_ID).write_text(
                "[Desktop Entry]\nName=Windows\nExec=eitr-windows desktop\nNoDisplay=true\n")
            with patch.dict(os.environ, {"XDG_DATA_DIRS": str(system), "XDG_DATA_HOME": str(Path(directory) / "home")}):
                config.show_launcher(True)
                text = config.launcher_path().read_text()
                self.assertIn("Exec=eitr-windows desktop", text)
                self.assertNotIn("NoDisplay", text)
                config.show_launcher(False)
                self.assertFalse(config.launcher_path().exists())


class WindowsRdpAndWizardTests(unittest.TestCase):
    def setUp(self):
        # Both the RDP log and the per-user launcher live outside the VM data folder.
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {"HOME": home}))

    def test_freerdp_passes_password_on_stdin_never_in_argv(self):
        settings = {"username": "alice", "shared_dir": "/home/alice/Windows"}
        secret = "NeverInArgv9876543210"
        captured = {}

        def fake_popen(argv, stdin=None, stdout=None, stderr=None, start_new_session=False):
            captured["argv"] = argv
            captured["log"] = os.readlink(f"/proc/self/fd/{stdout}") if stdout is not None else None
            captured["stdin"] = os.read(stdin, 4096).decode("utf-8")
            captured["session"] = start_new_session
            return Mock()

        rdp.launch_freerdp(
            settings,
            secret,
            popen=fake_popen,
            which=lambda name: "/usr/bin/sdl-freerdp3" if name == "sdl-freerdp3" else None,
        )
        self.assertEqual(captured["argv"][0], "sdl-freerdp3")
        self.assertIn("/v:127.0.0.1:3389", captured["argv"])
        self.assertIn("/u:alice", captured["argv"])
        self.assertIn("/from-stdin:force", captured["argv"])
        self.assertIn("/t:Windows", captured["argv"])
        self.assertIn("+dynamic-resolution", captured["argv"])
        self.assertIn("/clipboard", captured["argv"])
        self.assertIn("/sound:sys:pulse", captured["argv"])
        self.assertIn("/drive:Windows,/home/alice/Windows", captured["argv"])
        self.assertFalse(any(secret in arg for arg in captured["argv"]))
        self.assertEqual(captured["stdin"], secret + "\n")
        self.assertTrue(captured["session"])
        self.assertTrue(captured["log"].endswith("eitr/windows-rdp.log"))
        self.assertIn("/auth-pkg-list:!kerberos", captured["argv"])

    def test_desktop_starts_stopped_vm_notifies_and_launches_freerdp(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base = root / "windows"
            kvm = root / "kvm"
            kvm.write_text("")
            config.write_installation(
                {
                    "edition": "11",
                    "ram_gb": 6,
                    "cores": 4,
                    "disk_gb": 64,
                    "username": "alice",
                    "language": "English",
                    "region": "en-US",
                    "keyboard": "en-US",
                    "shared_dir": str(root / "Windows"),
                },
                "MySecretPassword12345678",
                base=base,
            )
            running = {"up": False}
            notices = []
            launched = []

            def runner(args, **kwargs):
                if args[:2] == ["docker", "compose"] and "up" in args:
                    running["up"] = True
                    return completed(0)
                if args[:2] == ["docker", "inspect"]:
                    return completed(0, stdout="running|0|\n" if running["up"] else "exited|0|\n")
                return completed(0)

            with patch.object(preflight.os, "access", return_value=True):
                outcome = rdp.open_desktop(
                    base=base,
                    runner=runner,
                    popen=lambda argv, **kwargs: launched.append(argv) or Mock(),
                    rdp_probe=lambda: running["up"],
                    which=lambda name: f"/usr/bin/{name}",
                    notifier=lambda title, body: notices.append((title, body)),
                    kvm_device=kvm,
                    sleeper=lambda seconds: None,
                )
            self.assertEqual(outcome, "launched")
            self.assertEqual(notices[0][0], "Starting Windows...")
            self.assertEqual(notices[1:], [
                ("Windows · Hold Ctrl+Shift", "G Windows keys on/off · Enter fullscreen · D disconnect"),
            ])
            self.assertEqual(len(launched), 1)
            self.assertEqual(launched[0][0], "sdl-freerdp3")

    def test_running_desktop_shows_only_the_selected_clients_shortcuts(self):
        base = Path.home() / "windows"
        config.write_private(config.config_path(base), json.dumps({
            "version": 1, "username": "alice", "shared_dir": str(Path.home() / "Windows"),
        }))
        config.write_private(config.password_path(base), "secret\n")
        config.write_private(config.compose_path(base), "existing compose file\n")
        for client, title, body in (
            ("xfreerdp3", "Windows · Close window to disconnect", "Right Ctrl release · Ctrl+Alt+Enter fullscreen"),
            ("wlfreerdp3", "Windows desktop", "Close the window to disconnect."),
        ):
            with self.subTest(client=client), patch.object(rdp, "get_status", return_value={"state": "running"}):
                popen = Mock()
                notifier = Mock()
                rdp.open_desktop(base, popen=popen, which=lambda name: name == client, notifier=notifier)
                self.assertEqual(popen.call_args.args[0][0], client)
                notifier.assert_called_once_with(title, body)
        self.assertFalse((base / "oem").exists())
        self.assertEqual(config.compose_path(base).read_text(), "existing compose file\n")

    def test_failed_launch_does_not_announce_shortcuts(self):
        notifier = Mock()
        with self.assertRaises(OSError):
            rdp.launch_freerdp({"username": "alice", "shared_dir": str(Path.home() / "Windows")},
                               "secret", client="sdl-freerdp3", popen=Mock(side_effect=OSError), notifier=notifier)
        notifier.assert_not_called()

    def test_wizard_renders_all_steps_and_review_without_side_effects_on_cancel(self):
        report = preflight.PreflightReport(
            ok=True,
            errors=[],
            warnings=[],
            host_ram_gb=32,
            host_cores=16,
            free_disk_gb=200,
            max_ram_gb=16,
            max_cores=8,
            default_ram_gb=6,
            default_cores=4,
            docker=preflight.DockerStatus(ok=True, mode="system"),
        )
        steps = wizard.build_steps(report, environment={"LANG": "en_US.UTF-8"}, hypr_state=Path("/nonexistent"), vconsole=Path("/nonexistent"))

        def drive(keys):
            ui = object.__new__(SetupWizard)
            ui.fields = steps
            ui.steps = tuple(step.label for step in steps) + ("Review",)
            ui.values = {}
            ui.title = "Windows Setup"
            ui.step = 0
            ui.allow_back = True
            ui.cancel_keys = ("\x1b", "\x03")
            ui.screen = Mock()
            ui.screen.getmaxyx.return_value = (40, 100)
            ui.screen.get_wch.side_effect = keys
            ui.frame = Mock(return_value=(14, 26))
            ui.text = Mock()
            ui.body_width = 70
            ui.panel_bottom = 33
            return ui

        # Accept defaults on all 7 steps (2 Enters per step), then confirm at Review.
        confirm_ui = drive(["\n", "\n"] * 7 + ["\n"])
        answers = confirm_ui.run()
        self.assertEqual(answers["edition"], "11")
        self.assertEqual(answers["ram_gb"], 6)
        self.assertEqual(answers["cores"], 4)
        self.assertEqual(answers["language"], "English")
        self.assertEqual(answers["keyboard"], "en-US")
        rendered = [str(call.args[2]) for call in confirm_ui.text.call_args_list]
        joined_rendered = " ".join(rendered)
        self.assertTrue(any("Edition: Windows 11 Pro, not activated (default)" in line for line in rendered))
        self.assertTrue(any("Windows 10 Pro (out of support since October 2025)" in line for line in rendered))
        self.assertIn("without a time limit", joined_rendered)
        self.assertIn("watermark and locked personalization", joined_rendered)
        self.assertIn("Using Windows requires a valid licence under Microsoft's terms; Eitr does not supply or bypass one.", joined_rendered)
        self.assertTrue(any("Memory (RAM): 6 GB" in line for line in rendered))
        self.assertTrue(any("CPU cores: 4 cores" in line for line in rendered))
        self.assertEqual(answers["shared_dir"], str(Path.home() / "Windows"))
        self.assertTrue(any(f"Shared folder: {Path.home() / 'Windows'}" in line for line in rendered))

        # Edition overview places the selected value below wrapped multiline description even at 80 cols.
        narrow_ui = drive(["\x1b"])
        narrow_ui.body_width = 52
        with self.assertRaises(Cancelled):
            narrow_ui.run()
        value_rows = [call.args[0] for call in narrow_ui.text.call_args_list if "Windows 11 Pro, not activated (default)" in str(call.args[2])]
        desc_rows = [call.args[0] for call in narrow_ui.text.call_args_list if "Microsoft's terms" in str(call.args[2]) or "bypass one" in str(call.args[2])]
        self.assertTrue(value_rows and desc_rows)
        self.assertGreater(min(value_rows), max(desc_rows))

        # Cancel on Review screen: raises Cancelled, nothing applied.
        cancel_ui = drive(["\n", "\n"] * 6 + ["\x1b"])
        with self.assertRaises(Cancelled):
            cancel_ui.run()

        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "windows"
            calls = []
            with contextlib.redirect_stdout(io.StringIO()):
                code = wizard.run_install_wizard(
                    base=base,
                    collector=lambda title, collected_steps: (_ for _ in ()).throw(KeyboardInterrupt()),
                    preflight_fn=lambda target: report,
                    runner=lambda args, **kwargs: calls.append(args) or completed(0),
                )
            self.assertEqual(code, 130)
            self.assertFalse(base.exists())
            self.assertEqual(calls, [])

    def test_remove_requires_two_warnings_and_typed_confirmation_and_keeps_shared_folder(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base = root / "windows"
            shared = root / "Windows"
            config.write_installation(
                {
                    "edition": "11",
                    "ram_gb": 6,
                    "cores": 4,
                    "disk_gb": 64,
                    "username": "alice",
                    "language": "English",
                    "region": "en-US",
                    "keyboard": "en-US",
                    "shared_dir": str(shared),
                },
                "SecretPassword1234567890",
                base=base,
            )
            document = shared / "keep-me.txt"
            document.write_text("important\n")
            calls = []

            # Reject at first warning.
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    wizard.run_remove(base=base, runner=lambda args, **kwargs: calls.append(args) or completed(0), confirm_fn=lambda question: False),
                    130,
                )
            self.assertTrue(base.exists())
            self.assertEqual(calls, [])

            # Reject at typed confirmation.
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    wizard.run_remove(
                        base=base,
                        runner=lambda args, **kwargs: calls.append(args) or completed(0),
                        confirm_fn=lambda question: True,
                        prompt_fn=lambda prompt: "wrong",
                    ),
                    130,
                )
            self.assertTrue(base.exists())
            self.assertEqual(calls, [])

            # Exact confirmation removes container + data and keeps ~/Windows.
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    wizard.run_remove(
                        base=base,
                        runner=lambda args, **kwargs: calls.append(args) or completed(0),
                        confirm_fn=lambda question: True,
                        prompt_fn=lambda prompt: wizard.REMOVE_CONFIRMATION,
                    ),
                    0,
                )
            self.assertFalse(base.exists())
            self.assertTrue(document.is_file())
            self.assertEqual(document.read_text(), "important\n")
            self.assertTrue(any(call[:2] == ["docker", "compose"] and "down" in call for call in calls))
            self.assertTrue(any(call[:3] == ["systemctl", "--user", "disable"] and runtime.IDLE_TIMER in call for call in calls))


class FreeRdpShortcutTests(unittest.TestCase):
    TEMPLATE = ROOT / "distro/system/freerdp-sdl.json"

    def test_template_uses_sdl3_modifier_names(self):
        # sdl-freerdp3 rejects SDL2 names such as KMOD_LCTRL and then disables every hotkey.
        template = json.loads(self.TEMPLATE.read_text())
        self.assertEqual(template["SDL_KeyModMask"], ["SDL_KMOD_LCTRL", "SDL_KMOD_LSHIFT"])
        # FreeRDP requires every listed modifier, so SDL_KMOD_ALT would need both Alt keys.
        for name in template["SDL_KeyModMask"]:
            self.assertRegex(name, r"^SDL_KMOD_L")
        # Ctrl+Shift+R, M and I stay with Windows apps; their FreeRDP actions move to F13-F15.
        self.assertEqual({template[key] for key in ("SDL_Resizeable", "SDL_Minimize", "SDL_Info")},
                         {"SDL_SCANCODE_F13", "SDL_SCANCODE_F14", "SDL_SCANCODE_F15"})

    def test_file_written_by_an_earlier_eitr_is_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sdl-freerdp.json"
            target.write_text('{\n  "SDL_KeyModMask": [\n    "SDL_KMOD_LCTRL",\n    "SDL_KMOD_LALT"\n  ]\n}\n')
            self.assertTrue(rdp.ensure_sdl_shortcuts(target, self.TEMPLATE))
            self.assertEqual(json.loads(target.read_text()), json.loads(self.TEMPLATE.read_text()))

    def test_missing_user_file_gets_eitr_shortcuts(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "freerdp/sdl-freerdp.json"
            self.assertTrue(rdp.ensure_sdl_shortcuts(target, self.TEMPLATE))
            self.assertEqual(json.loads(target.read_text()), json.loads(self.TEMPLATE.read_text()))

    def test_own_user_file_is_kept_and_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sdl-freerdp.json"
            own = '{"SDL_KeyModMask": ["SDL_KMOD_RGUI"]}\n'
            target.write_text(own)
            self.assertFalse(rdp.ensure_sdl_shortcuts(target, self.TEMPLATE))
            self.assertEqual(target.read_text(), own)
            self.assertEqual(rdp.desktop_shortcuts("sdl-freerdp3", eitr_shortcuts=False),
                             ("Windows desktop", "Shortcuts follow ~/.config/freerdp/sdl-freerdp.json."))

    def test_launch_writes_the_per_user_file_freerdp_reads(self):
        rdp.launch_freerdp({"username": "alice", "shared_dir": "/tmp/Windows"}, "secret", client="sdl-freerdp3",
                           popen=Mock(), notifier=Mock())
        self.assertTrue((Path(os.environ["HOME"]) / ".config/freerdp/sdl-freerdp.json").is_file())


class WindowsIntegrationInvariantTests(unittest.TestCase):
    def test_packaging_hyprland_launcher_and_systemd_wiring(self):
        packages = (ROOT / "distro/packages.txt").read_text().splitlines()
        self.assertIn("freerdp", packages)
        self.assertIn("docker", packages)
        self.assertIn("docker-compose", packages)

        desktop = (ROOT / "distro/applications/eitr-windows.desktop").read_text()
        self.assertIn("Name=Windows", desktop)
        self.assertIn("Exec=/usr/share/eitr/walker/bin/app-launch eitr-shell windows-vm --daemonize", desktop)

        hypr = (ROOT / "hypr/hyprland.lua").read_text()
        self.assertIn('name = "eitr-windows-desktop"', hypr)
        self.assertIn('title = "^(Windows)$"', hypr)

        launcher = (ROOT / "distro/bin/eitr-windows").read_text()
        self.assertIn('Path("/usr/share/eitr/lib")', launcher)

        service = (ROOT / "systemd/user/eitr-windows-idle.service").read_text()
        timer = (ROOT / "systemd/user/eitr-windows-idle.timer").read_text()
        self.assertIn("ExecStart=/usr/bin/eitr-windows idle-check", service)
        self.assertIn("OnUnitActiveSec=2min", timer)

        # CLI parser accepts all required subcommands.
        for argv in (["install"], ["start"], ["stop"], ["status", "--json"], ["desktop"], ["remove"], ["idle-check"]):
            self.assertEqual(cli.build_parser().parse_args(argv).command, argv[0])

        handbook = (ROOT / "quickshell/desktop-bar/handbook/content/apps.md").read_text()
        self.assertIn("Windows 11 Pro, not activated", handbook)
        self.assertIn("out of support since October 2025", handbook)
        self.assertIn("Using Windows requires a valid licence under Microsoft's terms; Eitr does not supply or bypass one.", handbook)


if __name__ == "__main__":
    unittest.main()
