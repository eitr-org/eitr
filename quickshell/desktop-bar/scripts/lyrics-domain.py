"""Song lyrics from LRCLIB (lrclib.net), used by the Media panel in every layout, Drop
and the bar's lyric line once the owner turns on online lyrics. The title, artist, album
and length of the playing song are sent; nothing else. Answers are kept in memory for
the session."""
from collections import OrderedDict
import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

API = 'https://lrclib.net/api/'
AGENT = 'Eitr desktop (https://github.com/eitr-org/eitr)'
REMEMBERED = 200


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, url):
        return None


def open_http(request, *, timeout):
    return urllib.request.build_opener(NoRedirect()).open(request, timeout=timeout)


class LyricsDomain:
    def __init__(self, opener=None):
        self.open = opener or open_http
        self.lock = threading.Lock()
        self.remembered = OrderedDict()
        self.cooldown = 0

    def http(self, path, params, deadline):
        now = time.monotonic()
        remaining = deadline - now
        with self.lock:
            cooldown = self.cooldown
        if remaining <= 0 or now < cooldown:
            raise TimeoutError('lyrics-unavailable')
        request = urllib.request.Request(API + path + '?' + urllib.parse.urlencode(params), headers={'User-Agent': AGENT})
        try:
            with self.open(request, timeout=min(8, remaining)) as response:
                payload = response.read(524289)
        except urllib.error.HTTPError as error:
            try:
                if error.code == 404:
                    return None
                if error.code == 429:
                    with self.lock:
                        self.cooldown = time.monotonic() + 60
                raise
            finally:
                error.close()
        if len(payload) > 524288:
            raise ValueError('oversize-response')
        return json.loads(payload)

    def track(self, title, artist='', album='', duration=0, deadline=None):
        """{'synced': LRC text, 'plain': text} for the song, both empty when none is known,
        or {'error': ...} when LRCLIB could not be asked."""
        key = json.dumps([title.casefold(), artist.casefold(), round(duration)])
        with self.lock:
            if key in self.remembered:
                self.remembered.move_to_end(key)
                return self.remembered[key]
        deadline = deadline or time.monotonic() + 15
        try:
            found = None
            if artist and duration:
                params = dict(track_name=title, artist_name=artist, duration=round(duration))
                if album:
                    params['album_name'] = album
                found = self.http('get', params, deadline)
            if not found:
                results = self.http('search', dict(track_name=title, artist_name=artist) if artist else dict(q=title), deadline) or []
                candidates = [entry for entry in results if isinstance(entry, dict) and (entry.get('syncedLyrics') or entry.get('plainLyrics'))]
                if duration:
                    candidates = [entry for entry in candidates if abs(float(entry.get('duration') or 0) - duration) <= 5]
                    candidates.sort(key=lambda entry: (not entry.get('syncedLyrics'), abs(float(entry.get('duration') or 0) - duration)))
                found = candidates[0] if candidates else None
        except (OSError, ValueError, TimeoutError):
            return dict(synced='', plain='', error='unavailable')
        result = dict(synced=str((found or {}).get('syncedLyrics') or ''), plain=str((found or {}).get('plainLyrics') or ''))
        with self.lock:
            self.remembered[key] = result
            self.remembered.move_to_end(key)
            if len(self.remembered) > REMEMBERED:
                self.remembered.popitem(last=False)
        return result
