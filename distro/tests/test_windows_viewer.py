"""Following a Windows installation: the browser viewer, `eitr-windows watch` and Open while installing."""
import contextlib
import io
from pathlib import Path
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

        with patch.object(cli, "is_installed", return_value=True), patch.object(cli, "open_viewer") as opener:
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


if __name__ == "__main__":
    unittest.main()
