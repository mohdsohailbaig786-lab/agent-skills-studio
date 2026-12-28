"""Summarize consecutive identical string labels as start/count runs without losing sequence position. This is not global deduplication or semantic similarity.

Usage: echo '{"labels":["open","open","closed"]}' | python3 skills/kohinoor/adjacent_runs.py
Test: python3 skills/kohinoor/adjacent_runs.py --test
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
    labels = data.get('labels')
    if not isinstance(labels, list) or any(not isinstance(v, str) for v in labels):
        raise ValueError('labels must be a list of strings')
    result = []
    for index, label in enumerate(labels):
        if result and result[-1]['label'] == label:
            result[-1]['count'] += 1
        else:
            result.append({'label': label, 'start': index, 'count': 1})
    return result


def selftest():
    # Normal input
    assert run({'labels': ['a', 'a', 'b']}) == [{'label': 'a', 'start': 0, 'count': 2}, {'label': 'b', 'start': 2, 'count': 1}]
    # Messy input: preserve literal values, do not silently infer meaning.
    assert len(run({'labels': ['', ' ', '', '']})) == 3
    # Incomplete or invalid input
    for invalid in [{}, {'labels': ['a', None]}, None]:
        try:
            run(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('adjacent_runs: PASS (normal, messy, incomplete)')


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
