"""Report PCM WAV duration, codec, sample rate and channels.

Usage: python3 audio_probe.py INPUT.wav or --test.
Input: uncompressed integer PCM WAV. Output: JSON on stdout.
Invalid or truncated input exits nonzero with a diagnostic. Offline.
"""
import argparse
import io
import json
import wave

def analyze(source):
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
    codec = 'pcm_u8' if width == 1 else f'pcm_s{width * 8}le'
    return dict(duration_seconds=frames / rate, codec=codec,
                sample_rate_hz=rate, channels=channels)


def selftest():
    def fixture(width, data):
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as wav:
            wav.setparams((1, width, 8000, 0, 'NONE', 'not compressed'))
            wav.writeframes(data)
        return buf.getvalue()

    normal = analyze(io.BytesIO(fixture(2, b'\x00\x00\x00\x40')))
    assert normal['duration_seconds'] == 2 / 8000 and normal['channels'] == 1
    messy = analyze(io.BytesIO(fixture(1, b'\x80\xff\x00')))
    assert messy['codec'] == 'pcm_u8' and messy['sample_rate_hz'] == 8000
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
