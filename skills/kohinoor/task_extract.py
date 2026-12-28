"""Extract commitments explicitly marked COMMIT:; do not infer from prose.

Usage: python3 task_extract.py < input.json
       python3 task_extract.py --test
Input: JSON object; lines array; format COMMIT: task | owner=Name | due=YYYY-MM-DD.
Output: JSON on stdout; task rows with null for unspecified owner or due.
Failure: malformed JSON or incompatible field types exit nonzero.
Offline: Python standard library only; no network or file writes.
"""
import argparse
import json
import sys


def run(d):
    if not isinstance(d, dict):
        raise ValueError('expected a JSON object')
    tasks = []
    for line in d.get('lines', []):
        line = line.strip()
        if not line.startswith('COMMIT:'):
            continue
        title, *fields = line[7:].split('|')
        if not title.strip():
            continue
        task = dict(task=title.strip(), owner=None, due=None)
        for field in fields:
            key, _, value = field.partition('=')
            if key.strip() in ('owner','due') and value.strip():
                task[key.strip()] = value.strip()
        tasks.append(task)
    return tasks


def selftest():
    assert run({'lines':['COMMIT: Ship | owner=Ada | due=2026-12-30']})[0]['owner'] == 'Ada'
    assert run({'lines':['we could review it Friday', '  COMMIT: Review | due= ']}) == [dict(task='Review',owner=None,due=None)]
    assert run({'lines':['COMMIT: | owner=Ada']}) == []
    print('PASS (3 cases)')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        return 0
    try:
        print(json.dumps(run(json.load(sys.stdin)), ensure_ascii=True))
    except (ValueError, TypeError, AttributeError, KeyError) as exc:
        print(f'Invalid input: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
