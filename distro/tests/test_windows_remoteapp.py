"""Mocked unit tests for Windows RemoteApp setup, app discovery, path mapping and launch."""
import json
import os
import shutil
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "walker/tests"))
from home_isolation import setUpModule, tearDownModule  # noqa: F401, E402

from eitr_windows import agent, launchers, rdp, remoteapp, runtime  # noqa: F402

from test_windows_apps import completed, install_vm


class RemoteAppArgvAndLaunchTests(unittest.TestCase):
    def setUp(self):
        self.sync_area = self.enterContext(patch.object(remoteapp.workarea, "sync"))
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

        self.assertEqual(self.sync_area.call_count, 2)
        self.assertEqual(notices[0][0], "Starting Windows...")
        self.assertFalse(any("SuperSecretPass" in item for item in captured["argv"]))
        self.assertEqual(captured["stdin"], "SuperSecretPass123456789\n")
        app_arg = next(item for item in captured["argv"] if item.startswith("/app:"))
        self.assertIn(r"program:C:\Windows\System32\wscript.exe", app_arg)
        self.assertIn(r"\\tsclient\Windows\.eitr\agent.vbs", app_arg)
        request, = (shared / ".eitr/launch").glob("*.json")
        self.assertEqual(json.loads(request.read_text())["args"], r'"\\tsclient\Windows\notes 1.txt"')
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
        self.sync_area.reset_mock()
        def acknowledge(seconds):
            requests = list((root / "Windows/.eitr/launch").glob("*.json"))
            for request in requests:
                request.with_suffix(".ack").touch()
                request.unlink()

        with patch.object(remoteapp, "get_status", return_value={"state": "running"}):
            remoteapp.open_remoteapp(
                "notepad",
                base=base,
                popen=Mock(side_effect=AssertionError("second client")),
                sleeper=acknowledge,
                which=lambda name: "/usr/bin/sdl-freerdp3",
                notifier=Mock(),
                pid_probe=lambda pid: pid in alive,
            )
        self.sync_area.assert_called_once_with()
        sessions = remoteapp.load_sessions(base, pid_probe=lambda pid: pid in alive)
        self.assertEqual({entry["pid"] for entry in sessions["apps"]}, {2002})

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
            self.assertEqual(set(killed_apps), {2002})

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

    def test_timeout_reconnects_with_one_pending_request_and_logs_reason(self):
        root = Path(os.environ["HOME"])
        shared = root / "Windows"
        sleeper = Mock()
        connect = Mock()
        with patch.object(agent, "state", return_value=root / "rdp.log"):
            agent.dispatch(root, shared, r"C:\app.exe", '"/file name"', lambda: True, connect, sleeper)
        connect.assert_called_once_with(agent.PROGRAM, agent.COMMAND)
        self.assertEqual(sleeper.call_count, 50)
        self.assertIn("5 seconds", (root / "rdp.log").read_text())
        request, = (shared / ".eitr/launch").iterdir()
        self.assertEqual(json.loads(request.read_text()), {
            "token": request.stem, "exe": r"C:\app.exe", "args": '"/file name"',
        })

    def test_a_request_taken_without_acknowledgement_is_never_sent_again(self):
        root = Path(os.environ["HOME"])
        shared = root / "Windows"
        def take(_seconds):
            for request in (shared / ".eitr/launch").glob("*.json"):
                request.unlink()
        connect = Mock()
        with patch.object(agent, "state", return_value=root / "rdp.log"):
            self.assertIsNone(agent.dispatch(root, shared, r"C:\app.exe", "", lambda: True, connect, Mock(side_effect=take)))
        connect.assert_not_called()
        self.assertEqual(list((shared / ".eitr/launch").iterdir()), [])
        self.assertIn("not sending it again", (root / "rdp.log").read_text())

    def test_cold_start_removes_malformed_and_abandoned_requests_even_if_launch_fails(self):
        root = Path(os.environ["HOME"])
        queue = root / "Windows/.eitr/launch"
        queue.mkdir(parents=True)
        for name in ("bad.json", "old.ack", "old.json.running"):
            (queue / name).write_text("{")
        with self.assertRaises(OSError):
            agent.dispatch(root, root / "Windows", r"C:\app.exe", "", lambda: False,
                           Mock(side_effect=OSError), Mock())
        self.assertEqual(list(queue.iterdir()), [])

    def test_agent_uses_hidden_launcher_and_passes_arguments_as_data(self):
        script = Path(agent.__file__).with_suffix(".ps1").read_text()
        launcher = Path(agent.__file__).with_suffix(".vbs").read_text()
        self.assertNotRegex(script, r"(?i)\b(?:Invoke-Expression|iex)\b")
        self.assertIn("Start-Process -FilePath $request.exe -ArgumentList $request.args", script)
        self.assertIn("$request.token -cne $token", script)
        self.assertIn("$request.exe -notmatch", script)
        self.assertIn("MainWindowHandle -ne 0", script)
        self.assertIn("SessionId -eq $session", script)
        self.assertIn("-WindowStyle Hidden", launcher)
        self.assertIn("shell.Run(command, 0, True)", launcher)
