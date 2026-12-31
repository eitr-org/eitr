import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'distro/lib'))
import eitr_idle as idle

TEMPLATE = (ROOT / 'hypr/hypridle.conf').read_text()
TOGGLE = ROOT / 'walker/scripts/actions/toggle/idle-lock.sh'


class IdleTests(unittest.TestCase):
    def test_defaults_match_shipped_config(self):
        self.assertEqual(idle.render(TEMPLATE, idle.defaults()), TEMPLATE)

    def test_toggles_and_new_timeout_change_only_listeners(self):
        settings = idle.defaults()
        settings['dim']['enabled'] = False
        settings['suspend']['enabled'] = False
        settings['lock']['minutes'] = 5
        expected = TEMPLATE.split('listener {')[0]
        expected += 'listener {\n    timeout = 300\n    on-timeout = loginctl lock-session\n}\n\n'
        expected += ('listener {\n    timeout = 1800\n    on-timeout = hyprctl dispatch dpms off\n'
                     '    on-resume = hyprctl dispatch dpms on\n}\n')
        self.assertEqual(idle.render(TEMPLATE, settings), expected)
        for step in settings.values():
            step['enabled'] = False
        self.assertEqual(idle.render(TEMPLATE, settings), TEMPLATE.split('listener {')[0])

    def test_order_checks_enabled_steps_even_across_disabled_steps(self):
        settings = idle.defaults()
        settings['lock']['enabled'] = False
        for invalid_delay in (10, settings['dim']['minutes']):
            settings['screenOff']['minutes'] = invalid_delay
            with self.assertRaisesRegex(ValueError, 'increasing delays'):
                idle.render(TEMPLATE, settings)
        settings['dim']['enabled'] = False
        idle.render(TEMPLATE, settings)

    def test_missing_bad_and_partial_preferences(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'idle-settings.json'
            self.assertEqual(idle.load(path), idle.defaults())
            for invalid in ('{', '[]', '{"version":2}', '{"suspend":{"minutes":5}}', b'\xff'):
                path.write_bytes(invalid.encode() if isinstance(invalid, str) else invalid)
                self.assertEqual(idle.load(path), idle.defaults())
            path.write_text('{"dim":{"enabled":false,"minutes":"5"},"lock":{"enabled":1,"minutes":20}}')
            expected = idle.defaults()
            expected['dim']['enabled'] = False
            expected['lock']['minutes'] = 20
            self.assertEqual(idle.load(path), expected)

    def test_hand_edited_copy_is_kept_until_timings_are_saved(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {'XDG_CONFIG_HOME': directory, 'EITR_CODE_ROOT': str(ROOT)}):
            legacy = Path(directory) / 'hypr/hypridle.conf'
            legacy.parent.mkdir()
            legacy.write_text(TEMPLATE)
            self.assertEqual(idle.launch_config(ROOT), legacy)

    def test_launcher_falls_back_to_shipped_timings(self):
        source = (ROOT / 'distro/bin/eitr-launch').read_text()
        self.assertIn("selected = code('hypr/hypridle.conf', root)", source.split("if tool == 'hypridle':")[1].split('else:')[0])

    def test_save_and_launch_projection(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {'XDG_CONFIG_HOME': directory, 'EITR_CODE_ROOT': str(ROOT)}):
            self.assertEqual(idle.launch_config(ROOT), ROOT / 'hypr/hypridle.conf')
            settings = idle.defaults()
            settings['lock']['enabled'] = False
            preference = Path(directory) / idle.PREFERENCE
            generated = Path(directory) / idle.GENERATED
            preference.parent.mkdir()
            preference.write_text('{')
            with patch.object(idle.subprocess, 'run') as run:
                idle.save(settings)
                run.assert_called_once_with(['bash', str(TOGGLE), 'restart-if-running'], check=True, timeout=15)
            self.assertEqual(json.loads(preference.read_text()), {'version': 1, **settings})
            expected = idle.render(TEMPLATE, settings)
            self.assertEqual(generated.read_text(), expected)
            generated.unlink()
            self.assertEqual(idle.launch_config(ROOT), generated)
            self.assertEqual(generated.read_text(), expected)
            settings['suspend']['minutes'] = 1
            with patch.object(idle.subprocess, 'run') as run, self.assertRaises(ValueError):
                idle.save(settings)
            run.assert_not_called()
            self.assertEqual(generated.read_text(), expected)

    def test_restart_timeout_is_bounded(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {'XDG_CONFIG_HOME': directory, 'EITR_CODE_ROOT': str(ROOT)}):
            with patch.object(idle.subprocess, 'run', side_effect=idle.subprocess.TimeoutExpired(['bash'], 15)) as run:
                with self.assertRaises(idle.subprocess.TimeoutExpired):
                    idle.save(idle.defaults())
            self.assertEqual(run.call_args.kwargs['timeout'], 15)
