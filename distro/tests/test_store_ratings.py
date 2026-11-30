"""Exercise the Store ratings client without touching the desktop or network."""
import io
import json
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'distro/lib'), str(ROOT / 'walker/tests')]
from home_isolation import setUpModule, tearDownModule
import eitr_store_ratings as ratings

ITEM = 'lockscreens/official/clockwork/tape'
SNAPSHOT = {'version': 1, 'generated': '2026-11-30T12:00:00.000Z',
            'items': {ITEM: {'count': 6, 'average': 4.3}, 'wallpapers/community/pack': {'count': 2}}}


class Response(io.BytesIO):
    status = 200

    def __init__(self, data):
        super().__init__(json.dumps(data).encode())


class StoreRatingsTests(unittest.TestCase):
    def setUp(self):
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.home = Path(home)
        self.enterContext(patch('pathlib.Path.home', return_value=self.home))

    def test_cache_uses_valid_cached_snapshot_if_network_or_schema_fails(self):
        def fetch(request, *, timeout):
            self.assertEqual(timeout, 5)
            self.assertEqual(request.full_url, ratings.BASE + 'ratings.json')
            return Response(SNAPSHOT)

        self.assertFalse(ratings.voter_path().exists())
        self.assertEqual(ratings.snapshot(fetch)['ratings'], SNAPSHOT['items'])
        self.assertFalse(ratings.voter_path().exists())
        with patch('eitr_store_ratings.time.time', return_value=10**12):
            invalid = dict(SNAPSHOT, items={ITEM: {'count': 1, 'average': 5}})
            self.assertEqual(ratings.snapshot(lambda *args, **kwargs: Response(invalid))['ratings'], SNAPSHOT['items'])
            self.assertEqual(ratings.snapshot(self.offline)['ratings'], SNAPSHOT['items'])

    def test_invalid_snapshot_ignores_entire_payload(self):
        for row in ({'count': True}, {'count': 3}, {'count': 3, 'average': True},
                    {'count': 2, 'average': 4.3}, {'count': 5, 'average': float('nan')},
                    {'count': 5, 'average': 4.31}, {'count': 5, 'average': 5, 'extra': ''}):
            with self.subTest(row=row):
                invalid = dict(SNAPSHOT, items={ITEM: row})
                self.assertEqual(ratings.snapshot(lambda *args, **kwargs: Response(invalid))['ratings'], {})
        for generated in ('unknown', '2026-02-30T12:00:00.000Z'):
            invalid = dict(SNAPSHOT, generated=generated)
            self.assertEqual(ratings.snapshot(lambda *args, **kwargs: Response(invalid))['ratings'], {})
        with self.assertRaises(ValueError):
            ratings.read_json(io.BytesIO(b'{"version":1,"version":2}'))

    @staticmethod
    def offline(*args, **kwargs):
        raise TimeoutError

    def test_vote_id_persists_changes_removal_and_manual_reset(self):
        bodies = []

        def send(request, *, timeout):
            self.assertEqual(request.method, 'POST')
            self.assertEqual(timeout, 5)
            self.assertEqual(request.full_url, ratings.BASE + 'vote')
            self.assertEqual(request.get_header('Content-type'), 'application/json')
            bodies.append(json.loads(request.data))
            return Response({})

        self.assertEqual(ratings.vote(ITEM, 0, send), {})
        self.assertFalse(ratings.voter_path().exists())
        self.assertEqual(ratings.vote(ITEM, 4, send), {})
        original = ratings.voter_path().read_text()
        self.assertRegex(original, r'^[0-9a-f]{64}$')
        self.assertEqual(stat.S_IMODE(ratings.voter_path().stat().st_mode), 0o600)
        self.assertEqual(bodies[0], {'item': ITEM, 'stars': 4, 'voter': original})
        self.assertEqual(ratings.own_votes(), {ITEM: 4})
        self.assertEqual(ratings.vote(ITEM, 2, send), {})
        self.assertEqual(ratings.own_votes(), {ITEM: 2})
        self.assertEqual(ratings.vote(ITEM, 0, send), {})
        self.assertEqual(ratings.own_votes(), {})
        self.assertEqual({body['voter'] for body in bodies}, {original})
        ratings.vote(ITEM, 5, send)
        ratings.voter_path().unlink()
        self.assertEqual(ratings.own_votes(), {})
        ratings.vote(ITEM, 1, send)
        self.assertNotEqual(bodies[-1]['voter'], original)
        self.assertEqual(ratings.own_votes(), {ITEM: 1})

    def test_errors_leave_local_vote_unchanged(self):
        def denied(request, **kwargs):
            raise HTTPError(request.full_url, 429, 'Limited', {}, Response({'error': 'Daily voting limit reached.'}))

        self.assertEqual(ratings.vote(ITEM, True, self.offline), {'error': 'Invalid vote.'})
        self.assertFalse(ratings.voter_path().exists())
        self.assertEqual(ratings.vote(ITEM, 5, lambda *args, **kwargs: Response({})), {})
        self.assertEqual(ratings.vote(ITEM, 1, denied), {'error': 'Daily voting limit reached.'})
        self.assertEqual(ratings.vote(ITEM, 0, self.offline), {'error': 'Vote could not be confirmed. Try again.'})
        self.assertEqual(ratings.own_votes(), {ITEM: 5})

    def test_catalogue_provenance_and_nested_keys(self):
        self.assertTrue(ratings.valid_item(ITEM))
        self.assertFalse(ratings.valid_item('lockscreens/official/../tape'))
        self.assertFalse(ratings.valid_item('wallpapers/official/pack'))
        self.assertEqual(ratings.installed_channel('themes', {'kind': 'official', 'source': {'community': True}}), 'community')
        self.assertEqual(ratings.installed_channel('plugins', {'kind': 'third-party', 'ratingChannel': 'community'}), 'community')
        self.assertEqual(ratings.installed_channel('wallpapers', {'kind': 'official', 'source': {'url': 'fixture'}}), 'community')
        self.assertEqual(ratings.installed_channel('wallpapers', {'kind': 'builtin'}), '')
