"""Following a Windows installation (the browser viewer, `eitr-windows watch`, Open while installing) and
forgetting the old Windows' RDP certificate when Windows is removed or set up again."""
import contextlib
import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "walker/tests"))
from home_isolation import setUpModule, tearDownModule  # noqa: F401, E402

from eitr_windows import cli, config, rdp, wizard  # noqa: E402

VIEWER = "http://127.0.0.1:8006"


class WindowsViewerTests(unittest.TestCase):
    def test_viewer_opens_through_the_app_launcher_in_its_own_session(self):
        popen = Mock()
        rdp.open_viewer(VIEWER, popen=popen)
        argv = popen.call_args.args[0]
        self.assertTrue(argv[0].endswith("walker/bin/app-launch"))
        self.assertEqual(argv[1:], ["xdg-open", VIEWER])
        self.assertTrue(popen.call_args.kwargs["start_new_session"])

    def test_viewer_waits_for_the_page_and_opens_anyway_after_the_timeout(self):
        fetch = Mock(side_effect=[OSError("refused"), OSError("refused"), contextlib.nullcontext()])
        sleeps = []
        popen = Mock()
        rdp.open_viewer_when_ready(VIEWER, popen=popen, fetch=fetch, sleeper=sleeps.append)
        self.assertEqual(fetch.call_count, 3)
        self.assertEqual(sleeps, [1, 1])
        popen.assert_called_once()

        never = Mock(side_effect=OSError("refused"))
        popen = Mock()
        rdp.open_viewer_when_ready(VIEWER, timeout=4, popen=popen, fetch=never, sleeper=lambda seconds: None)
        self.assertEqual(never.call_count, 4)
        popen.assert_called_once()

    def test_open_while_installing_shows_the_installation_instead_of_failing(self):
        base = Path.home() / "windows"
        notices = []
        popen = Mock()
        with patch.object(rdp, "is_installed", return_value=True), \
                patch.object(rdp, "get_status", return_value={"state": "installing", "web_url": VIEWER}):
            outcome = rdp.open_desktop(base, popen=popen, notifier=lambda title, body: notices.append(title))
        self.assertEqual(outcome, "installing")
        self.assertEqual(popen.call_args.args[0][1:], ["xdg-open", VIEWER])
        self.assertEqual(notices, ["Windows is still installing"])

    def test_watch_needs_an_installed_windows(self):
        with patch.object(cli, "is_installed", return_value=False), patch.object(cli, "open_viewer") as opener, \
                contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(cli.main(["watch"]), 1)
        opener.assert_not_called()
        self.assertIn("not set up", errors.getvalue())

        marker = Mock()
        marker.exists.return_value = False
        with patch.object(cli, "is_installed", return_value=True), patch.object(cli, "installing_marker", return_value=marker), \
                patch.object(cli, "open_viewer") as opener, contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(cli.main(["watch"]), 1)
        opener.assert_not_called()
        self.assertIn("only during installation", errors.getvalue())

        marker.exists.return_value = True
        with patch.object(cli, "is_installed", return_value=True), patch.object(cli, "installing_marker", return_value=marker), \
                patch.object(cli, "open_viewer") as opener:
            self.assertEqual(cli.main(["watch"]), 0)
        opener.assert_called_once_with(VIEWER)

    def test_setup_opens_the_installation_once_it_has_started(self):
        report = Mock(ok=True)
        viewer = Mock()
        with patch.object(wizard, "build_steps", return_value=[]), \
                patch.object(wizard, "apply_install", return_value={"shared_dir": str(Path.home() / "Windows")}), \
                contextlib.redirect_stdout(io.StringIO()):
            code = wizard.run_install_wizard(
                base=Path.home() / "windows",
                collector=lambda title, steps: {},
                preflight_fn=lambda target: report,
                viewer_fn=viewer,
            )
        self.assertEqual(code, 0)
        viewer.assert_called_once_with(f"http://{config.RDP_HOST}:{config.WEB_PORT}")

        viewer = Mock()
        with patch.object(wizard, "build_steps", return_value=[]), contextlib.redirect_stdout(io.StringIO()):
            code = wizard.run_install_wizard(
                base=Path.home() / "windows",
                collector=Mock(side_effect=KeyboardInterrupt),
                preflight_fn=lambda target: report,
                viewer_fn=viewer,
            )
        self.assertEqual(code, 130)
        viewer.assert_not_called()

    def test_remove_forgets_only_this_windows_certificate(self):
        certificate = rdp.rdp_certificate_path()
        other = certificate.with_name("192.168.1.20_3389.pem")
        certificate.parent.mkdir(parents=True, exist_ok=True)
        certificate.write_text("old windows\n")
        other.write_text("another server\n")
        base = Path.home() / "windows"
        config.write_private(config.config_path(base), '{"version": 1, "shared_dir": "' + str(Path.home() / "Windows") + '"}')
        config.write_private(config.compose_path(base), "compose\n")
        with patch.object(wizard, "disable_idle_timer"), patch.object(wizard, "show_launcher"), \
                patch("eitr_windows.launchers.remove_all_app_launchers"), contextlib.redirect_stdout(io.StringIO()):
            code = wizard.run_remove(base=base, runner=lambda args, **kwargs: subprocess.CompletedProcess(args, 0),
                                     confirm_fn=lambda question: True,
                                     prompt_fn=lambda prompt: wizard.REMOVE_CONFIRMATION)
        self.assertEqual(code, 0)
        self.assertFalse(certificate.exists())
        self.assertTrue(other.exists())
        rdp.forget_rdp_certificate()


if __name__ == "__main__":
    unittest.main()
