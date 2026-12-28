"""Disk boundary, rule catalog and desktop integration checks."""
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from eitr_paths import GAMES

ROOT = Path(__file__).resolve().parents[3]
GAMES_DIR = ROOT / 'quickshell/games'


class GameDataTest(unittest.TestCase):
    def test_bad_save_does_not_hide_other_games(self):
        with tempfile.TemporaryDirectory() as directory:
            env = dict(os.environ, HOME=directory, XDG_STATE_HOME=directory)
            command = [sys.executable, str(GAMES_DIR / 'records.py')]
            subprocess.run(command + ['save', 'go'], input=b'null', env=env, check=True)
            path = Path(directory) / 'eitr/games/blocks.json'

            def envelope(version, snapshot):
                data = {'game': 'blocks', 'version': version, 'snapshot': snapshot}
                data['checksum'] = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
                return json.dumps(data).encode()

            invalid = {'level': 1, 'progress': True, 'elapsed': 50, 'settings': {}, 'history': [],
                       'state': {'result': '', 'board': [0] * 200, 'active': {'kind': 1, 'rotation': 10**12}}}
            for broken in (b'{', b'null', b'[]', b'\xff', b'[' * 5000, b' ' * 600000 + envelope(1, None),
                           envelope(2, None), envelope(1, invalid), envelope(1, None).replace(b'blocks', b'mines')):
                with self.subTest(size=len(broken)):
                    path.write_bytes(broken)
                    loaded = json.loads(subprocess.check_output(command + ['load'], env=env))
                    self.assertEqual(loaded['games'], {'go': None})

    def test_rules_and_handbook_match_in_every_language(self):
        book = ROOT / 'quickshell/desktop-bar/handbook'
        rules = json.loads((GAMES_DIR / 'rules.json').read_text())
        self.assertEqual(set(rules), set(GAMES))
        for locale in json.loads((ROOT / 'i18n/languages.json').read_text())['languages']:
            catalog = json.loads((ROOT / 'i18n/catalogs' / locale / 'qml.json').read_text())
            path = book / 'catalog.json' if locale == 'en' else book / 'catalogs' / (locale + '.json')
            apps = next(item['markdown'] for item in json.loads(path.read_text())['chapters'] if item['id'] == 'apps')
            for game in rules.values():
                self.assertNotRegex(game['sections']['Difficulty'], r'(?i)\b(elo|plies|ms|depth|milliseconds)\b')
                self.assertEqual(list(game['sections']), ['Goal', 'How to play', 'Controls', 'Difficulty', 'Tips'])
                self.assertIn('### ' + catalog[game['title']], apps)
                for key, message in game['sections'].items():
                    self.assertTrue(catalog[message].strip())
                    self.assertIn(f"**{catalog[key]}** — {catalog[message]}", apps)
                    if locale != 'en':
                        self.assertNotEqual(message, catalog[message])

    def test_home_launcher(self):
        desktop = ROOT / 'distro/applications/eitr-games.desktop'
        if shutil.which('desktop-file-validate'):
            subprocess.run(['desktop-file-validate', str(desktop)], check=True)
        text = desktop.read_text()
        self.assertIn('Exec=/usr/share/eitr/walker/bin/app-launch eitr-shell games --daemonize\n', text)
        for locale, label in zip(('de', 'es', 'fr', 'ja', 'ko', 'pt_BR', 'zh_CN'),
                                 ('Spiele', 'Juegos', 'Jeux', 'ゲーム', '게임', 'Jogos', '游戏'), strict=True):
            self.assertIn(f'Name[{locale}]={label}\n', text)
            for name in ('menus.json', 'qml.json'):
                catalog = json.loads((ROOT / 'i18n/catalogs' / locale / name).read_text())
                self.assertEqual(catalog['Games'], label)
        self.assertIn('Categories=Game;', text)
        self.assertIn('distro/applications/eitr-games.desktop', (ROOT / 'distro/pkg/eitr-desktop/PKGBUILD').read_text())


class GameSoundTest(unittest.TestCase):
    """Every sound a game asks for is one GameSounds loads, and every file it loads ships."""

    def declared(self):
        text = (GAMES_DIR / 'GameSounds.qml').read_text()
        names = re.search(r'names:\s*\[([^\]]*)\]', text, re.S)
        return set(re.findall(r'"([a-z]+)"', names.group(1)))

    def test_requested_sounds_exist(self):
        declared = self.declared()
        choice = re.compile(r'(?:\?|:|=>|\()\s*"([a-z]+)"')
        requested = set()
        for path in sorted(GAMES_DIR.glob('*.qml')):
            if path.name == 'GameSounds.qml':
                continue
            lines = path.read_text().splitlines()
            for index, line in enumerate(lines):
                if re.search(r'soundFor|\bsound\(', line):
                    window = line + ' ' + (lines[index + 1] if index + 1 < len(lines) else '')
                    requested.update(choice.findall(window))
        self.assertGreaterEqual(len(requested), 15)
        self.assertEqual(requested - declared, set())

    def test_declared_sounds_ship(self):
        files = {path.stem for path in (GAMES_DIR / 'sounds').glob('*.wav')}
        self.assertEqual(self.declared(), files)
        result = subprocess.run([sys.executable, str(ROOT / 'tools/game-sounds.py'), '--check'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class SidebarTextTest(unittest.TestCase):
    """Shortcuts are key caps and numbers are metric rows, never text glued onto a label."""

    def test_no_glued_shortcuts_or_dotted_status(self):
        sources = sorted((ROOT / 'quickshell/games').glob('*.qml'))
        self.assertTrue(sources)
        glued = re.compile(r'tr\("[^"]+"\)\s*\+\s*"\s+[A-Z0-9]{1,5}"')
        for path in sources:
            text = path.read_text()
            with self.subTest(path=path.name):
                match = glued.search(text)
                self.assertIsNone(match, match and f'shortcut glued onto a label: {match.group(0)}')
                self.assertFalse('·' in text, 'status joined with a middle dot')
