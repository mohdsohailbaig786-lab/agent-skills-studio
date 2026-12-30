"""Kaan v3: local audio-file-to-text with an optional offline Vosk engine.

Usage: python3 skills/vazir/kaan/vazir_kaan.py transcribe speech.wav --model /local/model
       python3 skills/vazir/kaan/vazir_kaan.py --test
Python: transcribe(path, model='/local/model') -> dict with text/engine/language.
Inputs: bounded mono signed-16-bit PCM WAV, 8..48kHz, at most 10 minutes/64MiB;
a preinstalled Vosk package and matching local model directory (or set VAZIR_KAAN_MODEL_EN,
VAZIR_KAAN_MODEL_HI or VAZIR_KAAN_MODEL_UR). Urdu/Hindi transcripts are preserved
as Unicode, never transliterated. Use --language ur/hi/en. The caller must
provide a matching model; its actual language/accuracy cannot be auto-verified. Core validation/CLI use only the standard library.
Outputs: UTF-8 JSON transcript on stdout; never invents a transcript or uses a
remote fallback. Missing engine/model raises RuntimeError; malformed audio,
engine JSON or transcript raises ValueError; filesystem failures raise OSError.
No microphone capture, network calls, runtime downloads, keys or paid routes.
Models are user-provided: accuracy and model licensing require separate review.
v3 adds echo INPUT.wav OUTPUT.wav: Kaan hears, the existing Bijli/Vazir voice
subsystem speaks the plain transcript. Requires no changes to vazir.py.
Imports have no side effects. CI mocks Vosk and never renders a voice demo.
"""

import argparse
import importlib
import json
import os
import wave
from pathlib import Path

MAX_BYTES = 64 * 1024 * 1024
MAX_SECONDS = 600
MAX_TEXT = 100000


def _read_audio(path):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError('audio file exceeds 64 MiB')
    try:
        with wave.open(str(path), 'rb') as source:
            rate, count = source.getframerate(), source.getnframes()
            if (source.getcomptype() != 'NONE' or source.getnchannels() != 1
                    or source.getsampwidth() != 2 or not 8000 <= rate <= 48000
                    or not 0 < count <= rate * MAX_SECONDS or count * 2 > MAX_BYTES):
                raise ValueError('use nonempty mono 16-bit PCM at 8..48kHz, at most 10 minutes')
            frames = source.readframes(count)
            if len(frames) != count * 2:
                raise ValueError('incomplete WAV frames')
    except (wave.Error, EOFError) as exc:
        raise ValueError('invalid PCM WAV') from exc
    return rate, frames


def _text_result(raw):
    if not isinstance(raw, str):
        raise ValueError('recognizer result must be JSON text')
    if len(raw) > MAX_TEXT * 4:
        raise ValueError('recognizer result too large')
    try:
        result = json.loads(raw)
    except (ValueError, TypeError) as exc:
        raise ValueError('invalid recognizer JSON') from exc
    if not isinstance(result, dict) or not isinstance(result.get('text'), str):
        raise ValueError('recognizer result needs a text string')
    text = result['text'].strip()
    if len(text) > MAX_TEXT or any(ord(c) < 32 and c not in '\n\r\t' for c in text):
        raise ValueError('invalid or excessive transcript')
    return text


def _language(value):
    if not isinstance(value, str):
        raise ValueError('language must be en, hi or ur')
    aliases = {'en': 'en', 'en-us': 'en', 'en-gb': 'en',
               'hi': 'hi', 'hi-in': 'hi', 'ur': 'ur', 'ur-pk': 'ur'}
    language = aliases.get(value.strip().lower().replace('_', '-'))
    if language is None:
        raise ValueError('language must be en, hi or ur')
    return language


def transcribe(path, *, model=None, engine='vosk', language='en'):
    """Return local recognition text; empty text means no recognized speech.

    Optional Vosk is imported only on this call, after validating audio/model.
    No guessed text, shell commands, remote services or runtime downloads.
    """
    language = _language(language)
    if engine != 'vosk':
        raise ValueError('engine must be vosk')
    rate, frames = _read_audio(path)
    configured = model if model is not None else os.environ.get('VAZIR_KAAN_MODEL_' + language.upper())
    if not configured:
        raise RuntimeError('configure a local Vosk model with --model or VAZIR_KAAN_MODEL_' + language.upper())
    directory = Path(configured).expanduser()
    if not directory.is_dir():
        raise RuntimeError('local Vosk model directory does not exist')
    try:
        vosk = importlib.import_module('vosk')
    except ImportError as exc:
        raise RuntimeError('optional offline engine unavailable; install vosk separately') from exc
    chunks = []
    try:
        recognizer = vosk.KaldiRecognizer(vosk.Model(str(directory)), rate)
        for offset in range(0, len(frames), 8000):
            if recognizer.AcceptWaveform(frames[offset:offset + 8000]):
                chunks.append(_text_result(recognizer.Result()))
        chunks.append(_text_result(recognizer.FinalResult()))
    except (ValueError, TypeError):
        raise
    except Exception as exc:
        raise RuntimeError('local Vosk recognition failed') from exc
    text = ' '.join(chunk for chunk in chunks if chunk)
    if len(text) > MAX_TEXT:
        raise ValueError('transcript exceeds limit')
    return {'text': text, 'language': language, 'engine': 'vosk',
            'sample_rate': rate, 'duration_seconds': len(frames) / (2 * rate)}


def _language_selftest():
    from tempfile import TemporaryDirectory
    from types import SimpleNamespace
    from unittest.mock import patch
    with TemporaryDirectory() as directory:
        root = Path(directory)
        source = root / 'audio.wav'
        with wave.open(str(source), 'wb') as target:
            target.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            target.writeframes(bytes(128))
        for language, text, alias in (('hi', 'नमस्ते दुनिया', ' HI_in '), ('ur', 'السلام علیکم', 'UR-pk')):
            model = root / language
            model.mkdir()
            paths = []
            class FakeRecognizer:
                def __init__(self, model, rate):
                    assert rate == 16000
                def AcceptWaveform(self, data):
                    return False
                def FinalResult(self):
                    return json.dumps({'text': text}, ensure_ascii=False)
            fake = SimpleNamespace(Model=lambda path: paths.append(path), KaldiRecognizer=FakeRecognizer)
            with patch.dict(os.environ, {'VAZIR_KAAN_MODEL_' + language.upper(): str(model)}, clear=True), patch.object(importlib, 'import_module', return_value=fake):
                result = transcribe(source, language=alias)
                assert result['text'] == text and result['language'] == language
                assert paths == [str(model)]
        for language in ('fr', '', None, True, 'urdu'):
            with patch.object(importlib, 'import_module') as load:
                try:
                    transcribe(source, language=language)
                except ValueError:
                    pass
                else:
                    raise AssertionError('unsupported language')
                load.assert_not_called()
        with patch.dict(os.environ, {'VAZIR_KAAN_MODEL_EN': str(root)}, clear=True):
            try:
                transcribe(source, language='ur')
            except RuntimeError:
                pass
            else:
                raise AssertionError('silently used wrong-language environment model')
    print('vazir_kaan v2: PASS (Hindi/Urdu Unicode, local language models, aliases/failures)')


def _speaker_module():
    """Load the existing Bijli-authored voice subsystem only when requested."""
    from importlib.util import module_from_spec, spec_from_file_location
    path = Path(__file__).resolve().parents[1] / 'voice' / 'vazir_voice.py'
    spec = spec_from_file_location('_kaan_bijli_voice', path)
    if spec is None or spec.loader is None:
        raise RuntimeError('local Vazir voice subsystem unavailable')
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _spoken_transcript(text):
    import re
    import unicodedata
    # Recognition is data: never promote spoken control syntax into voice tags,
    # chapter directories, emphasis or spelling commands automatically.
    text = unicodedata.normalize('NFKC', text).strip()
    if not text or len(text) > 1000:
        raise ValueError('speaking bridge requires 1..1000 transcript characters')
    if any(c in '[]*' for c in text) or re.search(r'(?<!\w)spell:', text, re.I):
        raise ValueError('recognized voice-control markup requires explicit manual review')
    return text


def listen_and_speak(path, output, *, model=None, language='en', speed='normal', tones=False):
    """Recognize a file with Kaan, echo plain text through Bijli/Vazir voice.

    CLI: echo INPUT.wav OUTPUT.wav --language ur --model /local/ur-model
    Optional --tones bypasses speech engines. Otherwise the existing optional
    local Piper/eSpeak-to-tones fallback is used. No microphone, assistant/LLM,
    network or demo is started. This echoes words; it does not answer them.
    New output only; no input overwrite. Empty/excessive/control-marked text
    fails before synthesis/output, as do invalid language/speed settings.
    """
    language = _language(language)
    if speed not in ('slow', 'normal', 'fast') or not isinstance(tones, bool):
        raise ValueError('use slow/normal/fast speed and a boolean tones flag')
    output = Path(output)
    if output.resolve() == Path(path).resolve():
        raise ValueError('recognition input and speech output must differ')
    if output.exists() or output.is_symlink():
        raise FileExistsError('speech output already exists')
    result = transcribe(path, model=model, language=language)
    text = _spoken_transcript(result['text'])
    speaker = _speaker_module()
    speaker.write_wav(text, output, voice=None if tones else language, speed=speed)
    return {'recognition': result, 'output': str(output), 'speaker': 'Bijli/Vazir voice',
            'voice': language, 'mode': 'tones' if tones else 'local-speech-or-tones'}


def _bridge_selftest():
    from tempfile import TemporaryDirectory
    from types import SimpleNamespace
    from unittest.mock import patch, Mock
    import sys
    with TemporaryDirectory() as directory:
        root = Path(directory)
        source, output = root / 'input.wav', root / 'echo.wav'
        source.write_bytes(b'not opened by mocked recognition')
        for language, text in (('en', 'hello'), ('hi', 'नमस्ते'), ('ur', 'السلام علیکم')):
            writer = Mock()
            recognized = {'text': text, 'language': language, 'engine': 'vosk'}
            with patch(__name__ + '.transcribe', return_value=recognized) as hear, patch(__name__ + '._speaker_module', return_value=SimpleNamespace(write_wav=writer)):
                result = listen_and_speak(source, output, language=language, speed='slow')
                hear.assert_called_once_with(source, model=None, language=language)
                writer.assert_called_once_with(text, output, voice=language, speed='slow')
                assert result['recognition'] == recognized
                assert result['speaker'] == 'Bijli/Vazir voice'
        writer = Mock()
        with patch(__name__ + '.transcribe', return_value={'text': 'hello'}), patch(__name__ + '._speaker_module', return_value=SimpleNamespace(write_wav=writer)):
            listen_and_speak(source, output, tones=True)
            assert writer.call_args.kwargs['voice'] is None
        for text in ('', '   ', 'x' * 1001, '[chapter 1] hello', '［whisper］ hello', '*hello*', 'spell: AB'):
            with patch(__name__ + '.transcribe', return_value={'text': text}), patch(__name__ + '._speaker_module') as speaker:
                try:
                    listen_and_speak(source, output)
                except ValueError:
                    pass
                else:
                    raise AssertionError('unsafe/empty transcript accepted')
                speaker.assert_not_called()
                assert not output.exists()
        for options in ({'language': 'bad'}, {'speed': 'quick'}, {'tones': 'yes'}):
            with patch(__name__ + '.transcribe') as hear:
                try:
                    listen_and_speak(source, output, **options)
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid bridge setting')
                hear.assert_not_called()
        output.write_bytes(b'keep')
        with patch(__name__ + '.transcribe') as hear:
            for target in (source, output):
                try:
                    listen_and_speak(source, target)
                except (ValueError, FileExistsError):
                    pass
                else:
                    raise AssertionError('overwrote bridge file')
            hear.assert_not_called()
        assert output.read_bytes() == b'keep'
        # Import interoperability only: no synthesis/demo rendering.
        assert callable(_speaker_module().write_wav)
    print('vazir_kaan v3: PASS (Kaan/Bijli voice bridge, Unicode, mocked speech, safety/failures)')


def selftest():
    _bridge_selftest()
    _language_selftest()
    from tempfile import TemporaryDirectory
    from types import SimpleNamespace
    from unittest.mock import patch
    import struct

    with TemporaryDirectory() as directory:
        root = Path(directory)
        source = root / 'input.wav'
        def write(*, channels=1, width=2, rate=16000, frames=12000):
            with wave.open(str(source), 'wb') as target:
                target.setparams((channels, width, rate, 0, 'NONE', 'not compressed'))
                target.writeframes(bytes(channels * width * frames))
        write()
        calls = []
        class FakeRecognizer:
            def __init__(self, model, rate):
                calls.append(('recognizer', rate))
                self.count = 0
            def AcceptWaveform(self, data):
                self.count += 1
                assert isinstance(data, bytes) and len(data) % 2 == 0
                return self.count == 1
            def Result(self):
                return '{"text":" hello "}'
            def FinalResult(self):
                return '{"text":"world"}'
        fake = SimpleNamespace(Model=lambda path: calls.append(('model', path)), KaldiRecognizer=FakeRecognizer)
        with patch.object(importlib, 'import_module', return_value=fake) as load:
            result = transcribe(source, model=root)
            assert result['text'] == 'hello world' and result['language'] == 'en'
            assert result['sample_rate'] == 16000 and result['duration_seconds'] == 0.75
            load.assert_called_once_with('vosk')
            assert calls[1] == ('recognizer', 16000)
        with patch.dict(os.environ, {'VAZIR_KAAN_MODEL_EN': str(root)}), patch.object(importlib, 'import_module', return_value=fake):
            assert transcribe(source)['text'] == 'hello world'
        with patch.object(importlib, 'import_module', side_effect=ImportError):
            try:
                transcribe(source, model=root)
            except RuntimeError:
                pass
            else:
                raise AssertionError('missing engine accepted')
        with patch.object(importlib, 'import_module', return_value=SimpleNamespace(Model=lambda p: (_ for _ in ()).throw(RuntimeError('model failure')))):
            try:
                transcribe(source, model=root)
            except RuntimeError:
                pass
            else:
                raise AssertionError('engine failure accepted')
        for raw in ('{', '[]', '{}', '{"text":3}', '{"text":"bad\\u0000text"}', json.dumps({'text': 'x' * (MAX_TEXT + 1)})):
            try:
                _text_result(raw)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid engine output')
        assert _text_result('{"text":"   "}') == ''
        for options in ({'channels': 2}, {'width': 1}, {'rate': 4000}, {'frames': 0}):
            write(**options)
            with patch.object(importlib, 'import_module') as load:
                try:
                    transcribe(source, model=root)
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid audio')
                load.assert_not_called()
        source.write_bytes(b'RIFF')
        try:
            transcribe(source, model=root)
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete WAV accepted')
        write()
        with patch.dict(os.environ, {}, clear=True):
            for model in (None, root / 'missing'):
                try:
                    transcribe(source, model=model)
                except RuntimeError:
                    pass
                else:
                    raise AssertionError('missing model accepted')
        try:
            transcribe(source, engine='remote')
        except ValueError:
            pass
        else:
            raise AssertionError('remote engine accepted')
    print('vazir_kaan v1: PASS (mocked offline engine, chunks, messy/empty, malformed and failure paths)')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    commands = parser.add_subparsers(dest='command')
    listen = commands.add_parser('transcribe')
    listen.add_argument('path')
    listen.add_argument('--model')
    listen.add_argument('--language', default='en', help='en, hi or ur; matching local model required')
    echo = commands.add_parser('echo')
    echo.add_argument('path')
    echo.add_argument('output')
    echo.add_argument('--model')
    echo.add_argument('--language', default='en')
    echo.add_argument('--speed', choices=('slow', 'normal', 'fast'), default='normal')
    echo.add_argument('--tones', action='store_true')
    args = parser.parse_args()
    if args.test and args.command is None:
        selftest()
        return
    if args.test or args.command is None:
        parser.error('choose --test, transcribe or echo')
    try:
        if args.command == 'echo':
            result = listen_and_speak(args.path, args.output, model=args.model, language=args.language,
                                      speed=args.speed, tones=args.tones)
        else:
            result = transcribe(args.path, model=args.model, language=args.language)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
