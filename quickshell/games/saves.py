"""One bounded, versioned snapshot per game. A null snapshot remembers the rules."""
import hashlib
import json
import re

from eitr_paths import GAMES, state
from eitr_rule_storage import atomic_write

LIMIT = 512 * 1024
DUELS = {'chess', 'dama', 'go', 'four', 'reversi'}


def integer(value, low=0, high=2**31 - 1):
    return type(value) is int and low <= value <= high


def array(values, size, low, high):
    return (isinstance(values, list) and len(values) == size
            and all(integer(value, low, high) for value in values))


def valid_solution(moves):
    return isinstance(moves, list) and len(moves) <= 220 and all(
        integer(move['from'], 0, 12) and integer(move['to'], 0, 12)
        and (move['from'] == 7 or integer(move['index'], 0, 51)) for move in moves)


def valid_board(game, board, settings, level):
    if board['result'] != '':
        return False
    if game == 'mines':
        cols, rows, mines = [(9, 9, 10), (16, 16, 40), (30, 16, 99), (30, 20, 145)][level]
        size = cols * rows
        return ((board['cols'], board['rows'], board['mines']) == (cols, rows, mines)
                and array(board['cells'], size, -1, 8) and type(board['ready']) is bool
                and board['cells'].count(-1) == (mines if board['ready'] else 0)
                and all(isinstance(board[key], list) and len(board[key]) == size
                        and all(type(flag) is bool for flag in board[key]) for key in ('open', 'marked'))
                and board['flags'] == sum(board['marked'])
                and board['remaining'] == size - mines - sum(board['open']) > 0)
    if game == 'solitaire':
        piles = board['piles']
        return (isinstance(piles, list) and len(piles) == 13 and all(isinstance(pile, list) for pile in piles)
                and sorted(card for pile in piles for card in pile) == list(range(52))
                and array(board['hidden'], 7, 0, 6) and board['draw'] == (3 if level else 1)
                and board['passes'] == [0, 0, 3, 1][level] and integer(board['pass'], 1)
                and integer(board['moves']) and any(piles[:9]))
    if game == 'snake':
        body = board['body']
        return (board['width'] == 24 and board['height'] == 20 and type(board['wrap']) is bool
                and integer(board['interval'], 55, 200) and integer(board['score'])
                and 4 <= len(body) <= 480 and array(body, len(body), 0, 479)
                and len(set(body)) == len(body) and integer(board['food'], 0, 479)
                and len(board['walls']) <= 32 and array(board['walls'], len(board['walls']), 0, 479)
                and len(board['pending']) <= 2
                and all(step in (-24, -1, 1, 24) for step in [board['direction']] + board['pending']))
    cells = board['board']
    if game == 'blocks':
        piece = board['active']
        return (array(cells, 200, 0, 7) and integer(piece['kind'], 0, 6)
                and integer(piece['rotation'], 0, 3) and integer(piece['x'], -3, 9)
                and integer(piece['y'], -5, 19) and integer(board['interval'], 65, 850)
                and integer(board['hold'], -1, 6) and type(board['held']) is bool
                and 4 <= len(board['queue']) <= 11 and array(board['queue'], len(board['queue']), 0, 6)
                and integer(board['score']) and integer(board['lines']))
    if game == 'sudoku':
        return (array(cells, 81, 0, 9) and array(board['givens'], 81, 0, 9)
                and array(board['answer'], 81, 1, 9) and array(board['notes'], 81, 0, 1022)
                and integer(board['hints'], 0, 6) and cells != board['answer'])
    if game == 'mahjong':
        size = [144, 72, 40][settings['kind']]
        return (array(cells, size, -1, 35) and board['left'] == size - cells.count(-1) > 0
                and integer(board['shuffles'], 0, 5) and isinstance(board['path'], list)
                and len(board['path']) <= size // 2
                and all(array(pair, 2, 0, size - 1) for pair in board['path']))
    if board['turn'] not in (-1, 1) or not isinstance(board['last'], list):
        return False
    if game == 'backgammon':
        return (array(cells, 26, -15, 15) and cells[24] >= 0 >= cells[25]
                and all(1 <= sum(max(0, side * count) for count in cells) <= 15 for side in (-1, 1))
                and len(board['dice']) <= 4 and array(board['dice'], len(board['dice']), 1, 6)
                and (len(board['dice']) <= 2 or len(set(board['dice'])) == 1)
                and board['cube'] == settings['cube'] and board['value'] in (1, 2, 4, 8, 16, 32, 64)
                and all(integer(board[key], -1, 1) for key in ('owner', 'offer', 'passed')))
    if game == 'go':
        size = settings['sizeChoice']
        return (board['size'] == size and array(cells, size * size, -1, 1)
                and board['chinese'] == settings['chinese'] and board['komi'] in (0.5, 6.5, 7.5)
                and array(board['captured'], 2, 0, LIMIT) and integer(board['passes'], 0, 2)
                and type(board['review']) is bool and isinstance(board['previous'], str)
                and all(array(board[key], len(board[key]), 0, size * size - 1) for key in ('setup', 'dead'))
                and isinstance(board['line'], list) and len(board['line']) <= 4096
                and all(re.fullmatch(r'play (white|black) (pass|[A-HJ-T][1-9][0-9]?)', move)
                        for move in board['line']))
    if game == 'four':
        return array(cells, 42, -1, 1) and board['count'] == 42 - cells.count(0) < 42
    moves = board['moves']
    if not isinstance(moves, list) or not moves:
        return False
    if game == 'reversi':
        return (array(cells, 64, -1, 1) and board['white'] == cells.count(1) and board['black'] == cells.count(-1)
                and all(integer(move['pos'], 0, 63) and array(move['taken'], len(move['taken']), 0, 63)
                        for move in moves))
    if not isinstance(board['keys'], list) or not all(isinstance(key, str) for key in board['keys']):
        return False
    if game == 'dama':
        return (array(cells, 64, -2, 2) and board['english'] == settings['english']
                and all(integer(board[key]) for key in ('count', 'quiet', 'limit'))
                and all(2 <= len(move['path']) <= 13 and array(move['path'], len(move['path']), 0, 63)
                        and array(move['taken'], len(move['taken']), 0, 63) for move in moves))
    return (isinstance(cells, list) and len(cells) == 64 and cells.count('k') == cells.count('K') == 1
            and all(len(piece) == 1 and piece in '.pbnrqkPBNRQK' for piece in cells)
            and isinstance(board['rights'], str) and integer(board['ep'], -1, 63)
            and integer(board['quiet']) and integer(board['number']) and isinstance(board['captured'], list)
            and all(piece in 'pbnrqPBNRQ' for piece in board['captured'])
            and isinstance(board['line'], list)
            and all(re.fullmatch(r'[a-h][1-8][a-h][1-8][qrbn]?', move) for move in board['line'])
            and all(integer(move['from'], 0, 63) and integer(move['to'], 0, 63)
                    and move['promote'] in ('', 'q', 'r', 'b', 'n') for move in moves))


def valid(game, snapshot):
    if snapshot is None:
        return True
    level, history, settings = snapshot['level'], snapshot['history'], snapshot['settings']
    if not (integer(level, 0, 3) and integer(snapshot['elapsed'], 0, 2**53 - 1)
            and type(snapshot['progress']) is bool and isinstance(history, list) and len(history) <= 24):
        return False
    expected = {'computer', 'human', 'english', 'flipped'} if game in DUELS else set()
    expected |= {'go': {'sizeChoice', 'chinese'}, 'mahjong': {'kind'}, 'backgammon': {'cube'},
                 'sudoku': {'pencil'}}.get(game, set())
    options = {'human': (-1, 1), 'sizeChoice': (9, 13, 19), 'kind': (0, 1, 2)}
    if not isinstance(settings, dict) or set(settings) != expected:
        return False
    for key, value in settings.items():
        if key in options:
            if type(value) is not int or value not in options[key]:
                return False
        elif type(value) is not bool:
            return False
    if game == 'solitaire':
        if not valid_solution(snapshot['solution']) or not all(valid_solution(item['solution']) for item in history):
            return False
        history = [item['boardState'] for item in history]
    return all(valid_board(game, board, settings, level) for board in [snapshot['state'], *history])


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def save(game, snapshot):
    if game not in GAMES or not valid(game, snapshot):
        raise ValueError('Invalid game snapshot')
    data = {'version': 1, 'game': game, 'snapshot': snapshot}
    contents = json.dumps(dict(data, checksum=digest(data)), separators=(',', ':'))
    if len(contents) > LIMIT:
        raise ValueError('Oversized game snapshot')
    atomic_write(state(f'eitr/games/{game}.json'), contents)


def load():
    snapshots = {}
    for game in GAMES:
        try:
            path = state(f'eitr/games/{game}.json')
            if not path.is_file() or path.stat().st_size > LIMIT:
                continue
            with path.open('rb') as source:
                raw = source.read(LIMIT + 1)
            if len(raw) > LIMIT:
                continue
            data = json.loads(raw)
            if (data.pop('checksum') == digest(data) and data['version'] == 1
                    and data['game'] == game and valid(game, data['snapshot'])):
                snapshots[game] = data['snapshot']
        except (ValueError, OSError, TypeError, KeyError, IndexError, RecursionError, AttributeError):
            continue
    return snapshots
