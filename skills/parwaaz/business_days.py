"""count_days("2026-12-28", "2027-01-02") returns weekdays in the half-open ISO date range. Invalid dates or reverse ranges raise ValueError.

Use: import business_days; run python3 business_days.py --test for self-tests.
Network: none; Python standard library only.
"""

from datetime import date, timedelta


def count_days(start, end):
    start, end = date.fromisoformat(start), date.fromisoformat(end)
    days = (end - start).days
    if days < 0:
        raise ValueError('end precedes start')
    weeks, extra = divmod(days, 7)
    return 5 * weeks + sum((start.weekday() + i) % 7 < 5 for i in range(extra))


def selftest():
    assert count_days('2026-12-28', '2027-01-02') == 5
    assert count_days('2027-01-02', '2027-01-04') == 0
    try:
        count_days('2026-12-28', '')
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
