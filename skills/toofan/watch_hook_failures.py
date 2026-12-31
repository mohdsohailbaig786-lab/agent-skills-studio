"""WATCH: audit consecutive hook failures in saved history order per root.
Usage: python3 skills/toofan/watch_hook_failures.py < history.json ; --test
Input: Watcher.history() list; each row {path,command:{returncode:int}|{error:str}|null}.
Nonzero returncode or nonempty error is failure; zero is recorded success.
Missing/null command is unrecorded, NOT success or proof no hook was configured.
Unknown closes a run conservatively. Per-root input order, no timestamp sorting.
Returns one-based positions and failure runs, no command strings/output.
No hook retries, filesystem access, commands, mutation or delivery guarantee.
History can be truncated; counts cover supplied observations only.
"""
import copy
import json
import sys


def analyze(data):
    if not isinstance(data, list) or len(data) > 10000:
        raise ValueError('history list of at most 10000 required')
    roots = {}
    active = {}
    for pos, row in enumerate(data, 1):
        if not isinstance(row, dict) or not isinstance(row.get('path'), str) or not row['path'].strip():
            raise ValueError('history object with nonblank root path required')
        root = row['path']
        group = roots.setdefault(root, {'root':root, 'success_positions':[],
            'failure_positions':[], 'unrecorded_positions':[], 'failure_runs':[]})
        cmd = row.get('command')
        if cmd is None:
            kind = 'unrecorded'
        elif not isinstance(cmd, dict):
            raise ValueError('command must be object or null')
        elif set(cmd) == {'returncode'} and type(cmd['returncode']) is int:
            kind = 'success' if cmd['returncode'] == 0 else 'failure'
        elif set(cmd) == {'error'} and isinstance(cmd['error'], str) and cmd['error'].strip():
            kind = 'failure'
        else:
            raise ValueError('ambiguous or invalid recorded command result')
        group[kind + '_positions'].append(pos)
        if kind == 'failure':
            if root not in active:
                active[root] = []
                group['failure_runs'].append(active[root])
            active[root].append(pos)
        else:
            active.pop(root, None)
    for root, group in roots.items():
        group['trailing_failure_count'] = len(active.get(root, []))
        group['longest_failure_run'] = max(map(len, group['failure_runs']), default=0)
    return {'roots':list(roots.values()), 'total_rows':len(data)}


def selftest():
    data = [{'path':'/a','command':{'returncode':1}},
            {'path':'/b','command':{'returncode':0}},
            {'path':'/a','command':{'error':'TimeoutExpired'}},
            {'path':'/a','command':None},
            {'path':'/a','command':{'returncode':-9}},
            {'path':'/a','command':{'returncode':0}},
            {'path':'/a','command':{'error':'OSError'}}]
    before = copy.deepcopy(data)
    a, b = analyze(data)['roots']
    assert a['failure_runs'] == [[1,3],[5],[7]]
    assert a['longest_failure_run'] == 2 and a['trailing_failure_count'] == 1
    assert a['unrecorded_positions'] == [4] and a['success_positions'] == [6]
    assert b['failure_runs'] == [] and data == before
    assert analyze([]) == {'roots':[], 'total_rows':0}
    assert analyze([{'path':'x'}])['roots'][0]['unrecorded_positions'] == [1]
    for bad in ({}, [None], [{'path':''}], [{'path':'x','command':True}],
                [{'path':'x','command':{'returncode':True}}],
                [{'path':'x','command':{'error':''}}],
                [{'path':'x','command':{'returncode':0,'error':'oops'}}],
                [{'path':'x','command':{}}], [{}]*10001):
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid history accepted')


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    if parser.parse_args().test:
        selftest()
        print('PASS: ' + __file__.rsplit('/', 1)[-1])
        return
    try:
        raw = sys.stdin.read(2000001)
        if len(raw) > 2000000:
            raise ValueError('input exceeds 2000000 characters')
        print(json.dumps(analyze(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.exit(2, 'Invalid input: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
