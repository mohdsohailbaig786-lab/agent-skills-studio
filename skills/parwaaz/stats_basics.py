"""summarize([1, 2, 2]) returns a dict of mean, median and all modes. Empty input returns None for mean and median and [] for modes. Non-finite values raise ValueError.

Use: import stats_basics; run python3 stats_basics.py --test for self-tests.
Network: none; Python standard library only.
"""

from math import isfinite
from statistics import mean, median, multimode


def summarize(values):
    values = list(values)
    if not all(isfinite(x) for x in values):
        raise ValueError('expected finite values')
    return dict(mean=mean(values) if values else None,
                median=median(values) if values else None, modes=multimode(values))


def selftest():
    assert summarize([1, 2, 2]) == dict(mean=5/3, median=2, modes=[2])
    assert summarize([]) == dict(mean=None, median=None, modes=[])
    try:
        summarize([float('nan')])
    except ValueError:
        pass
    else:
        raise AssertionError('expected ValueError')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', required=True)
    parser.parse_args()
    selftest()
    print('PASS')
