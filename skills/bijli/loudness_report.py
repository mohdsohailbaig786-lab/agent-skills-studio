"""Report sample peak and possible clipping at the PCM rails (not LUFS or true peak).

Usage: python3 loudness_report.py INPUT.wav or --test.
Input: uncompressed integer PCM WAV. Output: JSON on stdout.
Invalid or truncated input exits nonzero with a diagnostic. Offline.
"""
import argparse
import io
import json
import wave

import math


def analyze(source):
    peak = clipped = 0
    with wave.open(source, 'rb') as wav:
        channels, width, rate, frames, _, _ = wav.getparams()
        if width not in (1, 2, 3, 4):
            raise ValueError('unsupported PCM width')
        remaining = frames
        while remaining:
            count = min(remaining, 8192)
            data = wav.readframes(count)
            if len(data) != count * width * channels:
                raise ValueError('truncated PCM frames')
            remaining -= count
            limit = 1 << (width * 8 - 1)
            for offset in range(0, len(data), width):
                sample = (data[offset] - 128 if width == 1 else
                          int.from_bytes(data[offset:offset + width], 'little', signed=True))
                peak = max(peak, abs(sample))
                clipped += sample in (-limit, limit - 1)
    fraction = peak / (1 << (width * 8 - 1))
    return dict(peak_fraction=fraction,
                peak_dbfs=20 * math.log10(fraction) if fraction else None,
                clipping=bool(clipped), clipped_samples=clipped)


def selftest():
    def fixture(width, data):
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as wav:
            wav.setparams((1, width, 8000, 0, 'NONE', 'not compressed'))
            wav.writeframes(data)
        return buf.getvalue()

    normal = analyze(io.BytesIO(fixture(2, b'\x00\x00\x00\x40')))
    assert normal['peak_fraction'] == 0.5 and not normal['clipping']
    messy = analyze(io.BytesIO(fixture(1, b'\x80\xff\x00')))
    assert messy['clipped_samples'] == 2 and messy['clipping']
    try:
        analyze(io.BytesIO(fixture(2, b'\x00\x00')[:-1]))
    except ValueError:
        pass
    else:
        raise AssertionError('truncated WAV accepted')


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
            print(json.dumps(analyze(args.path)))
        except (OSError, ValueError, EOFError, wave.Error) as exc:
            parser.exit(1, f'{parser.prog}: {exc}\n')
    else:
        parser.error('supply a WAV file or --test')
