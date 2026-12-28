"""Transpose an explicit rectangular JSON table for alternate organization views. Reject ragged rows; no header inference.

Usage: echo '{"rows":[["name","state"],["memo","open"]]}' | python3 skills/kohinoor/matrix_transpose.py
Test: python3 skills/kohinoor/matrix_transpose.py --test
Input: one JSON object on stdin as illustrated above. Output: JSON on stdout.
Failure: invalid/incomplete input prints an error to stderr and exits 2.
Offline, standard library only; no network, keys, file writes or import side effects.
Supplied values are not independently verified; input is never mutated.
"""
import json
import sys


def run(data):
    if not isinstance(data, dict):
        raise ValueError('input must be an object')
    rows = data.get('rows')
    if not isinstance(rows, list) or any(not isinstance(r, list) for r in rows):
        raise ValueError('rows must be a list of lists')
    if not rows:
        return []
    if any(len(r) != len(rows[0]) for r in rows):
        raise ValueError('ragged table')
    return [list(column) for column in zip(*rows)]


def selftest():
    # Normal input
    assert run({'rows': [[1, 2], [3, 4]]}) == [[1, 3], [2, 4]]
    # Messy input: preserve literal values, do not silently infer meaning.
    assert run({'rows': [[None, ''], [{}, False]]}) == [[None, {}], ['', False]]
    # Incomplete or invalid input
    for invalid in [{}, {'rows': [[1], []]}, None]:
        try:
            run(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('matrix_transpose: PASS (normal, messy, incomplete)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if sys.argv[1:]:
                raise ValueError('use stdin JSON or --test')
            print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=False, allow_nan=False))
        except (ValueError, TypeError, OverflowError, RecursionError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
