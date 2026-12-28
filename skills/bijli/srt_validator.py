"""Flag invalid SRT timestamps, out-of-order cues and overlaps.

Usage: python3 srt_validator.py INPUT.srt or --test.
Input: UTF-8 SRT (optional BOM). Output: JSON issues by block number.
Exit 1 for findings and 2 for unreadable input. Offline.
"""
import argparse
import json
from pathlib import Path
import re


def millis(value):
    match = re.fullmatch(r'([0-9]{2,}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})', value)
    if not match:
        raise ValueError('invalid timestamp')
    h, m, s, ms = map(int, match.groups())
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def validate(text):
    issues, intervals = [], []
    last_start = None
    text = text.removeprefix('\ufeff').replace('\r\n', '\n').replace('\r', '\n').strip()
    if not text:
        return [dict(block=0, issue='empty_input')]
    for number, block in enumerate(re.split(r'\n(?:[ \t]*\n)+', text), 1):
        lines = block.splitlines()
        if lines and lines[0].strip().isdigit():
            lines = lines[1:]
        try:
            left, right = lines[0].split('-->')
            start, end = millis(left.strip()), millis(right.strip())
            if start >= end:
                raise ValueError('nonpositive interval')
        except (ValueError, IndexError):
            issues.append(dict(block=number, issue='invalid_timestamps'))
            continue
        if len(lines) < 2:
            issues.append(dict(block=number, issue='missing_text'))
        if last_start is not None and start < last_start:
            issues.append(dict(block=number, issue='out_of_order'))
        last_start = start
        intervals.append((start, end, number))
    latest_end, source = -1, 0
    for start, end, number in sorted(intervals):
        if start < latest_end:
            issues.append(dict(block=number, issue='overlap', with_block=source))
        if end > latest_end:
            latest_end, source = end, number
    return issues


def selftest():
    def cue(a, b):
        return f'1\n00:00:{a},000 --> 00:00:{b},000\nhi'
    assert validate(cue('01', '02') + '\n\n' + cue('02', '03')) == []
    assert {x['issue'] for x in validate(cue('02', '04') + '\r\n \r\n' + cue('01', '03'))} == {'out_of_order', 'overlap'}
    assert validate('1\n00:00:01,000 -->') == [dict(block=1, issue='invalid_timestamps')]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('path', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS')
    elif args.path:
        try:
            issues = validate(Path(args.path).read_text(encoding='utf-8-sig'))
        except (OSError, UnicodeError) as exc:
            parser.exit(2, f'{parser.prog}: {exc}\n')
        print(json.dumps(issues))
        raise SystemExit(bool(issues))
    else:
        parser.error('supply an SRT file or --test')
