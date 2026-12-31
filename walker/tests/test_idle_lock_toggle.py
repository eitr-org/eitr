from pathlib import Path
import unittest


class IdleLockToggleTests(unittest.TestCase):
    def test_toggle_changes_service_without_notifications(self):
        root = Path(__file__).resolve().parents[2]
        script = (root / "walker/scripts/actions/toggle/idle-lock.sh").read_text()
        self.assertNotIn("notify-send", script)
        self.assertIn('pkill -u "$UID" -x hypridle', script)
        self.assertIn("uwsm app -- eitr-hypridle", script)
        self.assertIn("setsid eitr-hypridle", script)


class IdleLockRestartTests(unittest.TestCase):
    """Runs the script against stand-in commands; the real hypridle is never touched."""

    def run_restart(self, starts):
        import os
        import subprocess
        import tempfile
        root = Path(__file__).resolve().parents[2]
        work = Path(self.enterContext(tempfile.TemporaryDirectory()))
        bin_dir = work / "bin"
        bin_dir.mkdir()
        state = work / "running"
        state.write_text("yes")
        stubs = {
            "pgrep": f'[ "$(cat {state})" = yes ]',
            "pkill": f'echo no > {state}',
            "uwsm": f'{"echo yes > " + str(state) if starts else "exit 1"}',
            "eitr-run": "exit 0",
            "eitr-shell": f'echo "$@" >> {work / "ipc"}',
        }
        for name, body in stubs.items():
            stub = bin_dir / name
            stub.write_text(f"#!/bin/sh\n{body}\n")
            stub.chmod(0o755)
        environment = dict(os.environ, PATH=f"{bin_dir}:/usr/bin:/bin", XDG_RUNTIME_DIR=str(work))
        result = subprocess.run(["bash", str(root / "walker/scripts/actions/toggle/idle-lock.sh"), "restart-if-running"],
                                env=environment, capture_output=True, text=True, timeout=30)
        return result, (work / "ipc").read_text()

    def test_restart_reports_on_only_when_hypridle_came_back(self):
        result, ipc = self.run_restart(starts=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("idleLock true", ipc)

    def test_failed_restart_reports_off_and_fails(self):
        result, ipc = self.run_restart(starts=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("idleLock false", ipc)
        self.assertIn("did not start", result.stderr)
