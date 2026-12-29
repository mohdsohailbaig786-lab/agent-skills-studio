"""Offline voice demo.
Run: python3 skills/vazir/examples/voice_demo.py; add --test for checks.
Input: built-in synthetic fixtures. Output: JSON; assertions/errors exit nonzero.
Standard library only; no network, secrets or persistent outputs.
In-memory v1 tone WAV cues, not speech recognition or natural speech.
"""
import argparse
import json
import sys
from pathlib import Path


import io
import wave


def modules():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from voice import vazir_voice
    return vazir_voice


def demo():
    voice = modules()
    data = voice.synthesize('Hello नमस्ते')
    with wave.open(io.BytesIO(data), 'rb') as wav:
        return {'tokens': voice.tokenize('Hello नमस्ते'),
                'channels': wav.getnchannels(), 'rate': wav.getframerate(),
                'frames': wav.getnframes(), 'bytes': len(data)}


def selftest():
    result = demo()
    assert result['tokens'] and result['channels'] == 1
    assert result['rate'] == 16000 and result['frames'] > 0
    assert modules().synthesize('Hello') == modules().synthesize('Hello')
    for invalid in ('', '!!!'):
        try:
            modules().synthesize(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('tokenless text accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('voice demo PASS')
    else:
        print(json.dumps(demo(), ensure_ascii=False))


if __name__ == '__main__':
    main()
  
