"""SPEED v1 - raftaar: sirf stdlib se offline waqt aur sust hisson ki jaanch.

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


def selftest():
    """Alag selftest file se offline normal, adhure aur nakaam cases jaancho."""
    from selftest_speed import selftest as check_speed
    check_speed()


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
