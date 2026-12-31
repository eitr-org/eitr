from email.message import Message
import importlib.util
import io
import json
from pathlib import Path
import threading
import unittest
from unittest.mock import patch
import urllib.error
import urllib.parse
import urllib.request
import urllib.response

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'lyrics-domain.py'


def load():
    specification = importlib.util.spec_from_file_location('lyrics_domain', SCRIPT)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *details):
        return False


class LyricsDomainTests(unittest.TestCase):
    def setUp(self):
        self.module = load()
        self.calls = []

    def domain(self, answers):
        def opener(request, timeout):
            url = urllib.parse.urlparse(request.full_url)
            self.calls.append((url.path.rsplit('/', 1)[-1], dict(urllib.parse.parse_qsl(url.query)), request.get_header('User-agent')))
            answer = answers[url.path.rsplit('/', 1)[-1]]
            if isinstance(answer, int):
                raise urllib.error.HTTPError(request.full_url, answer, 'error', {}, None)
            return Response(json.dumps(answer).encode())
        return self.module.LyricsDomain(opener)

    def test_exact_match_sends_only_the_song_and_is_remembered(self):
        domain = self.domain(dict(get=dict(syncedLyrics='[00:01.00] Hello', plainLyrics='Hello')))
        first = domain.track('Song', 'Artist', 'Album', 200.4)
        second = domain.track('song', 'artist', 'Album', 200)
        self.assertEqual(first, dict(synced='[00:01.00] Hello', plain='Hello'))
        self.assertEqual(second, first)
        self.assertEqual(len(self.calls), 1, 'the second ask is answered from memory')
        endpoint, params, agent = self.calls[0]
        self.assertEqual(endpoint, 'get')
        self.assertEqual(params, dict(track_name='Song', artist_name='Artist', album_name='Album', duration='200'))
        self.assertIn('Eitr', agent)

    def test_search_fallback_prefers_synced_lyrics_of_the_closest_length(self):
        domain = self.domain(dict(get=404, search=[
            dict(duration=320, syncedLyrics='[00:01.00] far'),
            dict(duration=201, plainLyrics='close plain'),
            dict(duration=199, syncedLyrics='[00:01.00] close synced'),
        ]))
        self.assertEqual(domain.track('Song', 'Artist', duration=200)['synced'], '[00:01.00] close synced')

    def test_search_filters_duration_before_ranking_synced_over_plain(self):
        domain = self.domain(dict(get=404, search=[
            dict(duration=220, syncedLyrics='[00:01.00] wrong length synced'),
            dict(duration=180, plainLyrics='exact length plain'),
        ]))
        self.assertEqual(domain.track('Song', 'Artist', duration=180), dict(synced='', plain='exact length plain'))

    def test_nothing_close_enough_is_no_lyrics(self):
        domain = self.domain(dict(get=404, search=[dict(duration=400, syncedLyrics='[00:01.00] other')]))
        self.assertEqual(domain.track('Song', 'Artist', duration=200), dict(synced='', plain=''))

    def test_rate_limit_is_unavailable_and_pauses_further_asks(self):
        domain = self.domain(dict(get=429))
        self.assertEqual(domain.track('Song', 'Artist', duration=200)['error'], 'unavailable')
        self.assertEqual(domain.track('Other', 'Artist', duration=180)['error'], 'unavailable')
        self.assertEqual(len(self.calls), 1, 'no request during the cooldown')

    def test_default_opener_refuses_redirects(self):
        seen = []

        def fake_https_open(handler, request):
            seen.append(request.full_url)
            headers = Message()
            headers['Location'] = 'https://evil.example/api/get'
            response = urllib.response.addinfourl(io.BytesIO(b''), headers, request.full_url, 302)
            response.msg = 'Found'
            return response

        domain = self.module.LyricsDomain()
        self.assertIs(domain.open, self.module.open_http)
        with patch.object(urllib.request.HTTPSHandler, 'https_open', fake_https_open):
            result = domain.track('Song', 'Artist', duration=200)
        self.assertEqual(result['error'], 'unavailable')
        self.assertEqual(len(seen), 1, 'redirect must not be followed')
        self.assertTrue(seen[0].startswith(self.module.API))

    def test_lock_is_not_held_during_http_requests(self):
        entered = threading.Event()
        release = threading.Event()
        lock_state = []

        def opener(request, timeout):
            lock_state.append(domain.lock.locked())
            if 'Slow' in request.full_url:
                entered.set()
                release.wait(timeout=5)
            return Response(json.dumps(dict(syncedLyrics='[00:01.00] Line', plainLyrics='Line')).encode())

        domain = self.module.LyricsDomain(opener)
        cached = domain.track('Cached', 'Artist', duration=180)
        results = {}

        def fetch_slow():
            results['slow'] = domain.track('Slow', 'Artist', duration=200)

        worker = threading.Thread(target=fetch_slow)
        worker.start()
        self.assertTrue(entered.wait(timeout=5), 'slow HTTP request did not start')
        try:
            self.assertEqual(domain.track('Cached', 'Artist', duration=180), cached)
        finally:
            release.set()
            worker.join(timeout=5)
        self.assertEqual(lock_state, [False, False], 'self.lock must not be held during HTTP')
        self.assertEqual(results['slow']['synced'], '[00:01.00] Line')

    def test_consent_string_and_docs_mention_length_and_all_lyric_surfaces(self):
        root = Path(__file__).resolve().parents[3]
        consent = 'Find lyrics on LRCLIB? The title, artist, album and length of each song you play are sent to lrclib.net.'
        media_page = (root / 'quickshell/desktop-bar/media/MediaPage.qml').read_text()
        self.assertIn(consent, media_page)
        for locale in ('en', 'de', 'es', 'fr', 'ja', 'ko', 'pt_BR', 'zh_CN'):
            catalog = json.loads((root / 'i18n/catalogs' / locale / 'qml.json').read_text())
            self.assertTrue(catalog.get(consent), locale)
            self.assertNotIn('Find lyrics on LRCLIB? The title, artist and album of each song you play are sent to lrclib.net.', catalog)
        handbook = (root / 'quickshell/desktop-bar/handbook/content/desktop-bar.md').read_text()
        self.assertIn("the Media panel in every layout, Drop and the bar's lyric line", handbook)
        readme = (root / 'quickshell/desktop-bar/README.md').read_text()
        self.assertIn('media/MediaPage.qml', readme)
        self.assertIn('media/MediaCard.qml', readme)
        self.assertIn('Media width', readme)


if __name__ == '__main__':
    unittest.main()
