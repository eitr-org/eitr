"""Serialize local records and in-progress games through the Games window queue."""
import fcntl
import json
import sys

from eitr_paths import GAMES, state
from eitr_rule_storage import atomic_write

OUTCOMES = ('won', 'lost', 'draw', 'white', 'black')


def read(path):
    try:
        data = json.loads(path.read_text())
    except (ValueError, OSError):
        return {}
    if not isinstance(data, dict):
        return {}
    records = {}
    for game in GAMES:
        for level in range(4):
            key = f'{game}-{level}'
            entry = data.get(key)
            if isinstance(entry, dict):
                records[key] = {field: value for field, value in entry.items()
                                if field in (*OUTCOMES, 'best', 'high') and type(value) is int and value >= 0}
    return records


def scores(args):
    path = state('eitr/games.json')
    if not args:
        return read(path)
    game, level, result, elapsed, *extra = args
    points = int(extra[0]) if extra else 0
    if len(extra) > 1 or points < 0:
        raise ValueError("Invalid score")
    if game not in GAMES or level not in ('0', '1', '2', '3') or result not in OUTCOMES or int(elapsed) < 0:
        raise ValueError('Invalid game result')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read(path)
        entry = data.setdefault(f'{game}-{level}', {})
        entry[result] = entry.get(result, 0) + 1
        if game in ('snake', 'blocks'):
            entry['high'] = max(points, entry.get('high', 0))
        elif result in ('won', 'white', 'black'):
            entry['best'] = min(int(elapsed), entry.get('best', int(elapsed)))
        atomic_write(path, json.dumps(data, sort_keys=True) + '\n')
        return data


if __name__ == '__main__':
    import saves

    args = sys.argv[1:]
    if args == ['load']:
        print(json.dumps({'records': scores([]), 'games': saves.load()}))
    elif args[:1] == ['save']:
        saves.save(args[1], json.loads(sys.stdin.buffer.read(saves.LIMIT + 1)))
    else:
        print(json.dumps(scores(args)))
