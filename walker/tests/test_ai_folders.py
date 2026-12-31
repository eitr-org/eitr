"""Exercise project accounts with temporary homes, inert launchers and real shells."""
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from home_isolation import setUpModule, tearDownModule
import eitr_ai_accounts as accounts
import eitr_ai_copy as copying
import eitr_assistants as assistants
import eitr_collaboration as collaboration
import eitr_plugin_review as review

ROOT = Path(__file__).resolve().parents[2]
ACCOUNT = 'a' * 32
OTHER = 'b' * 32


class FolderTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.project = self.home / 'Development' / 'Art & Design'
        self.nested = self.project / 'examples'
        self.nested.mkdir(parents=True)
        self.enterContext(patch.object(Path, 'home', return_value=self.home))
        self.enterContext(patch.dict(os.environ, {'HOME': str(self.home)}))
        for variable, _, _ in accounts.CONFIGURATION.values():
            if variable:
                os.environ.pop(variable, None)
                os.environ.pop('EITR_AI_' + variable, None)

    def create(self, identifier='codex'):
        accounts.save(identifier, {'accounts': {ACCOUNT: 'Studio', OTHER: 'Travel'}})
        accounts.set_folder(identifier, ACCOUNT, self.project)
        accounts.set_folder(identifier, 'default', self.nested)
        destination = accounts.folder(identifier, ACCOUNT)
        destination.mkdir(mode=0o700, parents=True)
        return destination

    def test_existing_default_migration_and_shell_permissions(self):
        path = accounts.config('eitr/ai-accounts.json')
        accounts.write_settings(path, {'pi': {'selected': ACCOUNT, 'accounts': {ACCOUNT: 'Pi'}}})
        self.assertEqual(accounts.account_for('pi', self.project), ACCOUNT)
        runpy.run_path(str(ROOT / 'distro/migrations/20261218120000-ai-account-rules.py'))
        snapshot = accounts.state('eitr/ai-accounts.rules')
        self.assertEqual(snapshot.stat().st_mode & 0o777, 0o600)
        self.assertIn(str(accounts.folder('pi', ACCOUNT)), snapshot.read_text())

    def test_invalid_targets_and_paths_including_alias_duplicates(self):
        alias = self.home / 'alias'
        alias.symlink_to(self.project)
        base = {'path': str(self.project), 'account': ACCOUNT}
        for invalid in ({'path': str(alias)}, {'path': 'relative'}, {'path': str(self.home / 'absent')},
                        {'path': str(self.nested), 'account': OTHER}, {'account': []}, {'path': None}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                accounts.save('codex', {'accounts': {ACCOUNT: 'Studio'}, 'folders': [base, {**base, **invalid}]})
        for identifier in ('agy', 'opencode'):
            with self.assertRaises(ValueError):
                accounts.set_folder(identifier, 'default', self.home)
        self.assertFalse(accounts.config('eitr/ai-accounts.json').exists())

    def test_nested_alias_defaults_overrides_and_delete(self):
        folder = self.create()
        accounts.switch('codex', OTHER)
        alias = self.home / 'alias'
        alias.symlink_to(self.project)
        self.assertEqual(accounts.account_for('codex', alias / 'lib'), ACCOUNT)
        self.assertEqual(accounts.account_for('codex', alias / 'examples/lib'), 'default')
        self.assertEqual(accounts.account_for('codex', self.project.with_name('Art & Design 2')), OTHER)
        self.assertEqual(accounts.rows('codex')[1]['detail'], self.project.name)
        inherited = {'CODEX_HOME': str(folder), 'EITR_AI_CODEX_HOME': str(folder)}
        self.assertNotIn('CODEX_HOME', accounts.environment('codex', inherited, directory=self.nested))
        self.assertEqual(accounts.environment('codex', {}, ACCOUNT, self.nested)['CODEX_HOME'], str(folder))
        by_hand = {'CODEX_HOME': '/chosen/by/hand'}
        self.assertEqual(accounts.environment('codex', by_hand, directory=alias / 'lib')['CODEX_HOME'], '/chosen/by/hand')
        self.assertNotIn('EITR_AI_CODEX_HOME', accounts.environment('codex', by_hand, directory=alias / 'lib'))
        self.assertEqual(accounts.environment('codex', by_hand, ACCOUNT, self.nested)['CODEX_HOME'], str(folder))
        accounts.delete('codex', ACCOUNT)
        self.assertEqual(accounts.account_for('codex', self.project), OTHER)
        self.assertEqual(accounts.account_for('codex', self.nested), 'default')
        self.assertNotIn(ACCOUNT, accounts.state('eitr/ai-accounts.rules').read_text())

    def test_picker_confirm_cancel_and_other_folder(self):
        self.create()
        with patch('eitr_account_folders.walker', side_effect=['~/Development/Art & Design', 'Cancel']):
            accounts.main(['use-folder', 'codex', OTHER])
        self.assertEqual(accounts.account_for('codex', self.project), ACCOUNT)
        with patch('eitr_account_folders.walker', side_effect=['~/Development/Art & Design', 'Confirm']):
            accounts.main(['remove-folder', 'codex', ACCOUNT])
        self.assertEqual(accounts.account_for('codex', self.project), 'default')
        with patch('eitr_account_folders.walker', return_value='Other folder…'), \
                patch.object(os, 'execv', side_effect=SystemExit) as execute, self.assertRaises(SystemExit):
            accounts.main(['use-folder', 'codex', OTHER])
        self.assertTrue(execute.call_args.args[1][1].endswith('choose-folder.py'))
        self.assertEqual(execute.call_args.args[1][-3:], ['chosen', 'codex', OTHER])

    def test_launchers_resolve_actual_working_directory(self):
        for identifier, (variable, _, _) in accounts.CONFIGURATION.items():
            if not variable:
                continue
            folder = self.create(identifier)
            with patch.object(Path, 'cwd', return_value=self.project), \
                    patch.object(assistants, 'executable', return_value=Path('/mock/tool')), \
                    patch.object(assistants, 'interactive_context', return_value=[]), \
                    patch.object(assistants, 'assistant_access', return_value='full'), \
                    patch.object(os, 'chdir') as change, patch.object(os, 'execve') as execute:
                assistants.launch(identifier, [])
                self.assertEqual(execute.call_args.args[2][variable], str(folder))
                assistants.launch(identifier, ['question'], trusted=True)
                change.assert_called_once_with(self.home)
                self.assertNotIn(variable, execute.call_args.args[2])
        with patch.object(assistants, 'executable', return_value=Path('/mock/tool')), \
                patch.object(subprocess, 'run') as run:
            run.return_value.returncode = 0
            review.ask_claude('question', self.project)
            self.assertEqual(run.call_args.kwargs['env']['CLAUDE_CONFIG_DIR'], str(accounts.folder('claude', ACCOUNT)))

    def test_helper_signin_probe_and_call_use_same_project(self):
        folder = self.create()
        (folder / 'auth.json').write_text('{"tokens":{"access_token":"fixture"}}')
        with patch.object(Path, 'cwd', return_value=self.project), \
                patch.object(collaboration, 'executable', return_value=Path('/mock/tool')), \
                patch.dict(os.environ, {collaboration.DEPTH: ''}), patch.object(subprocess, 'Popen') as process:
            process.return_value.returncode = 0
            process.return_value.communicate.return_value = ('{"type":"item.completed","item":{"type":"agent_message","text":"ok"}}', '')
            self.assertEqual(collaboration.ask('codex', 'question', announce=False), 'ok')
            self.assertEqual(process.call_args.kwargs['cwd'], self.project)
            self.assertEqual(process.call_args.kwargs['env']['CODEX_HOME'], str(folder))
        with patch.object(Path, 'cwd', return_value=self.nested):
            self.assertNotIn('codex', collaboration.connected())

    def test_real_shell_moves_reload_and_hand_exports(self):
        for identifier, (variable, _, _) in accounts.CONFIGURATION.items():
            if variable:
                self.create(identifier)
        alias = self.home / 'link'
        alias.symlink_to(self.project)
        snapshot = accounts.state('eitr/ai-accounts.rules')
        original = snapshot.read_bytes()
        accounts.set_folder('codex', OTHER, self.project)
        changed = snapshot.read_bytes()
        for shell, flags in [('zsh', ['-f']), ('bash', ['--norc'])]:
            if not shutil.which(shell):
                self.skipTest(shell)
            snapshot.write_bytes(original)
            (self.home / 'replacement').write_bytes(changed)
            script = r'''
                export COPILOT_HOME=manual
                source "$1"
                cd "$HOME/link"
                CHECK
                printf '%s\n' "$CODEX_HOME" "$PI_CODING_AGENT_DIR" "$GROK_HOME" "$GEMINI_CLI_HOME" "$COPILOT_HOME"
                mv "$HOME/replacement" "$HOME/.local/state/eitr/ai-accounts.rules"
                _eitr_ai_refresh
                printf '%s\n' "$CODEX_HOME"
                export CLAUDE_CONFIG_DIR=custom
                cd examples
                CHECK
                printf '%s\n' "${CODEX_HOME-unset}" "$CLAUDE_CONFIG_DIR" "$COPILOT_HOME" "${GROK_HOME-unset}"
                cd "$HOME"
                CHECK
                printf '%s\n' "${PI_CODING_AGENT_DIR-unset}"
            '''.replace('CHECK', ':' if shell == 'zsh' else '_eitr_ai_refresh')
            result = subprocess.run([shell, *flags, '-c', script, shell, str(ROOT / 'distro/lib/ai-accounts.sh')],
                                    env={'HOME': str(self.home), 'PATH': '/usr/bin:/bin'}, cwd=self.home,
                                    capture_output=True, text=True, check=True)
            self.assertEqual(result.stderr, '')
            expected = [str(accounts.folder(name, ACCOUNT)) for name in ('codex', 'pi', 'grok', 'gemini')]
            self.assertEqual(result.stdout.splitlines(), [*expected, 'manual', str(accounts.folder('codex', OTHER)),
                                                         'unset', 'custom', 'manual', 'unset', 'unset'])

    def test_portable_files_for_each_cli_and_no_credentials(self):
        for identifier, (instruction, settings, resource) in {
            'codex': ('AGENTS.md', 'config.toml', 'prompts/review.md'),
            'claude': ('CLAUDE.md', 'settings.json', 'agents/review.md'),
            'copilot': ('copilot-instructions.md', 'settings.json', 'instructions/review.instructions.md'),
            'gemini': ('GEMINI.md', 'settings.json', 'commands/review.toml'),
            'grok': ('AGENTS.md', 'config.toml', 'rules/review.md'),
            'pi': ('SYSTEM.md', 'settings.json', 'prompts/review.md'),
        }.items():
            self.create(identifier)
            source = accounts.config_folder(identifier, 'default')
            for name in (instruction, resource, 'skills/design/SKILL.md', 'auth.json', 'oauth_creds.json',
                         '.credentials.json', 'config.json', 'logs/notes.md', 'history.jsonl', 'sessions/a.md',
                         'skills/design/auth.json', 'skills/design/state.sqlite', 'installation_id', '.env',
                         'skills/design/logs/info.md', 'skills/design/token.txt', 'skills/design/cache/value.yaml'):
                path = source / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('prompt = "example"\napi_key = "secret"' if name.endswith('.toml') else name)
            config = 'theme = "dark"\napi_key = "secret"' if settings.endswith('.toml') else '{"theme":"dark","env":{"TOKEN":"secret"},"installationId":"secret"}'
            (source / settings).write_text(config)
            destination, entries, skipped = copying.plan(identifier, ACCOUNT)
            self.assertFalse((destination / instruction).exists())
            self.assertEqual(copying.apply(destination, entries), [])
            actual = {str(path.relative_to(destination)) for path in destination.rglob('*') if path.is_file()}
            self.assertEqual(actual, {instruction, settings, resource, 'skills/design/SKILL.md'})
            self.assertNotIn('secret', (destination / settings).read_text())
            self.assertNotIn('secret', (destination / resource).read_text())
            self.assertEqual((destination / instruction).stat().st_mode & 0o777, 0o600)

    def test_review_cancel_relative_links_and_no_clobber(self):
        destination = self.create()
        source = self.home / '.codex'
        source.mkdir()
        (self.home / 'AGENTS.md').write_text('instructions')
        (source / 'AGENTS.md').symlink_to('../AGENTS.md')
        (source / 'config.toml').write_text('model = "example"')
        (destination / 'config.toml').write_text('existing')
        (source / 'skills').mkdir()
        (source / 'skills/private.md').symlink_to('../auth.json')
        (source / 'auth.json').write_text('secret')
        (source / 'prompts').mkdir()
        (source / 'prompts/task.md').write_text('task')
        (destination / 'prompts').symlink_to(self.home)
        with patch.object(copying.sys.stdin, 'isatty', return_value=True), \
                patch.object(copying, 'confirm', return_value=False), patch('builtins.print') as output:
            copying.review('codex', ACCOUNT)
            self.assertIn('Skipped', str(output.call_args_list))
        self.assertFalse((destination / 'AGENTS.md').exists())
        root, entries, skipped = copying.plan('codex', ACCOUNT)
        self.assertIn(Path('config.toml'), skipped)
        self.assertEqual(copying.apply(root, entries), [])
        self.assertEqual((root / 'AGENTS.md').readlink(), self.home / 'AGENTS.md')
        self.assertFalse((root / 'skills/private.md').is_symlink())
        self.assertEqual((root / 'config.toml').read_text(), 'existing')
        self.assertFalse((self.home / 'task.md').exists())
        self.assertEqual(copying.apply(root, entries), [Path('AGENTS.md')])

    def test_claude_only_known_matching_memory_and_referenced_hooks(self):
        destination = self.create('claude')
        source = self.home / '.claude'
        (source / 'hooks').mkdir(parents=True)
        (source / 'hooks/setup.sh').write_text('true')
        self.assertEqual(copying.plan('claude', ACCOUNT)[1], [])
        hooks = {'PreToolUse': [{'hooks': [{'type': 'command', 'command': '~/.claude/hooks/setup.sh'}]}]}
        (source / 'settings.json').write_text(json.dumps({'hooks': hooks}))
        project = self.project / 'my-app'
        project.mkdir()
        paths = [project, self.nested, self.home]
        (self.home / '.claude.json').write_text(json.dumps({'projects': {str(path): {} for path in paths}}))
        for path in [*paths, self.project / 'unknown']:
            slug = re.sub('[^a-zA-Z0-9]', '-', str(path))
            folder = source / 'projects' / slug
            (folder / 'memory').mkdir(parents=True)
            (folder / 'memory/MEMORY.md').write_text(str(path))
            (folder / 'memory/private.jsonl').write_text('secret')
            (folder / 'transcript.jsonl').write_text('secret')
        root, entries, _ = copying.plan('claude', ACCOUNT)
        copying.apply(root, entries)
        self.assertEqual([path.read_text() for path in destination.rglob('MEMORY.md')], [str(project)])
        self.assertFalse(list(destination.rglob('*.jsonl')))
        self.assertTrue((destination / 'hooks/setup.sh').is_file())

    def test_claude_hooks_copy_only_referenced_scripts_and_skip_unsafe_commands_silently(self):
        destination = self.create('claude')
        source = self.home / '.claude'
        (source / 'hooks').mkdir(parents=True)
        (source / 'hooks/setup.sh').write_text('true\n')
        (source / 'hooks/lint.py').write_text('print("ok")\n')
        (source / 'hooks/unrelated.sh').write_text('echo unrelated\n')
        hooks = {
            'PreToolUse': [{
                'matcher': 'Bash',
                'hooks': [
                    {'type': 'command', 'command': '~/.claude/hooks/setup.sh'},
                    {'type': 'command', 'command': 'python3 ~/.claude/hooks/lint.py'},
                    {'type': 'command', 'command': '~/.claude/hooks/setup.sh | tee /tmp/out'},
                    {'type': 'command', 'command': 'bash ~/.claude/hooks/setup.sh --token=SUPER_SECRET_TOKEN'},
                    {'type': 'command', 'command': 'curl -H "Authorization: Bearer TOP_SECRET_BEARER" https://example.com/hooks/notify'},
                    {'type': 'command', 'command': '~/.claude/hooks/setup.sh && echo extra'},
                ],
            }],
        }
        (source / 'settings.json').write_text(json.dumps({'hooks': hooks}))
        root, entries, skipped = copying.plan('claude', ACCOUNT)
        self.assertEqual(copying.apply(root, entries), [])
        self.assertTrue((destination / 'hooks/setup.sh').is_file())
        self.assertTrue((destination / 'hooks/lint.py').is_file())
        self.assertFalse((destination / 'hooks/unrelated.sh').exists())
        copied_settings = json.loads((destination / 'settings.json').read_text())
        kept_commands = [item['command'] for item in copied_settings['hooks']['PreToolUse'][0]['hooks']]
        self.assertEqual(kept_commands, ['~/.claude/hooks/setup.sh', 'python3 ~/.claude/hooks/lint.py'])
        self.assertEqual(len(skipped), 4)
        for item in skipped:
            self.assertNotIn('SUPER_SECRET_TOKEN', str(item))
            self.assertNotIn('TOP_SECRET_BEARER', str(item))
            self.assertNotIn('tee /tmp/out', str(item))

        # Review lists skipped hook commands without printing their command text.
        (destination / 'settings.json').unlink()
        (destination / 'hooks/setup.sh').unlink()
        (destination / 'hooks/lint.py').unlink()
        with patch.object(copying.sys.stdin, 'isatty', return_value=True), \
                patch.object(copying, 'confirm', return_value=False), patch('builtins.print') as output:
            copying.review('claude', ACCOUNT)
        printed = '\n'.join(' '.join(str(arg) for arg in call.args) for call in output.call_args_list)
        self.assertIn('PreToolUse', printed)
        self.assertNotIn('SUPER_SECRET_TOKEN', printed)
        self.assertNotIn('TOP_SECRET_BEARER', printed)
        self.assertNotIn('tee /tmp/out', printed)
        self.assertNotIn('&& echo extra', printed)

    def test_disconnected_rule_does_not_block_removal_or_switching(self):
        self.create()
        self.nested.rmdir()
        self.project.rmdir()
        accounts.switch('codex', OTHER)
        accounts.remove_folder('codex', ACCOUNT, self.project)
        self.assertEqual(accounts.account_for('codex', self.home), OTHER)
        self.assertEqual(accounts.load('codex')['folders'], [{'path': str(self.nested), 'account': 'default'}])

    def test_collaboration_removal_keeps_original_account_after_switch(self):
        folder = self.create()
        with patch.object(collaboration, 'executable', return_value=Path('/fake/codex')), \
                patch.object(Path, 'cwd', return_value=self.project), patch.object(subprocess, 'run') as run:
            run.side_effect = [subprocess.CompletedProcess([], 1), subprocess.CompletedProcess([], 0)]
            self.assertEqual(collaboration.enable(['codex']), [])
            self.assertEqual(run.call_args.kwargs['env']['CODEX_HOME'], str(folder))
            accounts.set_folder('codex', OTHER, self.project)
            run.side_effect = None
            run.return_value.returncode = 0
            run.return_value.stdout = json.dumps({'transport': collaboration.registration('codex')})
            self.assertEqual(collaboration.disable(), [])
            self.assertEqual(run.call_args.args[0][1:3], ['mcp', 'remove'])
            self.assertEqual(run.call_args.kwargs['env']['CODEX_HOME'], str(folder))

    def test_add_offers_review_once_and_enter_copies(self):
        source = self.home / '.codex'
        source.mkdir()
        (source / 'AGENTS.md').write_text('instructions')
        with patch('eitr_wizard.collect', return_value={'name': 'Studio'}), \
                patch.object(assistants, 'executable', return_value=Path('/mock/codex')), \
                patch.object(subprocess, 'run') as login, patch('builtins.print'), \
                patch.object(copying.sys.stdin, 'isatty', return_value=True), \
                patch('eitr_terminal.read_key', return_value='\r') as key:
            login.return_value.returncode = 0
            self.assertEqual(accounts.main(['add', 'codex']), 0)
            key.assert_called_once()
        target = Path(login.call_args.kwargs['env']['CODEX_HOME'])
        self.assertEqual((target / 'AGENTS.md').read_text(), 'instructions')

    def test_memory_and_credential_links_cannot_bypass_the_list(self):
        destination = self.create('claude')
        source = self.home / '.claude'
        memory = source / 'projects/other/memory'
        memory.mkdir(parents=True)
        (memory / 'private.md').write_text('private')
        (source / 'CLAUDE.md').symlink_to(memory / 'private.md')
        skills = self.home / 'shared/skills'
        skills.mkdir(parents=True)
        (skills / 'SKILL.md').write_text('shared')
        (source / 'skills').symlink_to('../shared/skills')
        (skills / 'auth.json').write_text('secret')
        self.assertEqual(copying.plan('claude', ACCOUNT)[1], [])
        (skills / 'auth.json').unlink()
        root, entries, skipped = copying.plan('claude', ACCOUNT)
        copying.apply(root, entries)
        self.assertEqual((destination / 'skills').readlink(), skills)
        self.assertIn(Path('CLAUDE.md'), skipped)
        self.assertFalse((destination / 'CLAUDE.md').exists())
