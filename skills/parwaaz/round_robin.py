"""Create a single round-robin tournament; odd counts receive one bye each.

Usage: python3 skills/parwaaz/round_robin.py '{"players":["A","B","C","D"]}'
Inputs: one JSON object as illustrated above. Output: JSON result on stdout.
Failure: invalid/incomplete input raises ValueError in run(); CLI exits with error.
Network: none; Python standard library only. No files read or written.
Tests: python3 skills/parwaaz/round_robin.py --test
"""
import argparse
import json


def run(data):
    players = data.get('players')
    if not isinstance(players, list) or not 2 <= len(players) <= 100:
        raise ValueError('2 to 100 players required')
    if any(not isinstance(p, str) or not p.strip() for p in players):
        raise ValueError('nonblank player names required')
    ring = [p.strip() for p in players]
    if len(set(ring)) != len(ring):
        raise ValueError('duplicate players after trimming')
    if len(ring) % 2:
        ring.append(None)
    rounds = []
    for _ in range(len(ring) - 1):
        rounds.append([[ring[i], ring[-i - 1]] for i in range(len(ring) // 2) if ring[i] is not None and ring[-i - 1] is not None])
        ring = [ring[0], ring[-1]] + ring[1:-1]
    return rounds


def selftest():
    # Normal case.
    assert run({'players': ['A', 'B']}) == [[['A', 'B']]]
    # Messy/edge case.
    games = [tuple(sorted(g)) for r in run({'players': [' A ', 'B', 'C']}) for g in r]
    assert len(games) == 3 and len(set(games)) == 3
    # Adhura/invalid case: fail closed rather than invent missing input.
    try:
        run({'players': ['A']})
    except ValueError:
        pass
    else:
        raise AssertionError('invalid input accepted')
    print('round_robin: 3 tests PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('data', nargs='?')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        try:
            value = json.loads(args.data) if args.data is not None else None
            if not isinstance(value, dict):
                raise ValueError('JSON object required')
            print(json.dumps(run(value), allow_nan=False))
        except (ValueError, TypeError, OverflowError) as exc:
            parser.error(str(exc))
          
