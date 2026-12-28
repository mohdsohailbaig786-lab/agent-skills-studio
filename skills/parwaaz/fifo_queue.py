"""Simulate a single-server first-in-first-out queue; equal arrivals retain input order. Return per-job start, finish and wait.
Usage: python3 skills/parwaaz/fifo_queue.py '{"jobs":[[0,3],[1,2]]}'
Tests: python3 skills/parwaaz/fifo_queue.py --test
Inputs: JSON object; jobs: up to 10000 [arrival,duration] pairs of nonnegative integers; output remains input order.
Output: JSON result (slice end indices are exclusive).
Failure: invalid/missing input raises ValueError; CLI prints error and exits 2.
Network: none; standard library only, no files, keys or import side effects.
"""
import json
import sys


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('expected JSON object')
    jobs = data.get('jobs')
    if not isinstance(jobs, list) or len(jobs) > 10000 or any(not isinstance(r, list) or len(r) != 2 or any(type(x) is not int or x < 0 for x in r) for r in jobs):
        raise ValueError('jobs must be bounded nonnegative integer pairs')
    out, clock = [None] * len(jobs), 0
    for i in sorted(range(len(jobs)), key=lambda i: (jobs[i][0], i)):
        arrival, duration = jobs[i]
        start = max(clock, arrival)
        clock = start + duration
        out[i] = {'start': start, 'finish': clock, 'wait': start-arrival}
    return out


def selftest():
    # normal
    assert solve({"jobs":[[0,3],[1,2]]}) == [{"start":0,"finish":3,"wait":0},{"start":3,"finish":5,"wait":2}]
    # messy / edge
    assert solve({"jobs":[[5,0],[0,2],[5,1]]}) == [{"start":5,"finish":5,"wait":0},{"start":0,"finish":2,"wait":0},{"start":5,"finish":6,"wait":0}]
    # adhura / invalid: absent field, malformed data and non-object
    for bad in ({}, {"jobs":[[0]]}, None):
        try:
            solve(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('fifo_queue: PASS (normal, messy, adhura)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
    else:
        try:
            if len(sys.argv) != 2:
                raise ValueError('provide one JSON object or --test')
            print(json.dumps(solve(json.loads(sys.argv[1])), ensure_ascii=False))
        except (ValueError, TypeError) as exc:
            print('error: ' + str(exc), file=sys.stderr)
            sys.exit(2)
          
