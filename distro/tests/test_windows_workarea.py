"""RemoteApp work-area tests never write to the session's root window."""
import os
import subprocess
import unittest
from unittest.mock import patch

from eitr_windows import workarea


class WorkAreaTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, DISPLAY=":123"))
        self.enterContext(patch.object(workarea, "_warned", False))
        self.run_command = self.enterContext(patch.object(workarea.subprocess, "run"))
        self.run_command.return_value.stdout = '[{"width":2560,"height":1080,"reserved":[0,30]}]'
        self.library = self.enterContext(patch.object(workarea.ct, "CDLL"))

    def test_focused_scaled_monitor(self):
        outputs = [{"width": 800, "height": 600},
                   {"focused": True, "x": -1600, "y": 20, "width": 2400, "height": 1500,
                    "scale": 1.5, "reserved": [10, 30, 5, 20]}]
        self.assertEqual(workarea.monitor_area(outputs), (-1590, 50, 1585, 950))
        self.assertEqual(workarea.monitor_area(outputs[:1]), (0, 0, 800, 600))

    def test_sets_four_cardinals_and_closes_display(self):
        x11 = self.library.return_value
        x11.XOpenDisplay.return_value = 81
        x11.XDefaultRootWindow.return_value = 42
        x11.XInternAtom.return_value = 91
        workarea.sync()
        x11.XInternAtom.assert_called_once_with(81, b"_NET_WORKAREA", 0)
        args = x11.XChangeProperty.call_args.args
        self.assertEqual(args[:6], (81, 42, 91, 6, 32, 0))
        self.assertEqual(list(args[6]), [0, 30, 2560, 1050])
        self.assertEqual(args[7], 4)
        x11.XCloseDisplay.assert_called_once_with(81)

    def test_unavailable_session_warns_once_and_can_retry(self):
        with self.assertLogs(workarea.__name__) as logs:
            with patch.dict(os.environ, DISPLAY=""):
                workarea.sync()
                self.run_command.assert_not_called()
            for error in (FileNotFoundError(), subprocess.TimeoutExpired("hyprctl", 2),
                          subprocess.CalledProcessError(1, "hyprctl")):
                self.run_command.side_effect = error
                workarea.sync()
            self.run_command.side_effect = None
            for payload in ("invalid", "null", "[]", "[{}]", '[{"reserved":42}]'):
                self.run_command.return_value.stdout = payload
                workarea.sync()
            self.library.assert_not_called()
            self.run_command.return_value.stdout = '[{"width":800,"height":600}]'
            self.library.side_effect = OSError("missing libX11")
            workarea.sync()
            self.library.side_effect = None
            self.library.return_value.XOpenDisplay.return_value = None
            workarea.sync()
            self.library.return_value.XChangeProperty.assert_not_called()
        self.assertEqual(len(logs.output), 1)
        self.assertEqual(self.run_command.call_args.kwargs["timeout"], 2)
