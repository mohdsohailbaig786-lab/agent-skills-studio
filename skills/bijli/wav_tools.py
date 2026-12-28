"""Offline PCM WAV inspection and frame-accurate trim (standard library only).
Usage: python3 wav_tools.py input.wav [--output clip.wav --start 0 --end 2]
Inputs: uncompressed PCM WAV, finite seconds. Outputs: JSON metadata or new WAV.
Rejects invalid/truncated data, invalid bounds and existing output; never overwrites.
Reads full audio into memory; not for untrusted huge files. No network or keys.
Selftest: python3 wav_tools.py --test (normal, messy, adhura).
"""
import argparse
import io
import json
import math
from pathlib import Path
import struct
import tempfile
import wave


def read_pcm(path):
    with wave.open(str(path), 'rb') as w:
        p = w.getparams()
        if p.comptype != 'NONE' or p.sampwidth not in (1, 2, 3, 4):
            raise ValueError('Uncompressed integer PCM required')
        data = w.readframes(p.nframes)
    if len(data) != p.nframes * p.nchannels * p.sampwidth:
        raise ValueError('Truncated PCM payload')
    return p, data


def inspect(path):
    p, data = read_pcm(path)
    return dict(channels=p.nchannels, sample_width=p.sampwidth,
                sample_rate=p.framerate, frames=p.nframes,
                duration=p.nframes / p.framerate, pcm_bytes=len(data))


def trim(source, output, start=0.0, end=None):
    p, data = read_pcm(source)
    duration = p.nframes / p.framerate
    end = duration if end is None else end
    if not all(isinstance(x, (int, float)) and math.isfinite(x) for x in (start, end)):
        raise ValueError('Finite numeric bounds required')
    if not 0 <= start < end <= duration:
        raise ValueError('Require 0 <= start < end <= duration')
    first, last = int(start * p.framerate), int(end * p.framerate)
    if first == last:
        raise ValueError('Interval contains no full frame')
    stride = p.nchannels * p.sampwidth
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        w.setparams(p)
        w.writeframes(data[first * stride:last * stride])
    with open(output, 'xb') as out:
        out.write(buf.getvalue())
    return inspect(output)


def selftest():
    with tempfile.TemporaryDirectory() as folder:
        src = Path(folder) / 'input with spaces.wav'
        with wave.open(str(src), 'wb') as w:
            w.setparams((2, 2, 10, 0, 'NONE', 'not compressed'))
            w.writeframes(struct.pack('<20h', *range(20)))
        dst = Path(folder) / 'clip.wav'
        assert inspect(src)['frames'] == 10
        assert trim(src, dst, 0.2, 0.7)['frames'] == 5
        with wave.open(str(dst), 'rb') as w:
            assert w.readframes(5) == struct.pack('<10h', *range(4, 14))
        print('normal: PASS (stereo metadata and exact sample trim)')
        for start, end in [(-1, 1), (0, float('nan')), (0.8, 0.2), (0, 2)]:
            try:
                trim(src, Path(folder) / 'bad.wav', start, end)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid bounds accepted')
        try:
            trim(src, dst)
        except FileExistsError:
            pass
        else:
            raise AssertionError('overwritten output')
        print('messy: PASS (NaN, reversed bounds, overwrite rejected)')
        bad = Path(folder) / 'partial.wav'
        bad.write_bytes(b'RIFF')
        try:
            inspect(bad)
        except (EOFError, wave.Error):
            pass
        else:
            raise AssertionError('partial header accepted')
        print('adhura: PASS (partial WAV rejected)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?')
    parser.add_argument('--output')
    parser.add_argument('--start', type=float, default=0)
    parser.add_argument('--end', type=float)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    elif not args.source:
        parser.error('source WAV required')
    else:
        try:
            result = trim(args.source, args.output, args.start, args.end) if args.output else inspect(args.source)
            print(json.dumps(result))
        except (ValueError, OSError, EOFError, wave.Error) as exc:
            parser.exit(2, str(exc) + '\n')
