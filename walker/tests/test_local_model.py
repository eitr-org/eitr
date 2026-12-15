"""Local assistant preference and CLI, with an isolated model store and no service."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import eitr_local_assistant as local
from eitr_paths import code, config, read_settings, write_settings


class LocalModelTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        environment = patch.dict(os.environ, {key: str(root / key) for key in
                                 ('XDG_CONFIG_HOME', 'XDG_STATE_HOME', 'XDG_DATA_HOME')})
        environment.start()
        self.addCleanup(environment.stop)
        self.settings = config('eitr/ai.json')

    def cli(self, *arguments, success=True):
        result = subprocess.run([sys.executable, str(code('walker/scripts/actions/ai-assistant.py')), *arguments],
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout.strip()

    def add_model(self, relative, metadata=None):
        manifest = local.models() / 'manifests' / relative
        manifest.parent.mkdir(parents=True, exist_ok=True)
        blobs = local.models() / 'blobs'
        blobs.mkdir(exist_ok=True)
        digest = 'a' * 64
        layer = 'b' * 64
        manifest.write_text(json.dumps({'config': {'digest': 'sha256:' + digest},
                                        'layers': [{'digest': 'sha256:' + layer}]}))
        (blobs / ('sha256-' + digest)).write_text(json.dumps(metadata or {}))
        (blobs / ('sha256-' + layer)).touch()

    def test_cli_round_trip_preserves_other_preferences_and_invalid_set_is_atomic(self):
        self.assertEqual(self.cli('local-model', 'get'), 'qwen3:4b')
        self.assertFalse(self.settings.exists())
        write_settings(self.settings, {'assistant': 'other', 'access': 'ask'})
        self.cli('local-model', 'set', 'qwen3:1.7b')
        self.cli('local-model', 'set', '--bad', success=False)
        self.cli('local-model', 'set', 'extra', 'arguments', success=False)
        self.assertEqual(self.cli('local-model', 'get'), 'qwen3:1.7b')
        self.assertEqual(read_settings(self.settings), {'assistant': 'other', 'access': 'ask',
                                                       'localModel': 'qwen3:1.7b', 'version': 1})
        summary = json.loads(self.cli('local-state', '--json'))
        self.assertEqual(summary['defaultModel'], 'qwen3:1.7b')
        self.assertFalse(summary['ready'])
        self.assertEqual([choice['model'] for choice in summary['suggestions']],
                         ['qwen3:1.7b', 'qwen3:4b', 'qwen3:8b'])

    def test_invalid_or_unreadable_preference_falls_back_without_rewriting_it(self):
        for value in (None, [], {}, 1, '', 'bad name', 'x\n', '..', '../model', 'a//b', 'a/../b', 'a:b:c',
                      'name:', ':tag', 'x:-tag', 'a.b/model', '-flag', 'x;cmd', 'x:cloud', 'x:4b-CLOUD',
                      'a' * 81, 'm:' + 'b' * 81, 'x' * 81 + '/model'):
            with self.subTest(value=value):
                write_settings(self.settings, {'localModel': value})
                self.assertEqual(local.selected_model(), local.DEFAULT_MODEL)
                with self.assertRaises(ValueError):
                    local.set_model(value)
        self.settings.write_text('{broken')
        self.assertEqual(local.selected_model(), local.DEFAULT_MODEL)
        self.assertEqual(self.settings.read_text(), '{broken')

    def test_activation_checks_local_manifest_blobs_and_remote_aliases(self):
        model = 'my_team/My-Model.2:_Q4_K_M'
        relative = 'registry.ollama.ai/my_team/My-Model.2/_Q4_K_M'
        self.cli('local-model', 'activate', model, success=False)
        self.add_model(relative, {'remote_host': 'https://example.invalid', 'remote_model': 'remote'})
        self.cli('local-model', 'activate', model, success=False)
        self.assertFalse(self.settings.exists())
        self.add_model(relative)
        self.cli('local-model', 'activate', model)
        self.assertEqual(local.selected_model(), model)
        self.assertTrue(local.model_present())
        self.assertFalse(local.model_present(model=local.DEFAULT_MODEL))
        self.add_model('registry.ollama.ai/library/custom/latest')
        self.assertTrue(local.model_present(model='custom'))
        self.add_model('hf.co/author/example/latest')
        self.cli('local-model', 'activate', 'hf.co/author/example')
        self.assertTrue(local.model_present())

    def test_one_shot_and_interactive_sessions_use_selected_model(self):
        model = 'team/model:v2'
        local.set_model(model)
        server = Mock()
        server.open.return_value = io.BytesIO(b'{"response":"hello"}')
        with patch.object(local, 'installed', return_value=True), patch.object(local, 'ensure_running'), \
                patch.object(local, 'opener', return_value=server), patch.object(local, 'binary', return_value='ollama'), \
                patch.object(local.subprocess, 'run') as run, patch.object(local.os, 'execve') as execute, \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(local.ask('Hello'), 'hello')
            self.assertEqual(json.loads(server.open.call_args.args[0].data)['model'], model)
            local.launch(['Hello'])
        self.assertIn(model, output.getvalue())
        self.assertEqual(run.call_args.args[0], ['ollama', 'run', model, '--', 'Hello'])
        self.assertEqual(execute.call_args.args[1], ['ollama', 'run', model])

    def test_setup_uses_selected_size_and_download_and_keeps_failed_preference(self):
        local.set_model('qwen3:8b')
        with patch.object(local, 'binary', return_value='/mock/ollama'), patch.object(local, 'ensure_running'), \
                patch.object(local.subprocess, 'run', return_value=Mock(returncode=0)) as run, \
                contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(local.setup(lambda question: True), 1)
        self.assertIn('about 5.2 GB', output.getvalue())
        self.assertNotIn('2.5 GB', output.getvalue())
        self.assertEqual(run.call_args.args[0], ['/mock/ollama', 'pull', 'qwen3:8b'])
        self.assertEqual(local.selected_model(), 'qwen3:8b')
