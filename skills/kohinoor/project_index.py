"""Index supplied source paths and cross-reference open tasks without reading files.

Usage: python3 project_index.py < input.json
       python3 project_index.py --test
Input: JSON object; sources objects with path and optional category; tasks objects with id, path and status.
Output: JSON on stdout; category index and unresolved tasks.
Failure: malformed JSON or incompatible field types exit nonzero.
Offline: Python standard library only; no network or file writes.
"""
import argparse
import json
import sys


def run(d):
    if not isinstance(d, dict):
        raise ValueError('expected a JSON object')
    index, paths = {}, {}
    for record in d.get('sources', []):
        path = record.get('path','').strip()
        if path and path not in paths:
            entry = dict(path=path, open_tasks=[])
            index.setdefault(record.get('category') or 'uncategorized', []).append(entry)
            paths[path] = entry
    unresolved = []
    for task in d.get('tasks', []):
        if task.get('status') != 'open':
            continue
        path = task.get('path','').strip()
        if path not in paths or not task.get('id'):
            unresolved.append(task)
        elif task['id'] not in paths[path]['open_tasks']:
            paths[path]['open_tasks'].append(task['id'])
    return dict(index=index, unresolved=unresolved)


def selftest():
    s = dict(path='plan.md',category='docs')
    t = dict(id='a',path='plan.md',status='open')
    assert run(dict(sources=[s],tasks=[t]))['index']['docs'][0]['open_tasks'] == ['a']
    assert len(run(dict(sources=[s,s],tasks=[t,t]))['index']['docs']) == 1
    assert run(dict(tasks=[t]))['unresolved'] == [t]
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
