"""Convert timestamped speech segments (JSON) to validated SRT, fully offline.
Usage: python3 transcript_srt.py segments.json --output captions.srt
Input: JSON list of {start: seconds, end: seconds, text: string} in time order.
Output: UTF-8 SRT, numbered cues; collapses whitespace but never invents words.
Rejects missing fields, nonfinite/negative times, overlaps after millisecond rounding,
empty text and malformed input. Existing output is never overwritten. No network.
This is NOT speech recognition: bring a transcript; no audio is sent anywhere.
Selftest: python3 transcript_srt.py --test (normal, messy, adhura).
"""
import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
import math
from pathlib import Path


def milliseconds(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError('Timestamp must be finite nonnegative seconds')
    return int((Decimal(str(value)) * 1000).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def stamp(value):
    hours, rest = divmod(value, 3600000)
    minutes, rest = divmod(rest, 60000)
    seconds, ms = divmod(rest, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def convert(segments):
    if not isinstance(segments, list):
        raise ValueError('Expected JSON list of timestamped segments')
    cues, previous = [], 0
    for index, segment in enumerate(segments, 1):
        if not isinstance(segment, dict) or not {'start', 'end', 'text'} <= segment.keys():
            raise ValueError(f'Segment {index}: start, end and text required')
        start, end = milliseconds(segment['start']), milliseconds(segment['end'])
        if start < previous or end <= start or segment['end'] <= segment['start']:
            raise ValueError(f'Segment {index}: overlap, unordered or zero-duration cue')
        text = segment['text']
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f'Segment {index}: nonempty transcript text required')
        text = ' '.join(text.split())
        if '-->' in text or '<' in text or '>' in text or any(ord(c) < 32 for c in text):
            raise ValueError(f'Segment {index}: SRT control/markup text rejected')
        cues.append(f'{index}\n{stamp(start)} --> {stamp(end)}\n{text}\n')
        previous = end
    return '\n'.join(cues)


def selftest():
    result = convert([{'start': 0, 'end': 1.25, 'text': 'Hello world'}])
    assert result == '1\n00:00:00,000 --> 00:00:01,250\nHello world\n'
    print('normal: PASS (exact SRT output)')
    assert 'Namaste duniya' in convert([{'start': 59.9996, 'end': 61, 'text': ' Namaste \n duniya '}])
    assert '00:01:00,000' in convert([{'start': 59.9996, 'end': 61, 'text': 'नमस्ते'}])
    for segments in ([{'start': float('nan'), 'end': 1, 'text': 'x'}],
                     [{'start': 0, 'end': 2, 'text': 'x'}, {'start': 1, 'end': 3, 'text': 'y'}],
                     [{'start': 0, 'end': 0.0001, 'text': 'x'}],
                     [{'start': 0, 'end': 1, 'text': '<b>x</b>'}]):
        try:
            convert(segments)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid segment accepted')
    print('messy: PASS (whitespace, Unicode, rollover, NaN, overlaps, markup)')
    try:
        convert([{'text': 'missing times'}])
    except ValueError:
        pass
    else:
        raise AssertionError('invented missing times')
    assert convert([]) == ''
    print('adhura: PASS (missing timestamps rejected, empty list preserved)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?')
    parser.add_argument('--output')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    elif not args.source or not args.output:
        parser.error('source JSON and --output required')
    else:
        try:
            result = convert(json.loads(Path(args.source).read_text(encoding='utf-8')))
            with open(args.output, 'x', encoding='utf-8', newline='\n') as out:
                out.write(result)
        except (ValueError, OSError) as exc:
            parser.exit(2, str(exc) + '\n')
