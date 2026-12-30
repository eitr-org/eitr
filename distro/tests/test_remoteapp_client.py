"""Client selection for single Windows apps."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from eitr_windows import remoteapp


class RemoteAppClientTests(unittest.TestCase):
    def test_private_client_requires_execute_permission(self):
        with tempfile.TemporaryDirectory() as directory:
            private = Path(directory) / "xfreerdp3-eitr"
            fallback = Path(directory) / "xfreerdp3"
            fallback.touch(mode=0o755)
            with patch.dict("os.environ", PATH=directory), patch.object(remoteapp, "EITR_CLIENT", str(private)):
                self.assertEqual(remoteapp.remoteapp_binary(), "xfreerdp3")
                private.touch(mode=0o644)
                self.assertEqual(remoteapp.remoteapp_binary(), "xfreerdp3")
                private.chmod(0o755)
                self.assertEqual(remoteapp.remoteapp_binary(), str(private))
                fallback.unlink()
                self.assertEqual(remoteapp.remoteapp_binary(), str(private))

    def test_missing_clients_keep_install_hint(self):
        with self.assertRaisesRegex(RuntimeError, "Windows apps need xfreerdp3"):
            remoteapp.remoteapp_binary(which=lambda name: None)

    def test_private_client_keeps_app_window_class(self):
        command = remoteapp.freerdp_remoteapp_command(
            {"username": "alice", "shared_dir": "/tmp/share"}, "app.exe", "App",
            client=remoteapp.EITR_CLIENT, app_id="editor",
        )
        self.assertEqual(command[0], "/usr/lib/eitr/freerdp/xfreerdp3-eitr")
        self.assertIn("/wm-class:eitr-windows-app-editor", command)
