"""Offline, approximate Hindi/Hinglish/English phoneme tokens and audible WAV cues.

  python3 vazir_voice.py tokens "Hello नमस्ते"
  python3 vazir_voice.py wav "Hello नमस्ते" greeting.wav
  python3 vazir_voice.py --test

Input is Unicode text (at most 1,000 characters before and after normalization).
Tokens are JSON on stdout; WAV is mono 16-bit PCM at 16 kHz. This is a tone
rendering of spelling-based tokens, not intelligible speech or recognition.
Unsupported characters are boundaries; empty/tokenless input raises ValueError.
Non-string input raises TypeError. CLI errors exit nonzero; WAV files are never
overwritten. Python standard library only; no network, models or audio device.
"""

import argparse
import io
import json
import math
import re
import struct
import unicodedata
import wave
from pathlib import Path

CONSONANTS = dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह',
                      'k kh g gh ng ch chh j jh ny tt tth dd ddh nn t th d dh n p ph b bh m y r l v sh ssh s h'.split()))
NUKTA = dict(zip('कखगजडढफय', 'q x gh z rr rrh f y'.split()))
VOWELS = dict(zip('अआइईउऊऋएऐओऔ', 'a aa i ee u oo ri e ai o au'.split()))
SIGNS = dict(zip('ािीुूृेैोौ', 'aa i ee u oo ri e ai o au'.split()))
MARKS = {'ं': 'n', 'ँ': 'nasal', 'ः': 'h'}
ROMAN = re.compile(r'chh|tch|igh|sh|ch|th|ph|kh|gh|bh|dh|jh|ng|qu|ck|aa|ee|oo|ai|au|ou|[a-z]')
ROMAN_ALT = {'ph': 'f', 'qu': 'kw', 'ck': 'k', 'tch': 'ch', 'igh': 'ai'}
WORDS = {'hello': 'h e l o', 'the': 'dh uh', 'one': 'w uh n',
         'namaste': 'n a m a s t e', 'hai': 'h ai', 'kya': 'k y aa'}
RATE = 16000
LIMIT = 1000


def tokenize(text):
    """Return spelling cues separated by <gap>; pronunciation is approximate."""
    if not isinstance(text, str):
        raise TypeError('text must be str')
    if len(text) > LIMIT:
        raise ValueError('text exceeds 1,000 characters')
    text = unicodedata.normalize('NFKC', text).lower()
    if len(text) > LIMIT:
        raise ValueError('normalized text exceeds 1,000 characters')
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        i += 1
        if 'a' <= ch <= 'z':
            start = i - 1
            while i < len(text) and 'a' <= text[i] <= 'z':
                i += 1
            word = text[start:i]
            out.extend(WORDS[word].split() if word in WORDS else
                       [ROMAN_ALT.get(t, t) for t in ROMAN.findall(word)])
        elif ch in CONSONANTS:
            token = CONSONANTS[ch]
            if text[i:i+1] == '़':
                token = NUKTA.get(ch, token)
                i += 1
            out.append(token)
            nxt = text[i:i+1]
            if nxt == '्':
                i += 1
            elif nxt in SIGNS:
                out.append(SIGNS[nxt])
                i += 1
            else:
                out.append('a')
        elif ch in VOWELS or ch in MARKS:
            out.append(VOWELS[ch] if ch in VOWELS else MARKS[ch])
        elif ch not in '\u200c\u200d' and out and out[-1] != '<gap>':
            out.append('<gap>')
    if out and out[-1] == '<gap>':
        out.pop()
    if not out:
        raise ValueError('no supported text tokens')
    return out


def synthesize(text):
    """Return WAV bytes without touching disk; invalid input fails before rendering."""
    tokens = tokenize(text)
    bank = {}
    for token in dict.fromkeys(tokens):
        if token == '<gap>':
            bank[token] = bytes(2 * 640)
            continue
        voiced = token in {'a', 'aa', 'i', 'ee', 'u', 'oo', 'e', 'ai', 'o', 'au', 'ri', 'uh'}
        length = 1120 if voiced else 640
        frequency = 180 + sum((i + 1) * ord(c) for i, c in enumerate(token)) % 380
        signal = bytearray(2 * length)
        for j in range(length):
            phase = math.tau * frequency * j / RATE
            envelope = min(1.0, j / 96, (length - 1 - j) / 96)
            sample = 6500 * envelope * (math.sin(phase) + 0.25 * math.sin(2 * phase))
            struct.pack_into('<h', signal, 2 * j, int(sample))
        bank[token] = signal
    output = io.BytesIO()
    with wave.open(output, 'wb') as wav:
        wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        wav.writeframes(b''.join(bank[t] for t in tokens))
    return output.getvalue()


def write_wav(text, path):
    """Write WAV to a new file, never replacing an existing path."""
    data = synthesize(text)
    with Path(path).open('xb') as output:
        output.write(data)


def selftest():
    from tempfile import TemporaryDirectory

    assert tokenize('Hello नमस्ते') == 'h e l o <gap> n a m a s t e'.split()
    assert tokenize('  ＫＹＡ??  है 🙂 ') == ['k', 'y', 'aa', '<gap>', 'h', 'ai']
    assert tokenize('क्') == ['k']
    assert tokenize('फ़') == ['f', 'a']
    assert tokenize('क्\u200dष') == ['k', 'ssh', 'a']
    data = synthesize('a क्')
    assert data == synthesize('a क्')
    with wave.open(io.BytesIO(data), 'rb') as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (1, 2, RATE)
        assert wav.getnframes() == 2400
        assert any(wav.readframes(1120))
        assert wav.readframes(640) == bytes(1280)
    for value, error in [('', ValueError), ('🙂् 123', ValueError), ('a' * 1001, ValueError),
                         ('ﬃ' * 400, ValueError), (None, TypeError)]:
        try:
            synthesize(value)
        except error:
            pass
        else:
            raise AssertionError('expected input rejection')
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'test.wav'
        write_wav('a क्', path)
        try:
            write_wav('b', path)
        except FileExistsError:
            pass
        else:
            raise AssertionError('overwrote existing output')
        assert path.read_bytes() == data
    print('vazir_voice: PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    commands = parser.add_subparsers(dest='command')
    commands.add_parser('tokens').add_argument('text')
    wav = commands.add_parser('wav')
    wav.add_argument('text')
    wav.add_argument('path')
    args = parser.parse_args()
    if args.test and args.command is None:
        selftest()
        return
    if args.test or args.command is None:
        parser.error('choose exactly one of --test, tokens or wav')
    try:
        if args.command == 'tokens':
            print(json.dumps(tokenize(args.text)))
        else:
            write_wav(args.text, args.path)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
