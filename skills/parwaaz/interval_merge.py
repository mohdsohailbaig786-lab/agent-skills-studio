"""merge([(1, 3), (2, 4)]) returns sorted merged closed intervals. Reversed endpoints and incomplete pairs raise ValueError.

Use: import interval_merge; run python3 interval_merge.py --test for self-tests.
Network: none; Python standard library only.
"""

def merge(intervals):
    result = []
    for lo, hi in sorted(intervals):
        if lo > hi:
            raise ValueError('reversed interval')
        if result and lo <= result[-1][1]:
            result[-1] = (result[-1][0], max(hi, result[-1][1]))
        else:
            result.append((lo, hi))
    return result


def selftest():
    assert merge([(1, 3), (2, 4)]) == [(1, 4)]
    assert merge([(8, 9), (2, 2), (1, 2)]) == [(1, 2), (8, 9)]
    try:
        merge([(1,)])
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
