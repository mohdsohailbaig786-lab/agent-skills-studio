"""SPEED: deterministic advisory LPT sharding of successful benchmark rows.

API benchmark_shards(rows, workers=2). Uses observed wall seconds, not CPU
estimates; assumes independent jobs, offers no optimality or runtime guarantee.
Does not run tests, write files, or alter profiler state. Failed samples rejected.
Run: python skills/vazir/speed/benchmark_shards.py --test
"""
from copy import deepcopy
import math
import sys
from vazir_speed import compare_runs


def benchmark_shards(rows, workers=2):
    """Place longest jobs first on the lightest lane; stable name/index ties."""
    if isinstance(workers, bool) or not isinstance(workers, int) or not 1 <= workers <= 64:
        raise ValueError('workers must be an integer from 1 to 64')
    compare_runs(rows, [])
    if any(row['status'] != 'PASS' for row in rows):
        raise ValueError('only PASS timing samples can be scheduled')
    lanes = [{'worker': i, 'modules': [], 'seconds': 0.0} for i in range(workers)]
    for row in sorted(rows, key=lambda r: (-r['seconds'], r['module'])):
        lane = min(lanes, key=lambda x: (x['seconds'], len(x['modules']), x['worker']))
        lane['modules'].append(row['module'])
        try:
            lane['seconds'] = math.fsum((lane['seconds'], row['seconds']))
        except OverflowError as exc:
            raise ValueError('shard elapsed time is too large') from exc
    return {'workers': lanes, 'estimated_seconds': max(l['seconds'] for l in lanes)}


def selftest():
    rows = [{'module': name, 'seconds': seconds, 'status': 'PASS'}
            for name, seconds in [('a', 4), ('b', 3), ('c', 2), ('d', 1)]]
    before = deepcopy(rows)
    report = benchmark_shards(rows)
    assert [l['modules'] for l in report['workers']] == [['a', 'd'], ['b', 'c']]
    assert report['estimated_seconds'] == 5
    report['workers'][0]['modules'].clear()
    assert rows == before and benchmark_shards(rows) == benchmark_shards(list(reversed(rows)))
    assert benchmark_shards([], 3)['estimated_seconds'] == 0
    assert benchmark_shards(rows, 1)['estimated_seconds'] == 10
    zero = [dict(row, seconds=0) for row in rows]
    assert [len(l['modules']) for l in benchmark_shards(zero)['workers']] == [2, 2]
    for bad in (True, 0, 65, 1.5, None):
        try:
            benchmark_shards(rows, bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid worker count accepted')
    for bad in (None, rows + [rows[0]], [dict(rows[0], status='FAIL')],
                [dict(rows[0], seconds=float('nan'))]):
        try:
            benchmark_shards(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid samples accepted')
    print('SPEED benchmark_shards selftest PASS')


if __name__ == '__main__':
    if sys.argv[1:] != ['--test']:
        raise SystemExit('Use --test; import benchmark_shards for advisory API')
    selftest()
  
