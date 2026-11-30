"""Store rating snapshots and private, machine-local voting state."""
from datetime import datetime
import fcntl
import hashlib
from hmac import compare_digest
from http.client import HTTPException
import json
import os
import re
import secrets
import stat
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from eitr_i18n import tr
from eitr_paths import cache, state
from eitr_plugin_manifest import unique_object
from eitr_store_previews import publish_json

BASE = 'https://download.eitr.info/store/'
LIMIT = 768 * 1024
CHANNELS = {'themes': {'official', 'community'}, 'plugins': {'official', 'community'},
            'lockscreens': {'official'}, 'wallpapers': {'community'}}
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
VOTER = re.compile(rb'[a-f0-9]{64}')
STAMP = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}Z')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, url):
        return None


def open_http(request, *, timeout):
    return build_opener(NoRedirect()).open(request, timeout=timeout)


def valid_item(value):
    if not isinstance(value, str) or len(value) > 160:
        return False
    parts = value.split('/')
    if len(parts) not in (3, 4):
        return False
    kind, channel, *identifiers = parts
    return (channel in CHANNELS.get(kind, ()) and (kind == 'lockscreens' or len(identifiers) == 1)
            and all(len(identifier) <= 64 and SLUG.fullmatch(identifier) for identifier in identifiers))


def installed_channel(kind, item):
    source = item.get('source') or {}
    if kind == 'wallpapers':
        return 'community' if source else ''
    if source.get('community') or item.get('ratingChannel') == 'community':
        return 'community'
    if item.get('kind') == 'community':
        return 'community'
    return 'official' if item.get('kind') in {'official', 'builtin'} else ''


def validate_snapshot(value):
    if (not isinstance(value, dict) or set(value) != {'version', 'generated', 'items'}
            or type(value['version']) is not int or value['version'] != 1
            or not isinstance(value['generated'], str) or not STAMP.fullmatch(value['generated'])
            or not isinstance(value['items'], dict) or len(value['items']) > 5105):
        raise ValueError('Invalid ratings snapshot')
    datetime.fromisoformat(value['generated'].replace('Z', '+00:00'))
    for item, row in value['items'].items():
        if not valid_item(item) or not isinstance(row, dict):
            raise ValueError('Invalid ratings item')
        count = row.get('count')
        if type(count) is not int or not 1 <= count <= 2**53 - 1:
            raise ValueError('Invalid ratings count')
        if set(row) != ({'count'} if count < 3 else {'count', 'average'}):
            raise ValueError('Invalid ratings fields')
        if count >= 3 and (type(row['average']) not in (int, float)
                           or not 1 <= row['average'] <= 5 or round(row['average'], 1) != row['average']):
            raise ValueError('Invalid ratings average')
    return value


def read_json(stream, limit=LIMIT):
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Ratings data exceeds size limit')
    try:
        return json.loads(data.decode('utf-8'), object_pairs_hook=unique_object)
    except RecursionError as error:
        raise ValueError('Ratings data is nested too deeply') from error


def refresh_snapshot(opener, *, cached_only=False):
    target = cache('eitr/store-ratings.json')
    try:
        # Reopening the Store repeatedly can reuse a recently fetched public snapshot.
        if cached_only or time.time() - target.stat().st_mtime < 300:
            with target.open('rb') as stream:
                return validate_snapshot(read_json(stream))['items']
    except (OSError, HTTPException, ValueError):
        pass
    if cached_only:
        return {}
    try:
        with opener(Request(BASE + 'ratings.json'), timeout=5) as response:
            snapshot = validate_snapshot(read_json(response))
        try:
            publish_json(target, snapshot)
        except OSError:
            pass
        return snapshot['items']
    except (OSError, HTTPException, ValueError):
        try:
            with target.open('rb') as stream:
                return validate_snapshot(read_json(stream))['items']
        except (OSError, HTTPException, ValueError):
            return {}


def voter_path():
    return state('eitr/store-voter-id')


def read_voter():
    with os.fdopen(os.open(voter_path(), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        mode = os.fstat(stream.fileno()).st_mode
        value = stream.read(65) if stat.S_ISREG(mode) and stat.S_IMODE(mode) == 0o600 else b''
        if not VOTER.fullmatch(value):
            raise ValueError('Invalid local voter identity')
        return value


def create_voter():
    identity = secrets.token_hex(32).encode('ascii')
    with tempfile.NamedTemporaryFile(dir=voter_path().parent) as stream:
        stream.write(identity)
        stream.flush()
        os.fsync(stream.fileno())
        try:
            os.link(stream.name, voter_path())
        except FileExistsError:
            pass
    return read_voter()


def own_votes(identity=None):
    try:
        identity = identity or read_voter()
        with state('eitr/store-votes.json').open('rb') as stream:
            value = read_json(stream)
        signature = value.get('identity') if isinstance(value, dict) else None
        if (isinstance(signature, str) and signature.isascii()
                and compare_digest(signature, hashlib.sha256(identity).hexdigest())
                and isinstance(value.get('votes'), dict)):
            return {item: stars for item, stars in value['votes'].items()
                    if valid_item(item) and type(stars) is int and 1 <= stars <= 5}
    except (OSError, HTTPException, ValueError):
        pass
    return {}


def snapshot(opener=open_http, *, after=''):
    ratings, votes = refresh_snapshot(opener, cached_only=bool(after)), own_votes()
    keys = sorted(item for item in ratings.keys() | votes.keys() if item > after)
    page = keys[:300]
    return {'ratings': {item: ratings[item] for item in page if item in ratings},
            'votes': {item: votes[item] for item in page if item in votes},
            'next': page[-1] if len(keys) > len(page) else ''}


def send_vote(item, stars, identity, opener):
    request = Request(BASE + 'vote', headers={'Content-Type': 'application/json'}, method='POST',
                      data=json.dumps(dict(item=item, stars=stars, voter=identity.decode('ascii'))).encode('utf-8'))
    try:
        with opener(request, timeout=5) as response:
            if response.status == 200 and read_json(response, 512) == {}:
                return ''
    except HTTPError as error:
        try:
            with error:
                value = read_json(error, 512)
            message = value.get('error') if isinstance(value, dict) else None
            if isinstance(message, str) and 0 < len(message) <= 200 and message.isprintable():
                return message
        except (OSError, HTTPException, ValueError):
            pass
    except (OSError, HTTPException, ValueError):
        pass
    return tr('Vote could not be confirmed. Try again.')


def vote(item, stars, opener=open_http):
    if not valid_item(item) or type(stars) is not int or not 0 <= stars <= 5:
        return {'error': tr('Invalid vote.')}
    try:
        folder = voter_path().parent
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        with os.fdopen(os.open(folder / 'store-vote.lock', os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600), 'wb') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return {'error': tr('A vote is already being saved.')}
            try:
                identity = read_voter()
            except FileNotFoundError:
                if not stars:
                    return {}
                identity = create_voter()
            error = send_vote(item, stars, identity, opener)
            if error:
                return {'error': error}
            votes = own_votes(identity)
            if stars:
                votes[item] = stars
            else:
                votes.pop(item, None)
            publish_json(state('eitr/store-votes.json'), dict(identity=hashlib.sha256(identity).hexdigest(), votes=votes))
            return {}
    except (OSError, HTTPException, ValueError):
        return {'error': tr('Could not save local voting data.')}
