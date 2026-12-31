"""TALASH: interpret a saved Retry-After without sleeping or making requests.
Usage: python3 skills/toofan/talash_retry_after.py < envelope.json ; --test
Input: {observed_at: timezone-aware ISO string, retry_after: string or null}.
ASCII delay-seconds or an aware email/HTTP date; past dates clamp to zero.
Returns ceil(delay) seconds relative to explicit observation, never wall clock.
Missing/null header is unknown (delay=null), NOT permission to retry now.
No status inference, automatic retries, header collection or rate-guard changes.
Use saved response metadata supplied by caller, not native TALASH output.
"""
import json
import math
import re
import sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


def analyze(data):
    if not isinstance(data, dict) or not isinstance(data.get('observed_at'), str):
        raise ValueError('object with observed_at ISO string required')
    observed = datetime.fromisoformat(data['observed_at'].replace('Z', '+00:00'))
    if observed.tzinfo is None or observed.utcoffset() is None:
        raise ValueError('observed_at timezone required')
    value = data.get('retry_after')
    if value is None:
        return {'kind': 'absent', 'delay_seconds': None}
    if not isinstance(value, str) or len(value) > 128 or any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError('single bounded header string without controls required')
    value = value.strip(' ')
    if re.fullmatch(r'[0-9]{1,10}', value):
        delay = int(value)
        if delay > 2147483647:
            raise ValueError('delay too large')
        return {'kind': 'delay', 'delay_seconds': delay}
    try:
        target = parsedate_to_datetime(value)
    except (ValueError, TypeError, IndexError) as exc:
        raise ValueError('invalid Retry-After') from exc
    if target.tzinfo is None or target.utcoffset() is None:
        raise ValueError('Retry-After date timezone required')
    delay = max(0, math.ceil((target - observed).total_seconds()))
    return {'kind': 'date', 'delay_seconds': delay,
            'target_utc': target.astimezone(timezone.utc).isoformat()}


def selftest():
    stamp = '2026-12-31T12:00:00.500Z'
    def run(value):
        return analyze({'observed_at': stamp, 'retry_after': value})
    assert run(' 0012 ') == {'kind':'delay','delay_seconds':12}
    assert run('0')['delay_seconds'] == 0
    assert run(None) == {'kind':'absent','delay_seconds':None}
    assert run('Thu, 31 Dec 2026 12:00:02 GMT')['delay_seconds'] == 2
    assert run('Thu, 31 Dec 2026 11:00:00 GMT')['delay_seconds'] == 0
    assert analyze({'observed_at':'2026-12-31T13:00:00+01:00',
                    'retry_after':'Thu, 31 Dec 2026 12:00:02 GMT'})['delay_seconds'] == 2
    for bad in ('-1', '1.5', True, [], '１２', '1\n', '', '2147483648',
                'Thu, 31 Dec 2026 12:00:02', 'x' * 129):
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid header accepted')
    for bad in ({}, [], {'observed_at':'2026-12-31T12:00:00'}):
        try:
            analyze(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid observation accepted')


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
