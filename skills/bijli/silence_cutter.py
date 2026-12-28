"""Offline silence removal for signed 16-bit PCM WAV; no API, no dependencies.
Usage: python3 silence_cutter.py input.wav --output speech.wav --threshold 250
Input: PCM16 WAV; amplitude threshold 0..32767; min silence in milliseconds.
Output: JSON retained frame intervals, optionally WAV concatenating those ranges.
Only drops silent runs >= min_ms; any channel above threshold keeps that frame.
Not speech recognition: quiet speech can be lost; inspect intervals before cutting.
Reads whole file in memory. Rejects unsupported/truncated WAV or existing output.
Selftest: python3 silence_cutter.py --test (normal, messy, adhura); no network.
"""
import argparse
import io
import json
import math
import struct
import tempfile
from pathlib import Path
import wave


def keep_ranges(data, channels, rate, threshold=250, min_ms=200):
    if type(channels) is not int or channels < 1 or type(rate) is not int or rate < 1:
        raise ValueError('positive integer channels and rate required')
    if type(threshold) is not int or not 0 <= threshold <= 32767:
        raise ValueError('threshold must be integer 0..32767')
    if not isinstance(min_ms, (int, float)) or not math.isfinite(min_ms) or min_ms <= 0:
        raise ValueError('positive finite min_ms required')
    stride = channels * 2
    if len(data) % stride:
        raise ValueError('partial PCM frame')
    count = len(data) // stride
    minimum = max(1, math.ceil(rate * min_ms / 1000))
    silent_start = None
    dropped = []
    for i in range(count):
        samples = struct.unpack_from('<' + 'h' * channels, data, i * stride)
        silent = max(abs(x) for x in samples) <= threshold
        if silent and silent_start is None:
            silent_start = i
        if not silent and silent_start is not None:
            if i - silent_start >= minimum:
                dropped.append((silent_start, i))
            silent_start = None
    if silent_start is not None and count - silent_start >= minimum:
        dropped.append((silent_start, count))
    kept, cursor = [], 0
    for start, end in dropped:
        if cursor < start:
            kept.append((cursor, start))
        cursor = end
    if cursor < count:
        kept.append((cursor, count))
    return kept


def process(source, output=None, threshold=250, min_ms=200):
    with wave.open(str(source), 'rb') as w:
        p = w.getparams()
        if p.sampwidth != 2 or p.comptype != 'NONE':
            raise ValueError('Only uncompressed signed PCM16 is supported')
        data = w.readframes(p.nframes)
    if len(data) != p.nframes * p.nchannels * 2:
        raise ValueError('Truncated WAV')
    ranges = keep_ranges(data, p.nchannels, p.framerate, threshold, min_ms)
    if output is not None:
        stride = p.nchannels * 2
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as w:
            w.setparams(p)
            w.writeframes(b''.join(data[a * stride:b * stride] for a, b in ranges))
        with open(output, 'xb') as out:
            out.write(buf.getvalue())
    return dict(sample_rate=p.framerate, source_frames=p.nframes,
                kept_frames=sum(b - a for a, b in ranges), ranges=ranges)


def selftest():
    data = struct.pack('<8h', 0, 0, 1000, 1000, 0, 0, 2000, 2000)
    assert keep_ranges(data, 1, 10, 250, 200) == [(2, 4), (6, 8)]
    with tempfile.TemporaryDirectory() as folder:
        src, dst = Path(folder) / 'in.wav', Path(folder) / 'out.wav'
        with wave.open(str(src), 'wb') as w:
            w.setparams((1, 2, 10, 0, 'NONE', 'not compressed'))
            w.writeframes(data)
        assert process(src, dst, 250, 200)['kept_frames'] == 4
        with wave.open(str(dst), 'rb') as w:
            assert w.readframes(4) == struct.pack('<4h', 1000, 1000, 2000, 2000)
    print('normal: PASS (intervals and actual output samples)')
    stereo = struct.pack('<4h', 0, -32768, 0, 0)
    assert keep_ranges(stereo, 2, 10, 250, 100) == [(0, 1)]
    assert keep_ranges(b'\x00' * 8, 1, 10, 250, 100) == []
    assert keep_ranges(b'', 1, 10) == []
    for value in (-1, 32768, 1.5):
        try:
            keep_ranges(data, 1, 10, value)
        except ValueError:
            pass
        else:
            raise AssertionError('bad threshold accepted')
    print('messy: PASS (stereo, signed extreme, all-silent, empty, invalid threshold)')
    try:
        keep_ranges(b'\x00', 1, 10)
    except ValueError:
        pass
    else:
        raise AssertionError('partial frame accepted')
    print('adhura: PASS (partial frame rejected)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?')
    parser.add_argument('--output')
    parser.add_argument('--threshold', type=int, default=250)
    parser.add_argument('--min-ms', type=float, default=200)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    elif not args.source:
        parser.error('source WAV required')
    else:
        try:
            print(json.dumps(process(args.source, args.output, args.threshold, args.min_ms)))
        except (OSError, EOFError, wave.Error, ValueError) as exc:
            parser.exit(2, str(exc) + '\n')
