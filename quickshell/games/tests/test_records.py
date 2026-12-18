import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RecordsTest(unittest.TestCase):
    def test_recovery_and_concurrent_updates(self):
        with tempfile.TemporaryDirectory() as directory:
            env = dict(os.environ, XDG_STATE_HOME=directory)
            command = [sys.executable, str(Path(__file__).resolve().parents[1] / 'records.py')]

            def scores(*args):
                return json.loads(subprocess.check_output(command + list(args), env=env))

            self.assertEqual(scores(), {})
            path = Path(directory) / 'eitr/games.json'
            path.parent.mkdir()
            for malformed in ('{', 'null', '{"chess-1":{"best":"bad"}}'):
                path.write_text(malformed)
                self.assertFalse(scores().get('chess-1'))
            workers = [subprocess.Popen(command + ['mines', '2', 'won', str(seconds)],
                                        stdout=subprocess.DEVNULL, env=env) for seconds in range(5, 10)]
            for worker in workers:
                self.assertEqual(worker.wait(), 0)
            scores('mines', '2', 'lost', '1')
            self.assertEqual(scores()['mines-2'], {'best': 5, 'won': 5, 'lost': 1})
            self.assertEqual(scores('mines', '0', 'won', '2')['mines-0']['best'], 2)
            for game in ('blocks', 'snake'):
                for points in (12, 140, 25):
                    scores(game, '1', 'lost', '9', str(points))
                self.assertEqual(scores()[game + '-1'], {'lost': 3, 'high': 140})
                self.assertNotIn(game + '-2', scores())
            for game in ('backgammon', 'go', 'sudoku', 'mahjong', 'four', 'reversi'):
                self.assertEqual(scores(game, '3', 'won', '14', '0')[game + '-3']['best'], 14)
