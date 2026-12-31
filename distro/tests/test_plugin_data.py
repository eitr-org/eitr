"""Removing a plugin asks about its saved data folder and deletes it only when told to."""
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lib'))
import eitr_plugin_data
from eitr_plugins import Plugins


class PluginDataTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.home = Path(self.folder.name)
        environment = patch.dict(os.environ, {key: str(self.home / key) for key in
                                 ('XDG_CONFIG_HOME', 'XDG_DATA_HOME', 'XDG_STATE_HOME', 'XDG_CACHE_HOME')})
        environment.start()
        self.addCleanup(environment.stop)
        self.addCleanup(patch.stopall)
        patch('eitr_plugin_install.os.geteuid', return_value=1000).start()
        patch('eitr_plugin_install.policy_reason', return_value=None).start()
        patch('eitr_plugin_install.git', side_effect=AssertionError('Git used for bundled plugin')).start()
        self.manager = Plugins()
        patch.object(self.manager, 'systemctl', side_effect=AssertionError('Service operation')).start()
        self.manager.ensure_bundled()
        self.saved = eitr_plugin_data.folder('weather') / 'models'
        self.saved.mkdir(parents=True)
        (self.saved / 'model.bin').write_bytes(b'x' * 2048)

    def test_size_counts_regular_files_only(self):
        outside = self.home / 'outside.bin'
        outside.write_bytes(b'y' * 4096)
        (self.saved / 'link').symlink_to(outside)
        self.assertEqual(eitr_plugin_data.size('weather'), 2048)
        self.assertEqual(eitr_plugin_data.size('missing'), 0)
        self.assertEqual(next(row for row in self.manager.installed() if row['id'] == 'weather')['dataSize'], 2048)

    def test_declining_keeps_the_data(self):
        asked = []
        self.assertTrue(self.manager.remove('weather', lambda record: True, remove_data=lambda size: asked.append(size) or False))
        self.assertEqual(asked, [2048])
        self.assertTrue((self.saved / 'model.bin').is_file())

    def test_confirming_deletes_the_data_without_following_links(self):
        outside = self.home / 'outside.bin'
        outside.write_bytes(b'y')
        (self.saved / 'link').symlink_to(outside)
        self.assertTrue(self.manager.remove('weather', lambda record: True, remove_data=lambda size: True))
        self.assertFalse(eitr_plugin_data.folder('weather').exists())
        self.assertTrue(outside.is_file())

    def test_cancelled_removal_never_asks_about_data(self):
        self.assertFalse(self.manager.remove('weather', lambda record: False,
                                             remove_data=lambda size: self.fail('asked about data')))
        self.assertTrue((self.saved / 'model.bin').is_file())

    def test_symlinked_data_folder_is_neither_counted_nor_deleted(self):
        elsewhere = self.home / 'elsewhere'
        elsewhere.mkdir()
        (elsewhere / 'keep').write_text('keep')
        link = eitr_plugin_data.folder('hardware')
        link.symlink_to(elsewhere, target_is_directory=True)
        self.assertEqual(eitr_plugin_data.size('hardware'), 0)
        with self.assertRaises(ValueError):
            eitr_plugin_data.delete('hardware')
        self.assertTrue((elsewhere / 'keep').is_file())

    def test_size_text(self):
        self.assertEqual(eitr_plugin_data.size_text(512), '512 B')
        self.assertEqual(eitr_plugin_data.size_text(6871947674), '6.4 GiB')

    def test_invalid_plugin_id_cannot_leave_plugin_data_root(self):
        outside = self.home / 'XDG_DATA_HOME/eitr/outside'
        outside.mkdir(parents=True)
        (outside / 'keep').write_text('keep')
        for bad in ('..', '../outside', '/tmp/escape', 'nested/id', '', '.', 'Bad_Id', None):
            with self.subTest(plugin_id=bad):
                with self.assertRaises(ValueError):
                    eitr_plugin_data.folder(bad)
                with self.assertRaises(ValueError):
                    eitr_plugin_data.size(bad)
                with self.assertRaises(ValueError):
                    eitr_plugin_data.delete(bad)
        self.assertTrue((outside / 'keep').is_file())


if __name__ == '__main__':
    unittest.main()
