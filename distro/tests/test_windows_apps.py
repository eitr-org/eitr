"""Mocked unit tests for Windows RemoteApp setup, app discovery, path mapping and launch."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "walker/tests"))
from home_isolation import setUpModule, tearDownModule  # noqa: F401, E402

from eitr_windows import apps, cli, config, launchers, rdp, remoteapp, runtime, wizard  # noqa: F402

VALID_PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def completed(returncode=0, stdout="", stderr=""):
    return subprocess.CompletedProcess([], returncode, stdout=stdout, stderr=stderr)


def install_vm(root, remoteapp_enabled=True):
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
            "remoteapp_enabled": remoteapp_enabled,
        },
        "SuperSecretPass123456789",
        base=base,
    )
    return base, shared


class RemoteAppEnableTests(unittest.TestCase):
    def test_existing_install_enable_script_and_marker_promotion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base, shared = install_vm(root, remoteapp_enabled=False)
            opened = []
            result = apps.enable_remoteapp(base, open_desktop_fn=lambda target: opened.append(target))
            self.assertEqual(result["status"], "script_ready")
            self.assertEqual(opened, [base])
            script = shared / apps.ENABLE_SCRIPT_NAME
            self.assertTrue(script.is_file())
            content = script.read_text(encoding="utf-8")
            self.assertIn("fDisabledAllowList", content)
            self.assertIn("fAllowUnlistedRemotePrograms", content)
            self.assertIn("remoteapp-enabled.json", content)
            self.assertIn("-Verb RunAs", content)
            self.assertFalse(config.load_config(base)["remoteapp_enabled"])

            summary = launchers.apps_summary(base, status_fn=lambda target: {"state": "running", "installed": True})
            self.assertFalse(summary["remoteapp_enabled"])
            self.assertTrue(summary["remoteapp_pending"])

            marker = apps.enable_marker_path(shared)
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text('{"enabled": true}\n', encoding="utf-8")
            self.assertTrue(apps.sync_remoteapp_enabled(base))
            self.assertTrue(config.load_config(base)["remoteapp_enabled"])
            self.assertFalse(script.exists())

            again = apps.enable_remoteapp(base)
            self.assertEqual(again["status"], "already_enabled")

    def test_mark_enabled_records_config_without_marker(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base, shared = install_vm(root, remoteapp_enabled=False)
            apps.enable_remoteapp(base)
            self.assertTrue((shared / apps.ENABLE_SCRIPT_NAME).is_file())
            result = apps.enable_remoteapp(base, mark_enabled=True)
            self.assertEqual(result["status"], "enabled")
            self.assertTrue(config.load_config(base)["remoteapp_enabled"])
            self.assertFalse((shared / apps.ENABLE_SCRIPT_NAME).exists())


class DiscoveryParsingTests(unittest.TestCase):
    def test_good_discovery_json_deduplicates_sorts_and_slugifies(self):
        payload = {
            "version": 1,
            "token": "abc123",
            "apps": [
                {
                    "name": "Notepad",
                    "exe": r"C:\Windows\System32\notepad.exe",
                    "args": "",
                    "icon": "notepad.png",
                    "description": "Text editor",
                },
                {
                    "name": "Microsoft Excel",
                    "exe": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
                    "args": "/x",
                    "icon": "excel.png",
                    "description": "Spreadsheet",
                },
                {
                    "name": "Microsoft Excel",
                    "exe": r"C:\Program Files\Microsoft Office\root\Office16\excel.exe",
                    "icon": "excel-dup.png",
                },
                {
                    "name": "Microsoft Excel",
                    "exe": r"C:\Program Files (x86)\Office\EXCEL.EXE",
                    "icon": "excel-2.png",
                },
            ],
        }
        parsed = apps.parse_discovery_json(json.dumps(payload), expected_token="abc123")
        self.assertEqual([entry["id"] for entry in parsed], ["microsoft-excel", "microsoft-excel-2", "notepad"])
        self.assertEqual(parsed[0]["args"], "/x")
        self.assertEqual(parsed[2]["description"], "Text editor")

    def test_malformed_discovery_json_is_refused(self):
        bad_payloads = [
            "not json",
            "[]",
            json.dumps({"version": 2, "token": "t", "apps": []}),
            json.dumps({"version": 1, "token": "wrong", "apps": []}),
            json.dumps({"version": 1, "token": "t", "apps": "none"}),
            json.dumps({"version": 1, "token": "t", "apps": ["not-an-object"]}),
            json.dumps({"version": 1, "token": "t", "apps": [{"name": "", "exe": r"C:\a.exe"}]}),
            json.dumps({"version": 1, "token": "t", "apps": [{"name": "App", "exe": r"C:\a.exe"}] * 501}),
        ]
        for raw in bad_payloads:
            with self.subTest(raw=raw[:60]):
                with self.assertRaises(ValueError):
                    apps.parse_discovery_json(raw, expected_token="t")

    def test_hostile_exe_icon_and_control_characters_are_refused(self):
        hostile_entries = [
            {"name": "Shell", "exe": "/bin/sh"},
            {"name": "Batch", "exe": r"C:\Windows\System32\cmd.bat"},
            {"name": "Inject", "exe": r"C:\Windows\System32\notepad.exe; rm -rf /"},
            {"name": "Backtick", "exe": r"C:\Windows\`id`.exe"},
            {"name": "Dollar", "exe": r"C:\Windows\$(whoami).exe"},
            {"name": "Traversal", "exe": r"C:\Windows\..\System32\notepad.exe"},
            {"name": "BadIconPath", "exe": r"C:\Windows\System32\notepad.exe", "icon": "../secret.png"},
            {"name": "BadIconExt", "exe": r"C:\Windows\System32\notepad.exe", "icon": "evil.svg"},
            {"name": "NewlineName", "exe": r"C:\Windows\System32\notepad.exe", "name": "Note\nExec=sh"},
            {"name": "NewlineArgs", "exe": r"C:\Windows\System32\notepad.exe", "args": "ok\nrm -rf /"},
        ]
        for entry in hostile_entries:
            with self.subTest(entry=entry):
                raw = json.dumps({"version": 1, "token": "ok", "apps": [entry]})
                with self.assertRaises(ValueError):
                    apps.parse_discovery_json(raw, expected_token="ok")

    def test_hostile_display_name_is_neutralized_to_safe_slug_and_never_in_exec(self):
        raw = json.dumps({
            "version": 1,
            "token": "ok",
            "apps": [{
                "name": 'Excel; $(touch /tmp/pwn) "bad"',
                "exe": r"C:\Program Files\Office\EXCEL.EXE",
                "icon": "",
                "description": "Spreadsheet",
            }],
        })
        parsed = apps.parse_discovery_json(raw, expected_token="ok")
        self.assertEqual(parsed[0]["id"], "excel-touch-tmp-pwn-bad")
        desktop = launchers.render_app_desktop_entry(parsed[0])
        self.assertIn("Exec=/usr/share/eitr/walker/bin/app-launch eitr-windows app excel-touch-tmp-pwn-bad %F", desktop)
        self.assertNotIn("$(touch", [line for line in desktop.splitlines() if line.startswith("Exec=")][0])


class PathTranslationTests(unittest.TestCase):
    def test_translates_inside_shared_folder_with_spaces_and_unicode(self):
        with tempfile.TemporaryDirectory() as directory:
            shared = Path(directory) / "Windows"
            nested = shared / "Projetos 2026" / "Relatório — 日本語 (v1).xlsx"
            nested.parent.mkdir(parents=True)
            nested.write_text("data", encoding="utf-8")

            self.assertEqual(
                apps.translate_linux_path(nested, shared),
                r"\\tsclient\Windows\Projetos 2026\Relatório — 日本語 (v1).xlsx",
            )
            self.assertEqual(apps.translate_linux_path(shared, shared), r"\\tsclient\Windows")

    def test_refuses_files_and_symlinks_outside_shared_folder_without_copying(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shared = root / "Windows"
            shared.mkdir()
            outside = root / "secret.txt"
            outside.write_text("private", encoding="utf-8")
            escape_link = shared / "link.txt"
            escape_link.symlink_to(outside)

            with self.assertRaises(ValueError) as outside_ctx:
                apps.translate_linux_path(outside, shared)
            self.assertIn("outside the Windows shared folder", str(outside_ctx.exception))
            self.assertEqual(list(shared.iterdir()), [escape_link])

            with self.assertRaises(ValueError):
                apps.translate_linux_path(escape_link, shared)


class RemoteAppArgvAndLaunchTests(unittest.TestCase):
    def setUp(self):
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {"HOME": home, "XDG_DATA_HOME": str(Path(home) / ".local/share")}))

    def test_argv_quotes_spaces_commas_and_file_paths_and_hides_password(self):
        settings = {"username": "alice", "shared_dir": "/home/alice/Windows"}
        cmd = remoteapp.format_windows_cmd("", [r"\\tsclient\Windows\my doc, 2026.txt", r"\\tsclient\Windows\plain.txt"])
        argv = remoteapp.freerdp_remoteapp_command(
            settings,
            r"C:\Program Files\App Inc\app.exe",
            "App, Inc.",
            cmd=cmd,
            app_id="app-inc",
            client="xfreerdp3",
        )
        self.assertEqual(argv[0], "xfreerdp3")
        self.assertIn("/from-stdin:force", argv)
        self.assertIn("/wm-class:eitr-windows-app-app-inc", argv)
        self.assertIn("-decorations", argv)
        self.assertIn("+dynamic-resolution", argv)
        self.assertIn("/clipboard", argv)
        self.assertIn("/sound:sys:pulse", argv)
        self.assertIn("/drive:Windows,/home/alice/Windows", argv)
        self.assertFalse(any(arg.startswith("/t:") for arg in argv))
        app_arg = next(arg for arg in argv if arg.startswith("/app:"))
        # The form verified on Windows 11: bare program path, cmd: with Windows quoting and
        # a leading space before a quoted first argument.
        self.assertEqual(
            app_arg,
            r'/app:program:C:\Program Files\App Inc\app.exe,name:App Inc.,'
            r'cmd: "\\tsclient\Windows\my doc, 2026.txt" \\tsclient\Windows\plain.txt',
        )
        with self.assertRaises(ValueError):
            remoteapp.format_remoteapp_arg(r"C:\Program Files\App, Inc\app.exe", "App")
        with self.assertRaises(ValueError):
            remoteapp.format_remoteapp_arg(r"C:\app.exe", "App", cmd="a\nb")

        if shutil.which("xfreerdp3"):
            # Reaching the connection attempt means WinPR accepted the command line,
            # so a client still trying to connect when the time runs out also passes.
            probe = subprocess.Popen(
                ["xfreerdp3", "/v:127.0.0.1:1", "/u:alice", "/d:", "/from-stdin:force", app_arg],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            try:
                combined, _ = probe.communicate("dummy\n", timeout=5)
            except subprocess.TimeoutExpired:
                probe.kill()
                combined, _ = probe.communicate()
            # WinPR may log "Invalid quoted argument" while scanning cmd: and still
            # pass it on intact (verified on Windows 11), so only a parse failure counts.
            self.assertNotIn("Command line parsing failed", combined)
            self.assertIn("127.0.0.1:1", combined)

    def test_open_remoteapp_starts_vm_translates_file_and_keeps_password_out_of_argv(self):
        root = Path(os.environ["HOME"])
        base, shared = install_vm(root, remoteapp_enabled=True)
        doc = shared / "notes 1.txt"
        doc.write_text("hello", encoding="utf-8")
        launchers.save_apps([{
            "id": "notepad",
            "name": "Notepad",
            "exe": r"C:\Windows\System32\notepad.exe",
            "args": "",
            "description": "Text editor",
            "icon": "",
            "enabled": True,
        }], base)
        kvm = root / "kvm"
        kvm.write_text("")
        running = {"up": False}
        captured = {}
        notices = []

        def fake_runner(args, **kwargs):
            if args[:2] == ["docker", "compose"] and "up" in args:
                running["up"] = True
            if args[:2] == ["docker", "inspect"]:
                return completed(0, stdout="running|0|\n" if running["up"] else "exited|0|\n")
            return completed(0)

        def fake_popen(argv, stdin=None, stdout=None, stderr=None, start_new_session=False):
            captured["argv"] = argv
            captured["stdin"] = os.read(stdin, 4096).decode("utf-8")
            proc = Mock()
            proc.pid = 424242
            return proc

        with patch.object(runtime.check_kvm.__globals__["os"], "access", return_value=True):
            remoteapp.open_remoteapp(
                "notepad",
                files=[str(doc)],
                base=base,
                runner=fake_runner,
                popen=fake_popen,
                rdp_probe=lambda: running["up"],
                which=lambda name: f"/usr/bin/{name}",
                notifier=lambda title, body: notices.append((title, body)),
                kvm_device=kvm,
                sleeper=lambda seconds: None,
                pid_probe=lambda pid: pid == 424242,
            )

        self.assertEqual(notices[0][0], "Starting Windows...")
        self.assertFalse(any("SuperSecretPass" in item for item in captured["argv"]))
        self.assertEqual(captured["stdin"], "SuperSecretPass123456789\n")
        app_arg = next(item for item in captured["argv"] if item.startswith("/app:"))
        self.assertIn(r"\\tsclient\Windows\notes 1.txt", app_arg)
        sessions = remoteapp.load_sessions(base, pid_probe=lambda pid: pid == 424242)
        self.assertEqual([entry["id"] for entry in sessions["apps"]], ["notepad"])

    def test_session_conflict_between_desktop_and_remoteapp_and_override(self):
        root = Path(os.environ["HOME"])
        base, _ = install_vm(root, remoteapp_enabled=True)
        launchers.save_apps([{
            "id": "notepad",
            "name": "Notepad",
            "exe": r"C:\Windows\System32\notepad.exe",
            "args": "",
            "description": "",
            "icon": "",
            "enabled": True,
        }], base)

        alive = {1001}
        remoteapp.record_session("desktop", 1001, base=base, pid_probe=lambda pid: pid in alive)
        with patch.object(remoteapp, "get_status", return_value={"state": "running"}):
            with self.assertRaises(RuntimeError) as conflict:
                remoteapp.open_remoteapp(
                    "notepad",
                    base=base,
                    which=lambda name: "/usr/bin/sdl-freerdp3",
                    notifier=Mock(),
                    pid_probe=lambda pid: pid in alive,
                )
            self.assertIn("desktop session is already open", str(conflict.exception))

            killed = []
            def fake_kill(pid, sig):
                killed.append(pid)
                alive.discard(pid)

            proc = Mock(pid=2002)
            remoteapp.open_remoteapp(
                "notepad",
                base=base,
                close_desktop=True,
                popen=lambda argv, **kwargs: alive.add(2002) or proc,
                which=lambda name: "/usr/bin/sdl-freerdp3",
                notifier=Mock(),
                pid_probe=lambda pid: pid in alive,
                killer=fake_kill,
                sleeper=lambda seconds: None,
            )
            self.assertEqual(killed, [1001])

        # Opening a second RemoteApp while Notepad is open succeeds without conflict.
        proc2 = Mock(pid=2003)
        with patch.object(remoteapp, "get_status", return_value={"state": "running"}):
            remoteapp.open_remoteapp(
                "notepad",
                base=base,
                popen=lambda argv, **kwargs: alive.add(2003) or proc2,
                which=lambda name: "/usr/bin/sdl-freerdp3",
                notifier=Mock(),
                pid_probe=lambda pid: pid in alive,
            )
        sessions = remoteapp.load_sessions(base, pid_probe=lambda pid: pid in alive)
        self.assertEqual({entry["pid"] for entry in sessions["apps"]}, {2002, 2003})

        # Opening desktop while RemoteApps are open conflicts unless --close-apps is passed.
        with patch.object(rdp, "get_status", return_value={"state": "running"}):
            with self.assertRaises(RuntimeError) as desktop_conflict:
                rdp.open_desktop(
                    base=base,
                    which=lambda name: "/usr/bin/sdl-freerdp3",
                    notifier=Mock(),
                    pid_probe=lambda pid: pid in alive,
                )
            self.assertIn("Windows apps are currently open", str(desktop_conflict.exception))

            killed_apps = []
            def kill_apps(pid, sig):
                killed_apps.append(pid)
                alive.discard(pid)

            rdp.open_desktop(
                base=base,
                close_apps=True,
                popen=lambda argv, **kwargs: Mock(pid=3003),
                which=lambda name: "/usr/bin/sdl-freerdp3",
                notifier=Mock(),
                pid_probe=lambda pid: pid in alive,
                killer=kill_apps,
                sleeper=lambda seconds: None,
            )
            self.assertEqual(set(killed_apps), {2002, 2003})

    def test_idle_check_counts_remoteapp_sessions_as_active(self):
        root = Path(os.environ["HOME"])
        base, _ = install_vm(root, remoteapp_enabled=True)
        remoteapp.record_session("app", 5555, base=base, app_id="notepad", name="Notepad", pid_probe=lambda pid: pid == 5555)

        def running_runner(args, **kwargs):
            if args[:2] == ["docker", "inspect"]:
                return completed(0, stdout="running|0|\n")
            return completed(0, stdout="Windows started successfully\n")

        with patch.object(rdp, "has_active_rdp_session", return_value=False), \
                patch.object(remoteapp, "_pid_is_freerdp", side_effect=lambda pid: pid == 5555):
            self.assertEqual(
                runtime.idle_check(base, now=5000, runner=running_runner, rdp_probe=lambda: True),
                "active",
            )


class LauncherAndRefreshTests(unittest.TestCase):
    def setUp(self):
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {"HOME": home, "XDG_DATA_HOME": str(Path(home) / ".local/share")}))

    def test_desktop_entry_generation_toggle_refresh_and_remove_cleanup(self):
        root = Path(os.environ["HOME"])
        base, shared = install_vm(root, remoteapp_enabled=True)
        source_icons = root / "src-icons"
        source_icons.mkdir()
        (source_icons / "notepad.png").write_bytes(VALID_PNG)
        (source_icons / "bad.png").write_bytes(b"not a png")

        discovered = [
            {"id": "notepad", "name": "Notepad", "exe": r"C:\Windows\System32\notepad.exe", "args": "", "description": "Text editor", "icon": "notepad.png"},
            {"id": "word", "name": "Word", "exe": r"C:\Program Files\Office\WINWORD.EXE", "args": "", "description": "", "icon": "bad.png"},
        ]
        stored = launchers.store_discovered_apps(discovered, source_icons_dir=source_icons, base=base)
        self.assertEqual([item["enabled"] for item in stored], [False, False])
        self.assertTrue(Path(stored[0]["icon"]).is_file())
        self.assertEqual(stored[1]["icon"], "")
        self.assertFalse(launchers.app_desktop_path("notepad").exists())

        launchers.set_app_enabled("notepad", True, base=base)
        desktop = launchers.app_desktop_path("notepad")
        self.assertTrue(desktop.is_file())
        text = desktop.read_text(encoding="utf-8")
        self.assertIn("Name=Windows · Notepad", text)
        self.assertIn(f"Icon={stored[0]['icon']}", text)
        self.assertIn("Exec=/usr/share/eitr/walker/bin/app-launch eitr-windows app notepad %F", text)
        self.assertIn("X-Eitr-Windows-App=notepad", text)

        # Refresh preserves enabled state for kept apps and drops entries for removed apps.
        launchers.set_app_enabled("word", True, base=base)
        self.assertTrue(launchers.app_desktop_path("word").is_file())
        refreshed = launchers.store_discovered_apps([discovered[0]], source_icons_dir=source_icons, base=base)
        self.assertTrue(refreshed[0]["enabled"])
        self.assertTrue(launchers.app_desktop_path("notepad").is_file())
        self.assertFalse(launchers.app_desktop_path("word").exists())

        # Hiding deletes the entry; re-showing then removing Windows deletes it too.
        launchers.set_app_enabled("notepad", False, base=base)
        self.assertFalse(launchers.app_desktop_path("notepad").exists())
        launchers.set_app_enabled("notepad", True, base=base)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(
                wizard.run_remove(
                    base=base,
                    runner=lambda args, **kwargs: completed(0),
                    confirm_fn=lambda question: True,
                    prompt_fn=lambda prompt: wizard.REMOVE_CONFIRMATION,
                ),
                0,
            )
        self.assertFalse(launchers.app_desktop_path("notepad").exists())

    def test_refresh_apps_runs_powershell_and_handles_all_vm_states(self):
        root = Path(os.environ["HOME"])
        missing = root / "missing-vm"
        with self.assertRaises(RuntimeError):
            remoteapp.refresh_apps(base=missing)

        base, shared = install_vm(root, remoteapp_enabled=False)
        with self.assertRaises(RuntimeError) as disabled_err:
            remoteapp.refresh_apps(base=base)
        self.assertIn("not enabled", str(disabled_err.exception))

        apps.enable_remoteapp(base, mark_enabled=True)
        for state, expected in (
            ("stopped", "stopped"),
            ("starting", "not ready"),
            ("installing", "still installing"),
            ("error", "Docker is down"),
        ):
            with self.subTest(state=state), patch.object(
                remoteapp, "get_status", return_value={"state": state, "detail": "Docker is down" if state == "error" else ""}
            ):
                with self.assertRaises(RuntimeError) as state_err:
                    remoteapp.refresh_apps(base=base)
                self.assertIn(expected, str(state_err.exception))

        # Running state succeeds when guest writes discovery JSON + icon + done marker.
        def fake_popen(argv, **kwargs):
            discovery = shared / apps.DISCOVERY_DIR_REL
            (discovery / "icons").mkdir(parents=True, exist_ok=True)
            (discovery / "icons/notepad.png").write_bytes(VALID_PNG)
            (discovery / "apps.json").write_text(json.dumps({
                "version": 1,
                "token": "fixedtoken",
                "apps": [{
                    "name": "Notepad",
                    "exe": r"C:\Windows\System32\notepad.exe",
                    "args": "",
                    "icon": "notepad.png",
                    "description": "Text editor",
                }],
            }), encoding="utf-8")
            (discovery / "done.fixedtoken").write_text("ok\n", encoding="utf-8")
            proc = Mock()
            proc.poll.return_value = 0
            return proc

        with patch.object(remoteapp, "get_status", return_value={"state": "running"}):
            found = remoteapp.refresh_apps(
                base=base,
                popen=fake_popen,
                which=lambda name: "/usr/bin/sdl-freerdp3",
                token_factory=lambda: "fixedtoken",
                sleeper=lambda seconds: None,
            )
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["id"], "notepad")
        self.assertFalse((shared / apps.DISCOVERY_DIR_REL).exists())
        self.assertFalse((shared / apps.DISCOVERY_SCRIPT_REL).exists())

        summary = launchers.apps_summary(base, status_fn=lambda target: {"state": "running", "installed": True})
        self.assertTrue(summary["remoteapp_enabled"])
        self.assertEqual(len(summary["apps"]), 1)
        self.assertEqual(summary["apps"][0]["id"], "notepad")
        self.assertNotIn("SuperSecretPass", json.dumps(summary))

    def test_cli_subcommands_and_hyprland_remoteapp_rules(self):
        parser = cli.build_parser()
        self.assertEqual(parser.parse_args(["app", "notepad", "a.txt"]).app_id, "notepad")
        self.assertEqual(parser.parse_args(["apps", "enable", "--open"]).apps_command, "enable")
        self.assertEqual(parser.parse_args(["apps", "refresh", "--json"]).apps_command, "refresh")
        self.assertEqual(parser.parse_args(["apps", "list", "--json"]).apps_command, "list")
        self.assertEqual(parser.parse_args(["apps", "show", "notepad"]).apps_command, "show")
        self.assertEqual(parser.parse_args(["apps", "hide", "notepad"]).apps_command, "hide")
        self.assertEqual(parser.parse_args(["apps", "summary", "--json"]).apps_command, "summary")

        hypr = (ROOT / "hypr/hyprland.lua").read_text(encoding="utf-8")
        self.assertIn('name = "eitr-windows-remoteapp"', hypr)
        self.assertIn('name = "eitr-windows-remoteapp-dialogs"', hypr)
        self.assertIn("decorate = false", hypr)


if __name__ == "__main__":
    unittest.main()
