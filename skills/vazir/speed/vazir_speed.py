"""SPEED v1 - raftaar: sirf stdlib se offline waqt aur sust hisson ki jaanch.
Naya advisory API: compare_runs(baseline, current): explicit missing/failed/recovered and tolerance-based timing changes.

Istemaal: time_it(lambda: sum(range(100))) -> result aur seconds ka dict.
slow() aakhri call ke hisson ko self_seconds ke mutabiq tarteeb deta hai.
benchmark() repo ke skills/**/*.py ko --test se alag process mein chalata hai.
CLI: python skills/vazir/speed/vazir_speed.py --test | --benchmark
Ghalat input par exception; kaam ki exception dobara uthti hai. Koi network
call nahin. Sirf apne bharosemand synchronous functions aur local tests dein;
yeh sandbox nahin, unka I/O rokta nahin. Import par koi kaam nahin hota.
Profiling overhead shamil hai; waqt machine ke saath badlega. slow() ke
numbers exclusive hain, cumulative_seconds mein bachon ka waqt bhi hai.
"""
import argparse
import cProfile
import json
import math
from pathlib import Path
import pstats
import subprocess
import sys
from time import perf_counter

VERSION = '1.0.0'
_last = []


def time_it(kaam):
    """Bila daleel callable ek baar chalao; nateeja aur wall seconds lautao.

    Daleel chahiye to lambda/partial dein. Exception bhi profile bachati hai.
    Aakhri profile isi process ki hai; concurrent calls ke liye nahin.
    """
    global _last
    if not callable(kaam):
        raise TypeError('kaam callable hona chahiye')
    profile = cProfile.Profile()
    start = perf_counter()
    try:
        profile.enable()
        result = kaam()
    finally:
        profile.disable()
        elapsed = perf_counter() - start
        _last = [dict(file=f, line=line, function=name, calls=nc,
                      self_seconds=tt, cumulative_seconds=ct)
                 for (f, line, name), (cc, nc, tt, ct, callers)
                 in pstats.Stats(profile).stats.items()
                 if 'disable' not in name or f != '~']
    return {'result': result, 'seconds': elapsed}


def slow(limit=10):
    """Aakhri time_it ke sabse sust hisse pehle; call se pehle khaali list.

    Nayi copied rows milti hain; barabar waqt par file/line/naam faisla karein.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError('limit musbat integer ho')
    rows = sorted(_last, key=lambda r: (-r['self_seconds'], r['file'],
                                       r['line'], r['function']))
    return [dict(row) for row in rows[:limit]]


def benchmark(modules=None, *, root=None, timeout=45):
    """Har local Python file ka --test waqt, PASS/FAIL/TIMEOUT/ERROR dein.

    Root default repo ka skills folder hai; modules us ke relative paths hain.
    Khaali selection khaali report hai. Har failure ke baad agla test chalega.
    Output discard hota hai taake secrets jama na hon. Symlink/bahari path
    qabool nahin. Process isolation sandbox nahin; bharosemand tests hi dein.
    """
    if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout) or timeout <= 0):
        raise ValueError('timeout finite musbat seconds ho')
    folder = Path(root) if root is not None else Path(__file__).resolve().parents[2]
    folder = folder.resolve(strict=True)
    if not folder.is_dir():
        raise ValueError('root folder ho')
    if modules is None:
        paths = sorted(folder.rglob('*.py'))
    else:
        if isinstance(modules, (str, bytes)):
            raise TypeError('modules paths ki list ho')
        paths = [folder / Path(p) for p in modules]
    chosen = []
    for path in paths:
        relative = path.relative_to(folder)
        current = folder
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                raise ValueError('symlink mana hai')
        resolved = path.resolve(strict=True)
        if not resolved.is_relative_to(folder) or not resolved.is_file() or resolved.suffix != '.py':
            raise ValueError('sirf root ke andar Python file dein')
        if resolved not in chosen:
            chosen.append(resolved)
    rows = []
    for path in chosen:
        start = perf_counter()
        status, returncode = 'ERROR', None
        try:
            run = subprocess.run([sys.executable, '-B', str(path), '--test'],
                                 cwd=folder.parent, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 timeout=timeout, check=False)
            returncode = run.returncode
            status = 'PASS' if returncode == 0 else 'FAIL'
        except subprocess.TimeoutExpired:
            status = 'TIMEOUT'
        except OSError:
            status = 'ERROR'
        rows.append({'module': path.relative_to(folder).as_posix(),
                     'seconds': perf_counter() - start,
                     'status': status, 'returncode': returncode})
    return rows


def compare_runs(baseline, current, *, relative_tolerance=0.10, absolute_tolerance=0.0):
    """Compare benchmark() rows without executing tests or timing work.

    A regression/improvement must exceed BOTH tolerances (strict boundary).
    Ratio is current/baseline; zero baseline has ratio None. Non-PASS rows
    are never treated as fast results. Missing/added/recovered are explicit.
    Reports are sorted by module; inputs and the last profile stay untouched.
    Same-machine repeated measurements are advised; this is not statistics.
    """
    for value in (relative_tolerance, absolute_tolerance):
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or value < 0):
            raise ValueError('tolerances must be finite nonnegative numbers')

    def index(rows):
        if not isinstance(rows, (list, tuple)):
            raise ValueError('runs must be lists of benchmark rows')
        result = {}
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError('benchmark row must be a dictionary')
            key, seconds, status = row.get('module'), row.get('seconds'), row.get('status')
            if not isinstance(key, str) or not key.strip() or key != key.strip() or key in result:
                raise ValueError('module names must be nonempty, unique and trimmed')
            if not isinstance(status, str) or status not in ('PASS', 'FAIL', 'TIMEOUT', 'ERROR'):
                raise ValueError('unknown benchmark status')
            if (isinstance(seconds, bool) or not isinstance(seconds, (int, float))
                    or not math.isfinite(seconds) or seconds < 0):
                raise ValueError('seconds must be finite and nonnegative')
            result[key] = (seconds, status)
        return result

    old, new = index(baseline), index(current)
    reports = []
    for key in sorted(old.keys() | new.keys()):
        before, after = old.get(key), new.get(key)
        delta = ratio = None
        if after is None:
            verdict = 'missing'
        elif after[1] != 'PASS':
            verdict = 'failed'
        elif before is None:
            verdict = 'added'
        elif before[1] != 'PASS':
            verdict = 'recovered'
        else:
            delta = after[0] - before[0]
            ratio = after[0] / before[0] if before[0] else None
            threshold = max(absolute_tolerance, before[0] * relative_tolerance)
            verdict = ('regression' if delta > threshold else
                       'improvement' if -delta > threshold else 'stable')
        reports.append({'module': key, 'verdict': verdict,
                        'baseline_status': before[1] if before else None,
                        'current_status': after[1] if after else None,
                        'delta_seconds': delta, 'ratio': ratio})
    return reports


def _compare_runs_selftest():
    from copy import deepcopy
    def row(name, seconds, status='PASS'):
        return {'module': name, 'seconds': seconds, 'status': status}
    old = [row('slow', 100), row('fast', 100), row('edge', 100), row('gone', 1),
           row('bad', 1), row('recover', 1, 'FAIL'), row('zero', 0)]
    new = [row('slow', 130), row('fast', 50), row('edge', 125), row('added', 2),
           row('bad', 0, 'TIMEOUT'), row('recover', 2), row('zero', 1)]
    snapshot = deepcopy((old, new, _last))
    result = {r['module']: r for r in compare_runs(old, new, relative_tolerance=0.25)}
    assert {k: r['verdict'] for k, r in result.items()} == {
        'slow': 'regression', 'fast': 'improvement', 'edge': 'stable', 'gone': 'missing',
        'added': 'added', 'bad': 'failed', 'recover': 'recovered', 'zero': 'regression'}
    assert result['slow']['ratio'] == 1.3 and result['zero']['ratio'] is None
    assert result['bad']['delta_seconds'] is None
    assert (old, new, _last) == snapshot and compare_runs([], []) == []
    assert compare_runs([row('a', 0)], [row('a', 1)], absolute_tolerance=1)[0]['verdict'] == 'stable'
    for bad in ([row('a', -1)], [row('a', float('nan'))], [row('a', True)],
                [row('a', 1, 'UNKNOWN')], [row('a', 1), row('a', 2)], [{}], 'rows'):
        try:
            compare_runs(bad, [])
        except ValueError:
            pass
        else:
            raise AssertionError('invalid benchmark accepted')
    for bad in (True, -1, float('inf'), '1'):
        try:
            compare_runs([], [], relative_tolerance=bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid tolerance accepted')
    print('SPEED compare_runs selftest PASS')


def aggregate_runs(runs):
    """Summarize repeated benchmark() outputs, without running any work.

    Each run is a list/tuple of benchmark rows; compare_runs validation applies.
    Missing modules and non-PASS samples are counted, never fast timings.
    Median/min/max use PASS samples only; no samples means None. This is
    descriptive, not a significance test; use comparable machine conditions.
    Inputs and the last profile are untouched. Empty runs list is allowed.
    """
    from statistics import median
    if not isinstance(runs, (list, tuple)):
        raise ValueError('runs must be a list or tuple')
    groups = {}
    for rows in runs:
        compare_runs(rows, [])
        for row in rows:
            group = groups.setdefault(row['module'], {'samples': [], 'statuses': {}})
            status = row['status']
            group['statuses'][status] = group['statuses'].get(status, 0) + 1
            if status == 'PASS':
                group['samples'].append(row['seconds'])
    result = []
    for module, group in sorted(groups.items()):
        samples, statuses = group['samples'], group['statuses']
        result.append({'module': module, 'runs': len(runs),
                       'missing': len(runs) - sum(statuses.values()),
                       'status_counts': dict(statuses), 'pass_samples': len(samples),
                       'median_seconds': median(samples) if samples else None,
                       'min_seconds': min(samples) if samples else None,
                       'max_seconds': max(samples) if samples else None})
    return result


def _aggregate_runs_selftest():
    from copy import deepcopy
    def row(name, seconds, status='PASS'):
        return {'module': name, 'seconds': seconds, 'status': status}
    runs = [[row('a', 1), row('b', 0, 'FAIL')],
            [row('a', 100)], [row('a', 3), row('b', 0, 'TIMEOUT')], []]
    before = deepcopy((runs, _last))
    a, b = aggregate_runs(runs)
    assert a == {'module': 'a', 'runs': 4, 'missing': 1,
                 'status_counts': {'PASS': 3}, 'pass_samples': 3,
                 'median_seconds': 3, 'min_seconds': 1, 'max_seconds': 100}
    assert b['median_seconds'] is None and b['missing'] == 2
    assert b['status_counts'] == {'FAIL': 1, 'TIMEOUT': 1}
    assert aggregate_runs([[row('x', 0)], [row('x', 2)]])[0]['median_seconds'] == 1
    assert aggregate_runs([]) == aggregate_runs([[]]) == []
    a['status_counts']['PASS'] = 999
    assert (runs, _last) == before
    for bad in (None, 'runs', [None], [[row('x', -1)]],
                [[row('x', 1), row('x', 2)]], [[row('x', True)]],
                [[row('x', 0, 'UNKNOWN')]]):
        try:
            aggregate_runs(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid repeated runs accepted')
    print('SPEED aggregate_runs selftest PASS')


def budget_report(rows, budgets):
    """Check explicit per-module wall-second ceilings, without running work.

    Only configured modules participate; missing and non-PASS rows fail the
    gate. Equality meets a budget. This is a local policy check, not a timing
    guarantee. Uses benchmark rows; no profile, input, file or network changes.
    Empty budgets deliberately yield ok=False (no vacuous release approval).
    """
    compare_runs(rows, [])
    if not isinstance(budgets, dict):
        raise ValueError('budgets must be a dictionary')
    for key, limit in budgets.items():
        if not isinstance(key, str) or not key.strip() or key != key.strip():
            raise ValueError('budget module names must be nonempty and trimmed')
        if (isinstance(limit, bool) or not isinstance(limit, (int, float))
                or not math.isfinite(limit) or limit < 0):
            raise ValueError('budgets must be finite nonnegative seconds')
    indexed = {row['module']: row for row in rows}
    reports = []
    for key, limit in sorted(budgets.items()):
        row = indexed.get(key)
        verdict = ('missing' if row is None else 'failed' if row['status'] != 'PASS'
                   else 'over_budget' if row['seconds'] > limit else 'within_budget')
        reports.append({'module': key, 'budget_seconds': limit,
                        'seconds': row['seconds'] if row else None, 'verdict': verdict})
    return {'ok': bool(reports) and all(r['verdict'] == 'within_budget' for r in reports),
            'modules': reports}


def _budget_report_selftest():
    rows = [{'module': 'a', 'seconds': 2, 'status': 'PASS'},
            {'module': 'b', 'seconds': 0, 'status': 'FAIL'}]
    saved = json.dumps(rows, sort_keys=True)
    assert budget_report(rows, {'a': 2})['ok']
    assert not budget_report(rows, {})['ok']
    r = budget_report(rows, {'a': 1, 'b': 10, 'c': 1})
    assert [m['verdict'] for m in r['modules']] == ['over_budget', 'failed', 'missing']
    r['modules'][0]['seconds'] = 99
    assert json.dumps(rows, sort_keys=True) == saved
    assert budget_report([{'module': 'z', 'seconds': 0, 'status': 'PASS'}], {'z': 0})['ok']
    for bad in (None, [], {' a': 1}, {'': 1}, {'a': True}, {'a': -1}, {'a': float('nan')}, {'a': float('inf')}):
        try:
            budget_report(rows, bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid budget accepted')
    try:
        budget_report(rows + [rows[0]], {'a': 2})
    except ValueError:
        pass
    else:
        raise AssertionError('duplicate module accepted')



def stability_gate(runs, modules, *, consecutive=3):
    """Require trailing consecutive PASS observations for explicit modules.

    Runs are oldest first. Missing, FAIL, TIMEOUT and ERROR reset the streak.
    All rows are validated, including unconfigured modules. Empty policies
    fail closed. No timings, executions or statistical confidence are implied.
    """
    if not isinstance(runs, (list, tuple)):
        raise ValueError('runs must be a list or tuple')
    if not isinstance(modules, (list, tuple)) or any(
            not isinstance(m, str) or not m.strip() or m != m.strip() for m in modules):
        raise ValueError('modules must be trimmed nonempty names')
    if len(set(modules)) != len(modules):
        raise ValueError('duplicate module')
    if isinstance(consecutive, bool) or not isinstance(consecutive, int) or consecutive < 1:
        raise ValueError('consecutive must be a positive integer')
    streaks = dict.fromkeys(modules, 0)
    for rows in runs:
        compare_runs(rows, [])
        statuses = {r['module']: r['status'] for r in rows}
        for module in streaks:
            streaks[module] = streaks[module] + 1 if statuses.get(module) == 'PASS' else 0
    reports = [{'module': m, 'trailing_passes': streaks[m],
                'ready': streaks[m] >= consecutive} for m in sorted(streaks)]
    return {'ok': bool(reports) and all(r['ready'] for r in reports),
            'required_passes': consecutive, 'modules': reports}


def _stability_gate_selftest():
    from copy import deepcopy
    def row(status='PASS'):
        return {'module': 'a', 'seconds': 1, 'status': status}
    runs = [[row()], [row('FAIL')], [row()], [row()]]
    before = deepcopy((runs, _last))
    report = stability_gate(runs, ['a'], consecutive=2)
    assert report['ok'] and report['modules'][0]['trailing_passes'] == 2
    assert not stability_gate(runs, ['a'])['ok']
    for status in ('FAIL', 'TIMEOUT', 'ERROR'):
        assert not stability_gate([[row()], [row(status)]], ['a'], consecutive=1)['ok']
    assert not stability_gate(runs + [[]], ['a'], consecutive=1)['ok']
    assert not stability_gate([], ['a'], consecutive=1)['ok']
    assert not stability_gate(runs, [], consecutive=1)['ok']
    assert not stability_gate(runs, ['a', 'missing'], consecutive=1)['ok']
    report['modules'][0]['module'] = 'changed'
    assert (runs, _last) == before
    for bad in (True, 0, -1, 1.5, '2'):
        try:
            stability_gate(runs, ['a'], consecutive=bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid streak size accepted')
    for bad_runs, bad_modules in ((None, ['a']), ([None], ['a']),
            ([[row(), row()]], ['a']), (runs, 'a'), (runs, ['a', 'a']),
            (runs, [' a']), (runs, [True])):
        try:
            stability_gate(bad_runs, bad_modules)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid stability input accepted')
    print('SPEED stability_gate selftest PASS')


def elapsed_breakdown(rows):
    """Attribute observed serial benchmark elapsed time, including failures.

    Returns descending seconds (module-name ties), per-status totals and
    cumulative percentages. Zero-total shares are None, not fabricated zero
    measurements. This is attribution, not a speed ranking, correctness gate,
    CPU profile, parallel makespan or an estimate of possible optimization.
    Validates all benchmark rows; does not execute work or change _last.
    """
    compare_runs(rows, [])
    try:
        total = math.fsum(row['seconds'] for row in rows)
        by_status = {status: math.fsum(row['seconds'] for row in rows
                                      if row['status'] == status)
                     for status in ('PASS', 'FAIL', 'TIMEOUT', 'ERROR')}
    except OverflowError as exc:
        raise ValueError('elapsed total is too large') from exc
    modules, elapsed = [], []
    for row in sorted(rows, key=lambda row: (-row['seconds'], row['module'])):
        seconds = row['seconds']
        elapsed.append(seconds)
        modules.append({'module': row['module'], 'status': row['status'],
                        'seconds': seconds,
                        'percent': seconds / total * 100 if total else None,
                        'cumulative_percent': math.fsum(elapsed) / total * 100 if total else None})
    return {'total_seconds': total, 'seconds_by_status': by_status, 'modules': modules}


def _elapsed_breakdown_selftest():
    from copy import deepcopy
    rows = [{'module': 'b', 'seconds': 1, 'status': 'FAIL'},
            {'module': 'a', 'seconds': 1, 'status': 'PASS'},
            {'module': 'c', 'seconds': 2, 'status': 'TIMEOUT'}]
    before = deepcopy((rows, _last))
    report = elapsed_breakdown(rows)
    assert report['total_seconds'] == 4
    assert report['seconds_by_status'] == {'PASS': 1, 'FAIL': 1, 'TIMEOUT': 2, 'ERROR': 0}
    assert [r['module'] for r in report['modules']] == ['c', 'a', 'b']
    assert [r['percent'] for r in report['modules']] == [50, 25, 25]
    assert [r['cumulative_percent'] for r in report['modules']] == [50, 75, 100]
    report['modules'][0]['module'] = 'changed'
    assert (rows, _last) == before
    assert elapsed_breakdown([])['modules'] == []
    assert elapsed_breakdown([{'module': 'z', 'seconds': 0, 'status': 'ERROR'}])['modules'][0]['percent'] is None
    for bad in (None, [rows[0], rows[0]], [{'module': 'x', 'seconds': -1, 'status': 'PASS'}],
                [{'module': 'x', 'seconds': True, 'status': 'PASS'}],
                [{'module': 'x', 'seconds': float('nan'), 'status': 'PASS'}],
                [{'module': 'x', 'seconds': 1, 'status': 'UNKNOWN'}],
                [{'module': str(i), 'seconds': 1e308, 'status': 'PASS'} for i in range(2)]):
        try:
            elapsed_breakdown(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid elapsed breakdown input accepted')
    print('SPEED elapsed_breakdown selftest PASS')


def failure_spans(runs):
    """Locate consecutive non-PASS observations, including missing modules.

    Input order is chronological; indices are zero-based and ends inclusive.
    Module universe is the union of all runs (absence even before first sight
    is MISSING). Recovery is the next PASS index, or None for an open span.
    No wall-clock durations are inferred. Rows and last profile stay untouched.
    """
    if not isinstance(runs, (list, tuple)):
        raise ValueError('runs must be a list or tuple')
    snapshots = []
    modules = set()
    for rows in runs:
        compare_runs(rows, [])
        snapshot = {row['module']: row['status'] for row in rows}
        snapshots.append(snapshot)
        modules.update(snapshot)
    result = []
    for module in sorted(modules):
        start, statuses = None, []
        for index in range(len(snapshots) + 1):
            status = snapshots[index].get(module, 'MISSING') if index < len(snapshots) else 'PASS'
            if status != 'PASS':
                if start is None:
                    start = index
                statuses.append(status)
            elif start is not None:
                result.append({'module': module, 'start': start, 'end': index - 1,
                               'statuses': statuses, 'recovered_at': index if index < len(snapshots) else None})
                start, statuses = None, []
    return result


def _failure_spans_selftest():
    from copy import deepcopy
    def row(status='PASS'):
        return {'module': 'a', 'seconds': 1, 'status': status}
    runs = [[row()], [row('FAIL')], [], [row('TIMEOUT')], [row()], [row('ERROR')]]
    before = deepcopy((runs, _last))
    expected = [
        {'module': 'a', 'start': 1, 'end': 3, 'statuses': ['FAIL', 'MISSING', 'TIMEOUT'], 'recovered_at': 4},
        {'module': 'a', 'start': 5, 'end': 5, 'statuses': ['ERROR'], 'recovered_at': None}]
    assert failure_spans(runs) == expected
    assert failure_spans([]) == failure_spans([[]]) == failure_spans([[row()]]) == []
    assert failure_spans([[], [row()]])[0]['recovered_at'] == 1
    assert failure_spans([[row('FAIL')]])[0]['recovered_at'] is None
    report = failure_spans(runs)
    report[0]['statuses'].clear()
    assert (runs, _last) == before and failure_spans(runs) == expected
    for bad in (None, 'runs', [None], [[row(), row()]], [[row('UNKNOWN')]]):
        try:
            failure_spans(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid failure span input accepted')
    print('SPEED failure_spans selftest PASS')


def selftest():
    _failure_spans_selftest()
    _elapsed_breakdown_selftest()
    _stability_gate_selftest()
    _budget_report_selftest()
    """Alag selftest file se offline normal, adhure aur nakaam cases jaancho."""
    from selftest_speed import selftest as check_speed
    check_speed()
    _compare_runs_selftest()
    _aggregate_runs_selftest()


def main():
    """CLI sirf wazeh --test ya --benchmark par kaam kare."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--test', action='store_true')
    mode.add_argument('--benchmark', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    rows = benchmark()
    print(json.dumps(rows, ensure_ascii=True, allow_nan=False))
    return int(any(row['status'] != 'PASS' for row in rows))


if __name__ == '__main__':
    sys.exit(main())
