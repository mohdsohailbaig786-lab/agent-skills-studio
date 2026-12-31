"""SHATRANJ: current-turn legal captures with actual captured squares.

Includes en passant and separate promotion choices. Not exchange analysis or
best-move scoring. Does not modify game or histories. API capture_inventory(g).
Run: python skills/vazir/shatranj/capture_inventory.py --test
"""
from copy import deepcopy
import sys
from vazir_shatranj import Chess, square, name


def capture_inventory(game):
    """Return detached rows sorted by coordinate move; legal moves only."""
    if not isinstance(game, Chess):
        raise ValueError('game must be Chess')
    rows = []
    for move in game.legal_moves():
        parts = move.split()
        sr, sc = square(parts[0])
        tr, tc = square(parts[1])
        piece = game.board[sr][sc]
        captured = game.board[tr][tc]
        ep = piece.lower() == 'p' and sc != tc and captured == '.'
        if ep:
            captured = game.board[sr][tc]
        if captured != '.':
            rows.append({'move': move, 'piece': piece, 'captured': captured,
                         'captured_square': name(sr if ep else tr, tc),
                         'en_passant': ep, 'promotion': parts[2] if len(parts) == 3 else None})
    return sorted(rows, key=lambda row: row['move'])


def selftest():
    g = Chess()
    assert capture_inventory(g) == []
    g.move('e2 e4'); g.move('d7 d5')
    before = deepcopy(g.__dict__)
    report = capture_inventory(g)
    assert [r['move'] for r in report] == ['e4 d5']
    assert report[0]['captured'] == 'p' and report[0]['captured_square'] == 'd5'
    report[0]['captured'] = '?'
    assert g.__dict__ == before and capture_inventory(g)[0]['captured'] == 'p'
    ep = Chess.from_fen('4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1')
    row = capture_inventory(ep)[0]
    assert row['en_passant'] and row['captured_square'] == 'd5'
    promotion = Chess.from_fen('1r2k3/P7/8/8/8/8/8/4K3 w - - 0 1')
    rows = capture_inventory(promotion)
    assert len(rows) == 4 and {r['promotion'] for r in rows} == set('qrbn')
    pinned = Chess.from_fen('4r1k1/8/8/8/8/8/3pR3/4K3 w - - 0 1')
    assert 'e2 d2' not in [r['move'] for r in capture_inventory(pinned)]
    try:
        capture_inventory(None)
    except ValueError:
        pass
    else:
        raise AssertionError('invalid game accepted')
    print('SHATRANJ capture_inventory selftest PASS')


if __name__ == '__main__':
    if sys.argv[1:] != ['--test']:
        raise SystemExit('Use --test; import capture_inventory for advisory API')
    selftest()
    
