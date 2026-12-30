"""Offline, approximate Hindi/Hinglish/English phoneme tokens and audible WAV cues.


  python3 vazir_voice.py tokens "Hello नमस्ते"
  python3 vazir_voice.py wav "Hello नमस्ते" greeting.wav
  python3 vazir_voice.py wav "السلام علیکم" greeting.wav --voice ur
  python3 vazir_voice.py wav "Hello" cues.wav --tones
  python3 vazir_voice.py suno recording.wav
  python3 vazir_voice.py trim recording.wav clip.wav --start 1 --end 3
  python3 vazir_voice.py normalize recording.wav normalized.wav
  python3 vazir_voice.py --test


v20 adds line-local [question] with a bounded rising tail pitch on speech or
tones. Tail resampling couples pitch and duration; silence remains literal.
No downloads or demo renders; offline mocked engine and failure tests.

v19 adds [angry] for harsh, faster, higher-pitched, louder delivery via
pitch/rate/gain (Piper), parameters (eSpeak), or approximate tones.
v18 adds [happy] for faster, brighter, slightly higher-pitched delivery.
All four line-local delivery tags switch/reset consistently; offline mocked
selftests cover Piper, eSpeak, tones and invalid input. No demo renders.

v17 adds [sad] for softer, slower, lower-pitched delivery; switches with
[shout]/[whisper] and resets at newline. Piper rate/pitch/gain, eSpeak
parameters and deterministic tone approximations are covered by mocked tests.
No new arguments, dependencies, downloads or demo renders.

v16 adds [shout] for the rest of a line, switching with [whisper]; newline
restores normal voice. Shout raises bounded pitch/gain in Piper, eSpeak
amplitude/pitch, and tone pitch/gain. Empty/malformed tags fail before I/O.
No new dependencies, public arguments or demo renders.

v15 adds natural phrase prosody without changing public arguments or tokens.
Piper clauses use bounded comma/stop/question silences, a gentle stress arch
and a soft breath-like release (not recorded breath or added noise). Tones
approximate this contour; eSpeak keeps its native punctuation/stress prosody.
Custom pauses remain literal seconds; whisper/character/emphasis still compose.
Offline stdlib core, optional local engines, no runtime downloads. --test mocks
engines; real voice quality requires a separate listening check. No demo here.

v14 prefers optional local Piper for spoken WAVs, then eSpeak NG, then tones.
Install piper-tts separately. Put the ONNX model and matching .onnx.json
side by side and set VAZIR_PIPER_MODEL_UR (or VAZIR_PIPER_MODEL_HI or
VAZIR_PIPER_MODEL_EN) to the local .onnx path. For Urdu, try
ur_PK-aegis_female-medium. No downloads occur at runtime. Whisper is a
quieter, lower-pitched approximation. --tones still bypasses speech engines.

v13 adds Urdu/Hindi letter-by-letter spell: alongside ASCII spelling.
Example: wav "spell: ابپ" letters.wav --voice ur (alif be pe).
Hindi vowel signs, halant and nukta are named explicitly; Urdu harakat,
tatweel and join controls are ignored inside named words. Decimal digits
use English digit names. Unsupported targets and mark-only targets fail
before audio/I/O. Script punctuation stays outside spelling. Normal text,
interfaces, offline stdlib and optional eSpeak/tone fallback are unchanged.

v12 adds [whisper] for the rest of its line (a newline restores normal voice).
Example: wav "Hello [whisper] secret" secret.wav --voice en.
Labels are NFKC/case-insensitive, omitted from tokens, and must precede spoken
text. Put labels outside emphasis spans. Speech uses reduced volume and pitch;
fallback uses softer, shorter cues. Character/chapter, speed, pronunciation,
spelling and literal pause support remain available. No new public arguments,
network or dependencies. Malformed/empty whisper labels fail before audio/I/O.

v11 adds custom silence anywhere: [pause 2], [pause 0.5s], [pause 250ms].
Bare values and s/seconds mean seconds. Labels are case-insensitive/NFKC.
Literal durations do not scale with speed; punctuation pauses remain separate.
Leading/trailing/adjacent labels work with characters, chapters, emphasis,
spelling and pronunciations. Tokens omit labels. Each pause is 0..60 seconds,
total at most 120 seconds per chunk. Invalid/unfinished labels and pause-only
input fail before audio/output files. Existing text/path interface unchanged.
Offline stdlib only, optional eSpeak NG with deterministic tone fallback.

v10 adds spell: WORD for one ASCII alphanumeric token (NFKC/case-insensitive).
Example: wav "spell: Hyderabad" spelling.wav --voice en; phone: "spell: 012345".
Letters use English letter names, digits are separate English digit names;
spaces separate names in speech and deterministic tone cues. Punctuation stays.
Multiple directives and *spell: word* emphasis work with characters/chapters.
Pronunciation dictionaries do not rewrite explicit spelling targets. Empty,
unsupported characters, formatted phone targets (remove +/hyphens/spaces first), and excessive
expansion fail before audio/I/O. Normal unmarked text is unchanged. No new
arguments, dependencies, network or changes to Vazir's text/path interface.

v9 adds explicit *word* emphasis (CAPS stays case-insensitive as before).
Example: wav "Hello *dost*!" greeting.wav --voice en (or --tones).
Star-delimited spoken words use eSpeak SSML loud/high prosody; fallback cues
are 30% longer and louder. Spaces inside a span are allowed, but punctuation,
newlines, nested/empty or unfinished stars fail before audio/output files.
Chapter spans must fit one bounded chunk. Public tokens omit the star markers;
text/path, speed, character, pronunciation and chapter interfaces are unchanged.
Unmarked audio keeps the old path. Offline stdlib only; no network.

v8 adds optional custom pronunciations before speech or tone rendering.
Python: synthesize("Hyderabad", pronunciations={"Hyderabad": "Haidarabad"});
write_wav/write_chapters/tokenize accept the same optional keyword. Existing
Vazir text/path calls remain unchanged. CLI wav --pronunciations DICTIONARY
accepts an inline JSON object, e.g. '{"Hyderabad":"Haidarabad"}'.
Up to 100 entries; single-word keys and spoken-word values (letters/marks/spaces),
200 characters each. NFKC/case-insensitive whole words, one pass, no cascading;
character/chapter labels are protected. Empty dictionaries preserve behavior.
Malformed/incomplete dictionaries or excessive expansion fail before audio/I/O.
Offline stdlib only; optional eSpeak and deterministic tones stay unchanged.

v7 adds chapter WAV directories through the existing write_wav(text, path) route:
  wav "[chapter 1] Hello!\n[chapter 2] [budha] Goodbye!" chapters --tones
Use actual newlines. Labels are case-insensitive, standalone or before text;
positive unique chapter numbers (1..9999) name chapter-N.wav in PATH (a directory).
No combined WAV is made. Plain text still writes the same single WAV as before.
To regenerate only one chapter: wav TEXT chapters --chapter 2 --replace.
Python: write_chapters(TEXT, directory, chapter=2, replace=True); write_wav
accepts the same optional chapter/replace keywords. No other chapter is rendered
or changed. Without --replace existing files fail; replace requires --chapter.
Vazir's unchanged text/path interface accepts chapter scripts and returns PATH,
now the chapter directory. tokenize/synthesize remain the single-WAV/token APIs.
Chapter scripts allow 100,000 characters before/after NFKC normalization, words
up to 800 characters; chunks still obey the existing 1,000-character expansion
limit. Blank lines are ignored. Empty/duplicate/malformed labels, preamble text,
invalid character tags/numbers and tokenless chunks fail before audio or files.
Chunk boundaries add normal line-join prosody; no seamless audiobook guarantee.
Each chapter has a consistent WAV format, with per-chapter tone fallback for
mixed speech formats. I/O failure may leave earlier completed chapter files.
Offline, stdlib only; no models/network. Tests include mocked failure/fallback.

v6 adds line voices: wav "[narrator] Hello!\n[budha] Namaste!\n[bachcha] Hi!" story.wav.
Use actual newlines between lines. Labels are case-insensitive; blank lines are
ignored, untagged lines use narrator. Unknown/incomplete/empty labels fail.
Presets: narrator pitch 50/normal, budha 30/slow, bachcha 75/fast.
Non-normal --speed overrides preset speed for all lines. Pitch uses eSpeak -p
or tone frequency scaling; these are stylized cues, not cloned voices.
No new CLI options or dependencies; tagged text also works through Vazir's
existing voice text/path route. Unmarked text and tokenize stay unchanged.
Mixed engine/fallback formats rerender the complete story as tones.

v5 adds punctuation pauses and slow/normal/fast speed control.
Use wav TEXT PATH --speed slow (also normal/fast); Python synthesize/write_wav
accept keyword-only speed, default normal. Invalid speed raises ValueError.
Speech delegates punctuation to offline eSpeak NG, using 120/175/240 words/min;
normal retains the engine default. Tone fallback inserts 180/360/440 ms pauses
for comma/stop/question; repeated marks use the longest pause. Speed scales
tone and pause duration, keeping pitch. Token API is unchanged.
v4 expands numbers/dates before speech and tone rendering (stdlib only).
Auto detects Hindi/Urdu scripts, otherwise English; --voice hi/ur selects
Roman Hindi/Urdu number cues (15 -> pandrah; 2026 -> do hazaar chhabbis).
Dates: YYYY-MM-DD or day-first DD/MM/YYYY / DD-MM-YYYY, validated calendar;
invalid/incomplete numeric dates raise ValueError. Numeric punctuation grouping
and alphanumeric identifiers are left uninterpreted. No new dependencies.
Input is Unicode text (at most 1,000 characters before/after expansion).
Tokens are JSON on stdout. WAV uses optional offline eSpeak NG speech with
Hindi (hi), Urdu (ur), or English (en); auto detects script, not language.
Use --voice hi for Roman Hindi or --voice ur for Roman Urdu. If the engine
is unavailable or fails, use the original mono 16-bit PCM tones at 16 kHz
using approximate Roman cues for Urdu script. --tones forces v1. No recognition.
Unsupported characters are boundaries; empty/tokenless input raises ValueError.
Non-string input raises TypeError. CLI errors exit nonzero; WAV files are never
overwritten. Offline WAV analysis supports integer PCM (8/16/24/32-bit, up to 8 channels,
64 MiB). suno emits JSON duration, RMS/peak loudness and silence segments;
trim/normalize create new WAV files. No transcription. Invalid/truncated WAV
raises ValueError; missing/existing paths raise OSError. No network, models or audio device. The Python API defaults
to v1 tones; pass voice="auto", "hi", "ur", or "en" to opt into speech.
"""


import argparse
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import unicodedata
import wave
from pathlib import Path
from tempfile import TemporaryDirectory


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




def _normalize(text):
    if not isinstance(text, str):
        raise TypeError('text must be str')
    if len(text) > LIMIT:
        raise ValueError('text exceeds 1,000 characters')
    text = unicodedata.normalize('NFKC', text).lower()
    if len(text) > LIMIT:
        raise ValueError('normalized text exceeds 1,000 characters')
    return text




# v11: explicit silence, independent of punctuation and speaking speed.
_PAUSE_TAG = re.compile(r'\[pause\b[^\]]*(?:\]|$)', re.I)


def _custom_parts(text):
    """Alternating text/seconds; validate all labels before any audio or I/O."""
    result, end, total = [], 0, 0.0
    for match in _PAUSE_TAG.finditer(text):
        label = re.fullmatch(r'\[pause[ \t]+([0-9]+(?:\.[0-9]+)?)[ \t]*(ms|s|seconds)?\]', match[0], re.I)
        if label is None:
            raise ValueError('use [pause 2], [pause 0.5s], or [pause 250ms]')
        seconds = float(label[1]) / (1000 if (label[2] or '').lower() == 'ms' else 1)
        total += seconds
        if not math.isfinite(seconds) or not 0 <= seconds <= 60 or total > 120:
            raise ValueError('pause must be 0..60 seconds; total at most 120 seconds per chunk')
        result.extend((text[end:match.start()], seconds))
        end = match.end()
    result.append(text[end:])
    return result


def _without_custom(text):
    return ''.join(part if isinstance(part, str) else ' ' for part in _custom_parts(text))


def _custom_audio(text, voice, speed, pitch, whisper=False):
    tokenize(text)  # validate entire utterance before starting an engine
    segments, current = [], ''
    for marked, part in _emphasis_parts(text):
        for fragment in _custom_parts(part):
            if isinstance(fragment, str):
                current += ('*' + fragment.strip() + '*' if marked and fragment.strip() else fragment)
            else:
                segments.extend((current, fragment))
                current = ''
    segments.append(current)
    selected = _voice_for(_without_custom(text), voice) if voice is not None else None

    def render(engine_voice):
        chunks, format_ = [], None
        for segment in segments:
            if not isinstance(segment, str) or not segment.strip():
                chunks.append(segment)
                continue
            if any(c.isalpha() for c in segment):
                data = synthesize(segment, voice=engine_voice, speed=speed,
                                  _pitch=pitch, _lines=False, _whisper=whisper)
                with wave.open(io.BytesIO(data), 'rb') as wav:
                    params = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate())
                    frames = wav.readframes(wav.getnframes())
                if format_ is not None and params != format_:
                    return None
                format_ = params
                chunks.append(frames)
            else:
                chunks.append(sum(max(_PAUSES[c] for c in m[0]) * 175 / _speed_value(speed)
                                  for m in re.finditer(r'[,،.۔?؟।]+', segment)))
        if format_ is None:
            raise ValueError('no supported text tokens')
        channels, width, rate = format_
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams((channels, width, rate, 0, 'NONE', 'not compressed'))
            for chunk in chunks:
                if isinstance(chunk, bytes):
                    wav.writeframesraw(chunk)
                elif isinstance(chunk, (int, float)):
                    silence = bytes([128]) if width == 1 else bytes(width)
                    wav.writeframesraw(silence * channels * round(rate * chunk))
        return output.getvalue()
    return render(selected) or render(None)


# Line-local delivery: False=normal, True=whisper, shout=loud, sad=soft/slow/low, happy=bright/fast/high.
# Keep the existing private whisper plumbing and public interface compatible.
_WHISPER_TAG = re.compile(r'\[(?:whisper|shout|sad|happy|angry|question)\b[^\]\n]*(?:\]|$)', re.I | re.M)


def _whisper_parts(text):
    parts = []
    for line in text.splitlines(keepends=True):
        end, quiet = 0, False
        for match in _WHISPER_TAG.finditer(line):
            if match[0].lower() not in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]'):
                raise ValueError('use [whisper], [shout], [sad], [happy] or [angry] followed by spoken text')
            fragment = line[end:match.start()]
            if quiet and not any(c.isalnum() for c in _without_custom(fragment)):
                raise ValueError('empty delivery section')
            parts.append((quiet, fragment))
            end, quiet = match.end(), ({'[shout]': 'shout', '[sad]': 'sad', '[happy]': 'happy', '[angry]': 'angry', '[question]': 'question'}.get(match[0].lower(), True))
        fragment = line[end:]
        if quiet and not any(c.isalnum() for c in _without_custom(fragment)):
            raise ValueError('empty delivery section')
        parts.append((quiet, fragment))
    return parts


def _without_whisper(text):
    return ''.join(part for _, part in _whisper_parts(text))


def _whisper_audio(text, voice, speed, pitch):
    parts = _whisper_parts(text)
    for _, part in parts:
        if any(c.isalpha() for c in _without_custom(part)):
            tokenize(part)  # every section validated before starting any engine
        else:
            _custom_parts(part)
            _emphasis_parts(part)
    selected = _voice_for(_without_whisper(text), voice) if voice is not None else None

    def render(engine_voice):
        chunks, format_ = [], None
        for quiet, part in parts:
            if any(c.isalpha() for c in _without_custom(part)):
                data = synthesize(part, voice=engine_voice, speed=speed,
                                  _pitch=pitch, _lines=False, _whisper=False if quiet == 'question' else quiet)
                if quiet == 'question':
                    data = _question_wav(data)
                with wave.open(io.BytesIO(data), 'rb') as wav:
                    params = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate())
                    frames = wav.readframes(wav.getnframes())
                if format_ is not None and params != format_:
                    return None
                format_ = params
                chunks.append(frames)
            else:
                seconds = sum(p for p in _custom_parts(part) if not isinstance(p, str))
                seconds += sum(max(_PAUSES[c] for c in m[0]) * 175 / _speed_value(speed)
                               for m in re.finditer(r'[,،.۔?؟।]+', part))
                chunks.append(seconds)
        if format_ is None:
            raise ValueError('no supported text tokens')
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            channels, width, rate = format_
            wav.setparams((*format_, 0, 'NONE', 'not compressed'))
            for chunk in chunks:
                silence = bytes([128]) if width == 1 else bytes(width)
                wav.writeframesraw(chunk if isinstance(chunk, bytes) else
                                   silence * channels * round(rate * chunk))
        return output.getvalue()
    return render(selected) or render(None)


# v4: deliberately bounded, deterministic speech text expansion (stdlib only).
_SMALL_EN = ('zero one two three four five six seven eight nine ten eleven twelve '
             'thirteen fourteen fifteen sixteen seventeen eighteen nineteen').split()
_SMALL_HI = ('shunya ek do teen chaar paanch chhah saat aath nau das gyarah barah terah chaudah pandrah solah satrah atharah unnis '
             'bees ikkis bais teis chaubis pachchis chhabbis sattais atthais untis '
             'tees ikattis battis taintis chauntis paintis chhattis saintis adtis untalis '
             'chalis iktalis bayalis taintalis chawalis paintalis chhiyalis saintalis adtalis unchas '
             'pachas ikyavan bavan tirpan chauvan pachpan chhappan sattavan atthavan unsath '
             'saath iksath baasath tirsath chaunsath painsath chhiyasath sadsath adsath unhattar '
             'sattar ikhattar bahattar tihattar chauhattar pachhattar chhihattar satattar athattar unasi '
             'assi ikyasi bayasi tirasi chaurasi pachasi chhiyasi sattasi atthasi navasi '
             'nabbe ikyanve baanve tiranve chauranve pachanve chhiyanve sattanve atthanve ninyanve').split()


def _voice_for(text, voice):
    if voice not in (None, 'auto', 'hi', 'ur', 'en'):
        raise ValueError('voice must be auto, hi, ur, or en')
    if voice not in (None, 'auto'):
        return voice
    if re.search(r'[؀-ۿ]', text):
        return 'ur'
    if re.search(r'[ऀ-ॿ]', text):
        return 'hi'
    # Roman Hindi/Urdu needs --voice hi/ur, just as speech did before v4.
    return 'en'


def _integer_words(n, language):
    if language == 'en':
        if n < 20:
            return _SMALL_EN[n]
        if n < 100:
            return ('twenty thirty forty fifty sixty seventy eighty ninety'.split()[n // 10 - 2]
                    + (' ' + _SMALL_EN[n % 10] if n % 10 else ''))
        scales = ((1000000000, 'billion'), (1000000, 'million'),
                  (1000, 'thousand'), (100, 'hundred'))
    else:
        if n < 100:
            return ('sifar' if language == 'ur' and n == 0 else _SMALL_HI[n])
        scales = ((10000000, 'crore'), (100000, 'lakh'), (1000, 'hazaar'), (100, 'sau'))
    for scale, word in scales:
        if n >= scale:
            return (_integer_words(n // scale, language) + ' ' + word
                    + (' ' + _integer_words(n % scale, language) if n % scale else ''))



# v10: explicit single-token spelling, expanded before numeric interpretation.
_SPELL = re.compile(r'(?<![\w])spell:[ \t]*([^\s*.,!?،؛؟।॥]+)?')
_LETTER_NAMES = dict(zip('abcdefghijklmnopqrstuvwxyz',
    'ay bee see dee ee eff gee aitch eye jay kay el em en oh pee cue ar ess tee you vee double-you ex why zee'.split()))


# Explicit script letter names; vowel signs are named, not transliterated.
_URDU_LETTERS = dict(zip(
    'اآأإٱبپتٹثجچحخدڈذرڑزژسشصضطظعغفقکكگلمنںوهھۃةؤیيئۓےء',
    'alif|alif madd|alif hamza|alif hamza|alif|be|pe|te|tte|se|jeem|che|bari he|khe|daal|ddaal|zaal|re|rre|ze|zhe|seen|sheen|suad|zuad|toe|zoe|ain|ghain|fe|qaaf|kaaf|kaaf|gaaf|laam|meem|noon|noon ghunna|wao|he|do chashmi he|he|te marbuta|wao hamza|ye|ye|ye hamza|bari ye hamza|bari ye|hamza'.split('|')))
_HINDI_LETTERS = dict(zip(
    'अआइईउऊऋॠऌॡऍऎएऐऑऒओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',
    'a|aa|i|ee|u|oo|ri|ree|li|lee|ae|e|e|ai|aw|o|o|au|ka|kha|ga|gha|nga|cha|chha|ja|jha|nya|tta|ttha|dda|ddha|nna|ta|tha|da|dha|na|pa|pha|ba|bha|ma|ya|ra|la|va|sha|ssha|sa|ha|lla'.split('|')))
_HINDI_LETTERS.update(dict(zip('ािीुूृॄॢॣॅॆेैॉॊोौंँः़्ऽ',
    'aa|i|ee|u|oo|ri|ree|li|lee|ae|e|e|ai|aw|o|o|au|anusvar|chandrabindu|visarg|halant|nukta|avagraha'.split('|'))))
_SCRIPT_LETTERS = dict(_URDU_LETTERS, **_HINDI_LETTERS)
_SPELL_MARKS = set('‌‍ـٰ') | {chr(n) for n in range(0x64b, 0x660)}


def _expand_spelling(text):
    def replace(match):
        names = []
        has_letter = False
        for c in match.group(1) or '':
            if c in _LETTER_NAMES:
                names.append(_LETTER_NAMES[c])
                has_letter = True
            elif c in _SCRIPT_LETTERS:
                names.append(_SCRIPT_LETTERS[c])
                has_letter |= unicodedata.category(c).startswith('L')
            elif c.isdecimal():
                names.append(_SMALL_EN[unicodedata.decimal(c)])
                has_letter = True
            elif c not in _SPELL_MARKS:
                raise ValueError('spell: requires letters or compact decimal digits')
        if not has_letter:
            raise ValueError('spell: requires a word or compact phone number')
        return ' '.join(names)
    result = _SPELL.sub(replace, text)
    if len(result) > LIMIT:
        raise ValueError('spelling expansion exceeds 1,000 characters')
    return result


def expand_numbers(text, voice='auto'):
    """Expand decimal digits and dates before rendering; returns normalized text.

    Auto: script-based hi/ur, otherwise English; hi/ur words are Roman cues.
    ISO YYYY-MM-DD and day-first DD/MM/YYYY or DD-MM-YYYY dates use real
    calendar validation and cardinal day/month/year. Ambiguous slash dates
    are always day-first. Invalid/incomplete numeric dates fail closed.
    Signed integers, decimal fractions, Unicode decimal digits and leading
    zero identifiers work; >9 digits are read digit-by-digit. Grouped numbers,
    scientific notation and numbers glued to letters are not interpreted.
    Both original and expanded text must fit LIMIT. No I/O or external engine.
    """
    from datetime import date
    text = _normalize(text)
    if _WHISPER_TAG.search(text):
        _custom_parts(text)
        _whisper_parts(text)
        result = ''.join(part if i % 2 else expand_numbers(part, voice) if part.strip() else part
                         for i, part in enumerate(re.split('(' + _WHISPER_TAG.pattern + ')', text, flags=re.I | re.M)))
        if len(result) > LIMIT:
            raise ValueError('expanded text exceeds 1,000 characters')
        return result
    parts = _custom_parts(text)
    if len(parts) > 1:
        language = _voice_for(_without_custom(text), voice)
        result = ''.join(expand_numbers(part, language) if i % 2 == 0 else part
                         for i, part in enumerate(re.split('(' + _PAUSE_TAG.pattern + ')', text, flags=re.I)))
        if len(result) > LIMIT:
            raise ValueError('expanded text exceeds 1,000 characters')
        return result
    text = _expand_spelling(text)
    language = _voice_for(text, voice)
    text = ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)

    def number(raw):
        sign = ''
        if raw[:1] in ('-', '+'):
            sign = ({'en': 'minus', 'hi': 'minus', 'ur': 'minus'}[language]
                    if raw[0] == '-' else 'plus') + ' '
            raw = raw[1:]
        whole, dot, fraction = raw.partition('.')
        if len(whole) > 9 or (len(whole) > 1 and whole[0] == '0'):
            words = ' '.join(_integer_words(int(c), language) for c in whole)
        else:
            words = _integer_words(int(whole), language)
        if dot:
            words += (' point ' if language == 'en' else ' dashamlav ' if language == 'hi' else ' ashariya ')
            words += ' '.join(_integer_words(int(c), language) for c in fraction)
        return sign + words

    def replace(match):
        raw = match.group()
        if '/' in raw or '-' in raw[1:]:
            sep = '/' if '/' in raw else '-'
            parts = raw.split(sep)
            if len(parts) != 3 or not all(parts):
                raise ValueError('incomplete numeric date')
            if len(parts[0]) == 4 and sep == '-':
                year, month, day = map(int, parts)
            elif len(parts[2]) == 4:
                day, month, year = map(int, parts)
            else:
                raise ValueError('date requires four-digit year')
            date(year, month, day)
            months = ('january february march april may june july august september october november december'
                      if language == 'en' else
                      'janvari farvari march april mai june july agast sitambar aktubar navambar disambar').split()
            return number(str(day)) + ' ' + months[month - 1] + ' ' + number(str(year))
        return number(raw)

    # Match complete date-shaped runs first: never read half an invalid date.
    pattern = r'(?<![\w.,/+-])(?:[0-9]+(?:[/-][0-9]*)+|[+-]?[0-9]+(?:\.[0-9]+)?)(?![\w,/+-]|\.[0-9])'
    result = re.sub(pattern, replace, text)
    if len(result) > LIMIT:
        raise ValueError('expanded text exceeds 1,000 characters')
    return result


def _text_selftest():
    assert len(_SMALL_HI) == 100
    assert expand_numbers('15 2026', 'hi') == 'pandrah do hazaar chhabbis'
    assert expand_numbers('15 2026', 'ur') == 'pandrah do hazaar chhabbis'
    assert expand_numbers('15.') == 'fifteen.'
    assert expand_numbers('15 2026') == 'fifteen two thousand twenty six'
    assert expand_numbers('१५ ۲۰۲۶', 'hi') == 'pandrah do hazaar chhabbis'
    assert expand_numbers('2026-12-29') == 'twenty nine december two thousand twenty six'
    assert expand_numbers('29/12/2026', 'hi') == 'untis disambar do hazaar chhabbis'
    assert expand_numbers('29-02-2024', 'ur') == 'untis farvari do hazaar chaubis'
    assert expand_numbers('  -15 +2 001 1.05  ') == '  minus fifteen plus two zero zero one one point zero five  '
    assert expand_numbers('Hello नमस्ते!') == 'hello नमस्ते!'
    assert expand_numbers('v4 1,000 2e3') == 'v4 1,000 2e3'
    assert expand_numbers(expand_numbers('15')) == expand_numbers('15')
    assert tokenize('15') == tokenize('fifteen')
    for value, choice, error in [('31/02/2026', 'en', ValueError),
                                  ('2026-12-', 'hi', ValueError),
                                  ('15/08', 'ur', ValueError),
                                  ('2026-02-29', 'en', ValueError),
                                  ('15', 'xx', ValueError),
                                  (None, 'en', TypeError),
                                  ('9 ' * 500, 'en', ValueError)]:
        try:
            expand_numbers(value, choice)
        except error:
            pass
        else:
            raise AssertionError('expected text expansion rejection')
    print('vazir_voice v4 text: PASS (numbers, dates, Unicode, messy, incomplete, failures)')


# v9: explicit star-delimited emphasis; no change to unmarked utterances.
def _emphasis_parts(text):
    parts = text.split('*')
    if len(parts) % 2 == 0:
        raise ValueError('unfinished emphasis: use *word*')
    for marked in parts[1::2]:
        marked = _without_custom(marked)
        if (not marked.strip() or '\n' in marked or '\r' in marked
                or not any(c.isalpha() for c in marked)
                or any(not (c.isalpha() or c.isspace() or
                            unicodedata.category(c).startswith('M')) for c in marked)):
            raise ValueError('emphasis requires spoken words inside *stars*')
    return [(i % 2 == 1, part) for i, part in enumerate(parts)]


def tokenize(text, *, pronunciations=None):
    """Return spelling cues separated by <gap>; pronunciation is approximate."""
    text = apply_pronunciations(text, pronunciations)
    text = _without_custom(_without_whisper(expand_numbers(text))).translate(URDU_CUES)
    text = "".join(part for _, part in _emphasis_parts(text))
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




URDU_CUES = str.maketrans(dict(zip(
    'اآبپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگلمنںوہھءییےئؤةك',
    'a aa b p t tt s j ch h kh d dd z r rr z zh s sh s z t z a gh f q k g l m n n o h h a y y e y o h k'.split(),
)))



_SPEEDS = {'slow': 120, 'normal': 175, 'fast': 240}
_PAUSES = {',': 0.18, '،': 0.18, '.': 0.36, '۔': 0.36,
           '?': 0.44, '؟': 0.44, '।': 0.36}


def _speed_value(speed):
    if not isinstance(speed, str) or speed not in _SPEEDS:
        raise ValueError('speed must be slow, normal, or fast')
    return _SPEEDS[speed]


def _tone_tokens(text):
    # Keep the public tokenizer and its integration contract unchanged.
    _emphasis_parts(text)  # validate all markers before any rendering
    tokenize(text)  # reject tokenless input, even if it contains punctuation
    result = []
    for part in re.split(r'([,،.۔?؟।]+)', text):
        if not part:
            continue
        if all(char in _PAUSES for char in part):
            # One bounded pause for repeated/mixed punctuation, not one per mark.
            result.append('<pause:%s>' % max(_PAUSES[c] for c in part))
        else:
            if '*' not in text:
                try:
                    result.extend(tokenize(part))
                except ValueError:
                    pass
                continue
            for emphasized, fragment in _emphasis_parts(part):
                try:
                    cues = tokenize(fragment)
                except ValueError:
                    continue  # whole utterance validated; ignore unsupported fragments
                if fragment[:1].isspace() and result and not result[-1].startswith('<'):
                    result.append('<gap>')
                result.extend(('!' + t if emphasized and not t.startswith('<') else t)
                              for t in cues)
                if fragment[-1:].isspace():
                    result.append('<gap>')
    return result


def _prosody_selftest():
    from unittest.mock import patch

    def frames(text, speed='normal'):
        with wave.open(io.BytesIO(synthesize(text, speed=speed)), 'rb') as wav:
            return wav.getnframes()

    assert frames('hello', 'slow') > frames('hello') > frames('hello', 'fast')
    assert frames('hello, world') < frames('hello. world') < frames('hello? world')
    assert frames('hello???') == frames('hello?')
    assert frames('hello،') == frames('hello,')
    assert frames('hello؟') == frames('hello?')
    assert frames('  hello,  🙂 world?  ') > frames('hello world')
    assert frames('12.5') == frames('twelve point five')
    for value in ('', 'SLOW', 'turbo', None, True, 1, []):
        try:
            synthesize('hello', speed=value)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid speed accepted')
    for text in ('???', ' , . ', '2026-12-'):
        try:
            synthesize(text, speed='slow')
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete/tokenless input accepted')
    data = synthesize('hello')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = data
        for speed, rate in _SPEEDS.items():
            assert synthesize('hello, world?', voice='en', speed=speed) == data
            command = run.call_args.args[0]
            assert run.call_args.kwargs['input'] == b'hello, world?'
            if speed != 'normal':
                assert command[-2:] == ['-s', str(rate)]
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('hello, world?', voice='en', speed='slow') == synthesize('hello, world?', speed='slow')
    print('vazir_voice v5: PASS (pauses, speed, messy, incomplete, failures, speech fallback)')


# v6: line-oriented character presets; no speaker cloning or network.
_CHARACTERS = {'narrator': (50, 'normal'), 'budha': (30, 'slow'),
               'bachcha': (75, 'fast')}


def _story_lines(text, voice):
    text = _normalize(text)
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        character = 'narrator'
        if line.startswith('[') and not re.match(r'\[(?:pause|whisper|shout|sad|happy|angry|question)\b', line, re.I):
            match = re.fullmatch(r'\[([a-z]+)\]\s*(.+)', line)
            if match is None or match[1] not in _CHARACTERS:
                raise ValueError('expected [narrator], [budha], or [bachcha] and text')
            character, line = match.groups()
        line = expand_numbers(line, voice)
        tokenize(line)  # validate every line before starting an engine
        lines.append((character, line))
    if not lines:
        raise ValueError('empty story')
    if sum(len(line) for _, line in lines) > LIMIT:
        raise ValueError('expanded story exceeds 1,000 characters')
    return lines


def _story(text, voice, speed):
    return _render_story_lines(_story_lines(text, voice), voice, speed)


def _render_story_lines(lines, voice, speed):
    def render(selected_voice):
        parts, format_ = [], None
        for character, line in lines:
            pitch, preset_speed = _CHARACTERS[character]
            data = synthesize(line, voice=selected_voice,
                              speed=preset_speed if speed == 'normal' else speed,
                              _pitch=pitch, _lines=False)
            with wave.open(io.BytesIO(data), 'rb') as wav:
                current = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate())
                if format_ is not None and current != format_:
                    return None
                format_ = current
                parts.append(wav.readframes(wav.getnframes()))
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams((*format_, 0, 'NONE', 'not compressed'))
            wav.writeframes(b''.join(parts))
        return output.getvalue()

    # Mixed speech/fallback sample rates must never be joined incorrectly.
    data = render(voice)
    return data if data is not None else render(None)


def _character_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def frames(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.getnframes()

    text = '[narrator] Hello!\n[budha] Hello!\n[bachcha] Hello!'
    data = synthesize(text)
    assert data == synthesize(text)
    pieces = [synthesize('hello!', speed=s, _pitch=p)
              for p, s in _CHARACTERS.values()]
    assert frames(data) == sum(frames(p) for p in pieces)
    assert frames(pieces[1]) > frames(pieces[0]) > frames(pieces[2])
    assert synthesize('hello', _pitch=30) != synthesize('hello', _pitch=75)
    assert _story_lines(' \n [BUDHA] 15! \n\nhello ', 'hi') == [
        ('budha', 'pandrah!'), ('narrator', 'hello')]
    for bad in ('[budha]', '[budha', '[unknown] hello', '[bachcha] ???',
                '[budha] 2026-12-', '[narrator] ' + 'a' * LIMIT):
        try:
            synthesize(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('expected story rejection')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize(text, voice='auto') == data
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = synthesize('hello')
        synthesize(text, voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert [c[c.index('-p') + 1] for c in commands] == ['50', '30', '75']
        assert [c[c.index('-s') + 1] for c in commands] == ['175', '120', '240']
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize(text, voice='en') == data
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'story.wav'
        write_wav(text, path)
        assert path.read_bytes() == data
        try:
            write_wav(text, path)
        except FileExistsError:
            pass
        else:
            raise AssertionError('overwrote story')
    print('vazir_voice v6: PASS (characters, pitch, speed, messy, incomplete, failures, fallback)')


def synthesize(text, *, voice=None, speed='normal', _pitch=None, _lines=True, pronunciations=None, _whisper=False):
    text = apply_pronunciations(text, pronunciations)
    rate = _speed_value(speed)
    """Return WAV bytes without touching disk; invalid input fails before rendering."""
    if _lines and isinstance(text, str) and any(line.lstrip().startswith('[') and not re.match(r'\[(?:pause|whisper|shout|sad|happy|angry|question)\b', line.lstrip(), re.I) for line in text.splitlines()):
        return _story(text, voice, speed)
    text = expand_numbers(text, voice)
    if _WHISPER_TAG.search(text):
        return _whisper_audio(text, voice, speed, _pitch)
    if len(_custom_parts(text)) > 1:
        return _custom_audio(text, voice, speed, _pitch, _whisper)
    if voice is not None:
        speech = _speech(text, voice, speed=speed, pitch=_pitch, whisper=_whisper)
        if speech is not None:
            return speech
        text = _normalize(text).translate(URDU_CUES)
    tokens = _tone_tokens(text)
    bank = {}
    for key in dict.fromkeys(tokens):
        emphasized = key.startswith('!')
        token = key[1:] if emphasized else key
        if token.startswith('<pause:'):
            bank[token] = bytes(2 * round(RATE * float(token[7:-1]) * 175 / rate))
            continue
        if token == '<gap>':
            bank[token] = bytes(2 * round(640 * 175 / rate))
            continue
        voiced = token in {'a', 'aa', 'i', 'ee', 'u', 'oo', 'e', 'ai', 'o', 'au', 'ri', 'uh'}
        length = round((1120 if voiced else 640) * 175 / rate * (1.3 if emphasized else 1) * (0.65 if _whisper is True else 1.25 if _whisper == 'sad' else 0.75 if _whisper == 'angry' else 0.85 if _whisper == 'happy' else 1))
        frequency = 180 + sum((i + 1) * ord(c) for i, c in enumerate(token)) % 380
        tone_pitch = max(0, (50 if _pitch is None else _pitch) - 20) if _whisper is True else min(99, (50 if _pitch is None else _pitch) + 15) if _whisper == 'shout' else max(0, (50 if _pitch is None else _pitch) - 15) if _whisper == 'sad' else min(99, (50 if _pitch is None else _pitch) + 20) if _whisper == 'angry' else min(99, (50 if _pitch is None else _pitch) + 10) if _whisper == 'happy' else _pitch
        if tone_pitch is not None:
            frequency *= 2 ** ((tone_pitch - 50) / 50)
        signal = bytearray(2 * length)
        for j in range(length):
            phase = math.tau * frequency * j / RATE
            envelope = min(1.0, j / 96, (length - 1 - j) / 96)
            sample = (9500 if emphasized else 6500) * (0.25 if _whisper is True else 1.65 if _whisper == 'shout' else 0.55 if _whisper == 'sad' else 1.85 if _whisper == 'angry' else 1.15 if _whisper == 'happy' else 1) * envelope * (math.sin(phase) + 0.25 * math.sin(2 * phase))
            struct.pack_into('<h', signal, 2 * j, int(sample))
        bank[key] = signal
    output = io.BytesIO()
    with wave.open(output, 'wb') as wav:
        wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        wav.writeframes(_natural_tones(tokens, bank))
    return output.getvalue()




def _breath_pcm(pcm):
    """Bounded deterministic stress arch and soft release; mono signed 16-bit PCM.

    No noise, random state, new silence, or time stretching: explicit pauses,
    speed, character pitch and whisper gain retain their existing meanings.
    """
    count = len(pcm) // 2
    output = bytearray(len(pcm))
    for i, (sample,) in enumerate(struct.iter_unpack('<h', pcm)):
        position = i / max(1, count - 1)
        gain = (0.86 + 0.14 * math.sin(math.pi * position))
        gain *= 1 - 0.18 * position ** 6
        struct.pack_into('<h', output, i * 2, round(sample * gain))
    return bytes(output)


def _natural_tones(tokens, bank):
    """Reset the stress/release contour at punctuation, never alter silence."""
    chunks, phrase = [], bytearray()
    for token in tokens:
        if token.startswith('<pause:'):
            chunks.extend((_breath_pcm(phrase), bank[token]))
            phrase.clear()
        else:
            phrase.extend(bank[token])
    chunks.append(_breath_pcm(phrase))
    return b''.join(chunks)


def _natural_parts(parts):
    """Piper phrase text or silence seconds; coalesce mixed punctuation runs."""
    for marked, text in parts:
        for part in re.split(r'([,،.۔?؟।]+)', text):
            if part and all(c in _PAUSES for c in part):
                yield False, max(_PAUSES[c] for c in part)
            elif part.strip():
                yield marked, part


def _neural(parts, voice, rate, pitch, whisper):
    """Use only explicitly configured local Piper models; never download."""
    model = os.environ.get('VAZIR_PIPER_MODEL_' + voice.upper())
    engine = shutil.which('piper') if model else None
    if not engine:
        return None
    try:
        model = Path(model).expanduser().resolve()
        config = Path(str(model) + '.json')
        if not (model.is_file() and config.is_file()):
            return None
        frames = bytearray()
        with TemporaryDirectory(prefix='vazir-piper-') as directory:
            output = Path(directory) / 'speech.wav'
            for marked, part in _natural_parts(parts):
                if isinstance(part, (int, float)):
                    frames.extend(bytes(2 * round(22050 * part * 175 / rate)))
                    continue
                if not part.strip():
                    continue
                shift = 2 ** (((50 if pitch is None else pitch) - 50 +
                               (5 if marked else 0) - (12 if whisper is True else -15 if whisper == 'shout' else 15 if whisper == 'sad' else -20 if whisper == 'angry' else -10 if whisper == 'happy' else 0)) / 100)
                subprocess.run([engine, '--model', str(model), '--config', str(config),
                                '--output_file', str(output), '--length_scale',
                                str(175 / rate * shift)],
                               input=(part.strip() + '\n').encode('utf-8'),
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               check=True, timeout=30)
                with wave.open(str(output), 'rb') as source:
                    hz = source.getframerate()
                    count = source.getnframes()
                    if (source.getnchannels(), source.getsampwidth()) != (1, 2) or not 0 < count <= hz * 600:
                        return None
                    pcm = source.readframes(count)
                    if len(pcm) != 2 * count:
                        return None
                output.unlink()
                pcm = _breath_pcm(pcm)
                samples = struct.unpack('<' + str(count) + 'h', pcm)
                step = hz * shift / 22050
                gain = (1.22 if marked else 1) * (0.25 if whisper is True else 1.65 if whisper == 'shout' else 0.55 if whisper == 'sad' else 1.85 if whisper == 'angry' else 1.15 if whisper == 'happy' else 1)
                for i in range(max(1, round(count / step))):
                    at = min(count - 1, i * step)
                    left = int(at)
                    sample = samples[left] + (at - left) * (samples[min(left + 1, count - 1)] - samples[left])
                    frames.extend(struct.pack('<h', max(-32768, min(32767, round(gain * sample)))))
        if not frames:
            return None
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
            wav.writeframes(frames)
        return output.getvalue()
    except (OSError, subprocess.SubprocessError, wave.Error, EOFError, ValueError):
        return None


def _neural_selftest():
    from unittest.mock import patch
    with TemporaryDirectory() as directory:
        model = Path(directory) / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_UR': str(model)}), patch.object(shutil, 'which', return_value='piper'):
            def render(args, **kwargs):
                assert kwargs['input'].decode() == 'سلام\n'
                with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                    wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
                    wav.writeframes(struct.pack('<h', 1000) * 100)
            with patch.object(subprocess, 'run', side_effect=render) as runner:
                data = _speech('سلام', 'auto')
                with wave.open(io.BytesIO(data), 'rb') as wav:
                    assert wav.getnframes() == 100
                assert runner.call_count == 1
            with patch.object(subprocess, 'run', side_effect=subprocess.TimeoutExpired('piper', 30)):
                assert _neural([(False, 'سلام')], 'ur', 175, None, False) is None
            model.unlink()
            assert _neural([(False, 'سلام')], 'ur', 175, None, False) is None


def _speech(text, voice, *, speed='normal', pitch=None, whisper=False):
    rate = _speed_value(speed)
    text = _normalize(text)
    if voice not in ('auto', 'hi', 'ur', 'en'):
        raise ValueError('voice must be auto, hi, ur, or en')
    if not any(char.isalpha() for char in text):
        raise ValueError('no supported text tokens')
    if voice == 'auto':
        if re.search(r'[؀-ۿ]', text):
            voice = 'ur'
        elif re.search(r'[ऀ-ॿ]', text):
            voice = 'hi'
        else:
            voice = 'en'
    parts = _emphasis_parts(text)
    if whisper == 'sad':
        rate = max(1, round(rate * 0.8))
    elif whisper == 'angry':
        rate = max(1, round(rate / 0.75))
    elif whisper == 'happy':
        rate = max(1, round(rate / 0.85))
    neural = _neural(parts, voice, rate, pitch, whisper)
    if neural is not None:
        return neural
    markup = '*' in text
    if markup:
        from html import escape
        text = ''.join('<prosody volume="loud" pitch="high">' + escape(part) +
                       '</prosody>' if marked else escape(part)
                       for marked, part in parts)
    if whisper == 'shout':
        pitch = min(99, (50 if pitch is None else pitch) + 15)
    elif whisper == 'sad':
        pitch = max(0, (50 if pitch is None else pitch) - 15)
    elif whisper == 'angry':
        pitch = min(99, (50 if pitch is None else pitch) + 20)
    elif whisper == 'happy':
        pitch = min(99, (50 if pitch is None else pitch) + 10)
    elif whisper:
        pitch = max(0, (50 if pitch is None else pitch) - 20)
    engine = shutil.which('espeak-ng')
    if engine is None:
        return None
    try:
        result = subprocess.run(
            [engine, '-v', voice, '--stdout', '--stdin'] + (['-a', '200'] if whisper == 'shout' else ['-a', '55'] if whisper == 'sad' else ['-a', '200'] if whisper == 'angry' else ['-a', '115'] if whisper == 'happy' else ['-a', '25'] if whisper else []) + (['-m'] if markup else []) +
            ([] if speed == 'normal' and pitch is None else ['-s', str(rate)]) +
            ([] if pitch is None else ['-p', str(pitch)]),
            input=text.encode('utf-8'), stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, check=True, timeout=15,
        )
        # eSpeak streams a WAV with placeholder lengths; write a finite header.
        with wave.open(io.BytesIO(result.stdout), 'rb') as source:
            frames = source.readframes(len(result.stdout) // source.getsampwidth())
            params = source.getparams()
        if not frames or len(frames) % (params.nchannels * params.sampwidth):
            return None
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams(params)
            wav.writeframes(frames)
        return output.getvalue()
    except (OSError, subprocess.SubprocessError, wave.Error, EOFError, ValueError):
        return None



# v7: chapter labels opt into a directory of independently rendered WAVs.
_CHAPTER_LIMIT = 100000


def _has_chapters(text):
    return isinstance(text, str) and bool(re.search(
        r'^\s*\[chapter', unicodedata.normalize('NFKC', text), re.I | re.M))


def _chapters(text, voice):
    if not isinstance(text, str):
        raise TypeError('text must be str')
    if len(text) > _CHAPTER_LIMIT:
        raise ValueError('chapter story exceeds 100,000 characters')
    text = unicodedata.normalize('NFKC', text).lower()
    if len(text) > _CHAPTER_LIMIT:
        raise ValueError('normalized chapter story exceeds 100,000 characters')
    chapters, current = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith('[chapter'):
            label = re.fullmatch(r'\[chapter\s+([1-9][0-9]{0,3})\]\s*(.*)', line)
            if label is None:
                raise ValueError('expected [chapter N], N from 1 to 9999')
            current = int(label[1])
            if current in chapters:
                raise ValueError('duplicate chapter number')
            chapters[current] = []
            line = label[2]
            if not line:
                continue
        if current is None:
            raise ValueError('text before first chapter label')
        character = 'narrator'
        if line.startswith('[') and not re.match(r'\[(?:pause|whisper|shout|sad|happy|angry|question)\b', line, re.I):
            tag = re.fullmatch(r'\[([a-z]+)\]\s*(.+)', line)
            if tag is None or tag[1] not in _CHARACTERS:
                raise ValueError('expected character label and text')
            character, line = tag.groups()
        # Split only at whitespace: never split a number/date or character tag.
        # Each bounded chunk reuses the existing number/phoneme validation.
        chunk = ''
        quiet = False
        _whisper_parts(line)
        _custom_parts(line)  # keep labels atomic across chapter chunks
        for word in re.findall(r'\[(?:whisper|shout|sad|happy|angry|question)\]|\[pause\b[^\]]*\]|\S+', line):
            if len(word) > 800:
                raise ValueError('chapter word exceeds 800 characters')
            if word in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]'):
                if chunk and chunk not in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]'):
                    expanded = expand_numbers(chunk, voice)
                    tokenize(expanded)
                    chapters[current].append((character, expanded))
                chunk, quiet = word, word
                continue
            if chunk and chunk not in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]') and len(chunk) + len(word) + 1 > 800:
                expanded = expand_numbers(chunk, voice)
                tokenize(expanded)
                chapters[current].append((character, expanded))
                chunk = quiet if quiet else ''
            chunk = (chunk + ' ' + word).strip()
        if chunk:
            expanded = expand_numbers(chunk, voice)
            tokenize(expanded)
            chapters[current].append((character, expanded))
    if not chapters or any(not lines for lines in chapters.values()):
        raise ValueError('each chapter needs supported text')
    return chapters


def write_chapters(text, directory, *, voice=None, speed='normal',
                   chapter=None, replace=False, pronunciations=None):
    """Write chapter-N.wav files; replace requires one explicitly selected chapter.

    Validate the whole script before audio/I/O. Only selected chapters render.
    Existing outputs fail by default. Replacement is atomic per file; earlier
    completed files may remain if a later chapter encounters an I/O failure.
    Returns output Paths in script order (or the selected chapter only).
    """
    text = apply_pronunciations(text, pronunciations)
    import os
    import tempfile
    _speed_value(speed)
    if chapter is not None and (isinstance(chapter, bool) or
                                not isinstance(chapter, int) or chapter <= 0):
        raise ValueError('chapter must be a positive integer')
    if not isinstance(replace, bool) or (replace and chapter is None):
        raise ValueError('replace requires one selected chapter')
    chapters = _chapters(text, voice)
    if chapter is not None:
        if chapter not in chapters:
            raise ValueError('selected chapter not found')
        chapters = {chapter: chapters[chapter]}
    directory = Path(directory)
    if directory.exists() and not directory.is_dir():
        raise FileExistsError('chapter output path is not a directory')
    paths = [directory / ('chapter-%d.wav' % n) for n in chapters]
    for path in paths:
        if path.is_symlink() or (path.exists() and (not replace or not path.is_file())):
            raise FileExistsError(str(path))
    directory.mkdir(exist_ok=True)
    for path, lines in zip(paths, chapters.values()):
        data = _render_story_lines(lines, voice, speed)
        if not replace:
            with path.open('xb') as output:
                output.write(data)
        else:
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(dir=directory, delete=False) as output:
                    temporary = Path(output.name)
                    output.write(data)
                os.replace(temporary, path)
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
    return paths


def _chapter_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    text = ' \n [CHAPTER 1] \n[BUDHA] Hello 15!\n\n[chapter 7] Hi?'
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        directory = root / 'chapters'
        paths = write_chapters(text, directory)
        assert [p.name for p in paths] == ['chapter-1.wav', 'chapter-7.wav']
        assert paths[0].read_bytes() == synthesize('[budha] Hello 15!')
        assert paths[1].read_bytes() == synthesize('hi?', _pitch=50)
        untouched = (paths[0].read_bytes(), paths[0].stat().st_mtime_ns)
        with patch(__name__ + '._render_story_lines', wraps=_render_story_lines) as render:
            write_chapters(text.replace('Hi?', 'Goodbye!'), directory, chapter=7, replace=True)
            assert render.call_count == 1
            assert render.call_args.args[0] == [('narrator', 'goodbye!')]
        assert untouched == (paths[0].read_bytes(), paths[0].stat().st_mtime_ns)
        assert paths[1].read_bytes() == synthesize('goodbye!', _pitch=50)
        with patch.object(shutil, 'which', return_value=None):
            write_wav('[chapter 2] Hello', root / 'route', voice='auto')
        assert (root / 'route' / 'chapter-2.wav').read_bytes() == synthesize('hello', _pitch=50)
        long = '[chapter 1] ' + 'hello! ' * 220 + '\n[chapter 2] Bye!'
        assert len(long) > LIMIT
        write_chapters(long, root / 'long')
        assert suno(root / 'long' / 'chapter-1.wav')['duration'] > 0
        for bad in ('', 'hello\n[chapter 1] hi', '[chapter 1]',
                    '[chapter 1] hi\n[chapter 1] bye', '[chapter 0] hi',
                    '[chapter -1] hi', '[chapter 1', '[chapter] hi',
                    '[chapter 1] [budha]', '[chapter 1] [unknown] hi',
                    '[chapter 1] hi\n[chapter 2] ???',
                    '[chapter 1] 2026-12-', '[chapter 1] ' + 'x' * 801,
                    '[chapter 1] ' + 'a' * _CHAPTER_LIMIT):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_chapters(bad, root / 'invalid')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted invalid chapter story')
                render.assert_not_called()
                assert not (root / 'invalid').exists()
        for options in ({}, {'chapter': 9}, {'chapter': True}, {'chapter': '1'},
                        {'replace': True}, {'speed': 'warp'}, {'voice': 'bad'}):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_chapters(text, directory, **options)
                except (ValueError, FileExistsError):
                    pass
                else:
                    raise AssertionError('expected chapter option/output rejection')
                render.assert_not_called()
        with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
            run.return_value.stdout = synthesize('hello')
            write_chapters(text, root / 'speech', voice='en', chapter=7)
            assert run.call_count == 1
            assert run.call_args.kwargs['input'] == b'hi?'
            run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
            write_chapters(text, root / 'fallback', voice='en', chapter=7)
            assert (root / 'fallback' / 'chapter-7.wav').read_bytes() == synthesize('hi?', _pitch=50)
        # A chapter alone rerenders as tones when speech/fallback formats differ.
        odd = io.BytesIO()
        with wave.open(odd, 'wb') as wav:
            wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
            wav.writeframes(bytes(100))
        mixed = '[chapter 3] [budha] Hello!\n[bachcha] Hi!'
        with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
            run.side_effect = [type('Result', (), {'stdout': odd.getvalue()})(),
                               subprocess.TimeoutExpired('espeak-ng', 15)]
            write_chapters(mixed, root / 'mixed', voice='en')
        assert (root / 'mixed' / 'chapter-3.wav').read_bytes() == synthesize('[budha] Hello!\n[bachcha] Hi!')
        before = paths[1].read_bytes()
        with patch(__name__ + '._render_story_lines', side_effect=OSError('mock failure')):
            try:
                write_chapters(text, directory, chapter=7, replace=True)
            except OSError:
                pass
            else:
                raise AssertionError('expected renderer failure')
        assert paths[1].read_bytes() == before
        assert sorted(p.name for p in directory.iterdir()) == ['chapter-1.wav', 'chapter-7.wav']
    print('vazir_voice v7: PASS (chapters, long, selected-only, messy, incomplete, failures)')


def write_wav(text, path, *, voice=None, speed='normal', chapter=None, replace=False, pronunciations=None):
    """Write WAV to a new file, never replacing an existing path."""
    text = apply_pronunciations(text, pronunciations)
    if _has_chapters(text):
        return write_chapters(text, path, voice=voice, speed=speed,
                              chapter=chapter, replace=replace)
    if chapter is not None or replace:
        raise ValueError('chapter/replace requires chapter labels')
    data = synthesize(text, voice=voice, speed=speed)
    with Path(path).open('xb') as output:
        output.write(data)





def _number(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + ' must be a finite number')
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(name + ' out of range')
    return value


def read_wav(path):
    """Read bounded integer PCM WAV; reject incomplete/unsupported data.

    Returns (wave params, raw frames). At most 64 MiB, 8 channels,
    8/16/24/32-bit little-endian PCM. No codecs or network required.
    """
    path = Path(path)
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError('WAV exceeds 64 MiB')
    try:
        with wave.open(str(path), 'rb') as source:
            params = source.getparams()
            if (params.comptype != 'NONE' or params.sampwidth not in (1, 2, 3, 4)
                    or not 1 <= params.nchannels <= 8 or params.framerate <= 0):
                raise ValueError('unsupported PCM WAV')
            size = params.nframes * params.nchannels * params.sampwidth
            if size > 64 * 1024 * 1024:
                raise ValueError('WAV frames exceed 64 MiB')
            frames = source.readframes(params.nframes)
            if len(frames) != size:
                raise ValueError('incomplete WAV frames')
    except (wave.Error, EOFError) as exc:
        raise ValueError('invalid or unsupported WAV') from exc
    return params, frames


def _samples(frames, width):
    for offset in range(0, len(frames), width):
        sample = int.from_bytes(frames[offset:offset + width], 'little', signed=width != 1)
        yield sample - 128 if width == 1 else sample


def analyze_wav(path, *, silence_threshold=0.01, min_silence=0.1):
    """Return duration, peak/RMS amplitude, dBFS and silence [start,end) seconds.

    Amplitudes are fractions of digital full scale, not perceptual LUFS.
    Silence requires ALL channels below threshold for min_silence seconds.
    Zero amplitude dBFS is None (JSON null). Empty WAV is valid.
    """
    _number(silence_threshold, 'silence_threshold', 0, 1)
    _number(min_silence, 'min_silence', 0, 86400)
    params, frames = read_wav(path)
    scale = 2 ** (8 * params.sampwidth - 1)
    peak, squares, start = 0, 0, None
    segments = []
    samples = iter(_samples(frames, params.sampwidth))
    minimum = max(1, math.ceil(min_silence * params.framerate))
    for index in range(params.nframes):
        level = 0
        for _ in range(params.nchannels):
            sample = next(samples)
            level = max(level, abs(sample))
            squares += sample * sample
        peak = max(peak, level)
        if level / scale <= silence_threshold:
            if start is None:
                start = index
        elif start is not None:
            if index - start >= minimum:
                segments.append([start / params.framerate, index / params.framerate])
            start = None
    if start is not None and params.nframes - start >= minimum:
        segments.append([start / params.framerate, params.nframes / params.framerate])
    count = params.nframes * params.nchannels
    rms = math.sqrt(squares / count) / scale if count else 0.0
    return dict(duration=params.nframes / params.framerate,
                sample_rate=params.framerate, channels=params.nchannels,
                sample_width=params.sampwidth, frames=params.nframes,
                peak=peak / scale, rms=rms,
                rms_dbfs=20 * math.log10(rms) if rms else None,
                silence_segments=segments)


# 'suno' is audio measurement, not speech recognition or transcription.
suno = analyze_wav


def edit_wav(path, output, *, start=0, end=None, normalize=False, target_peak=0.95):
    """Trim [start,end) in seconds (floor to frames), optionally peak-normalize.

    Retains rate/channels/width. New output only; no resampling or metadata
    preservation. Rejects invalid ranges rather than silently clamping them.
    """
    params, frames = read_wav(path)
    duration = params.nframes / params.framerate
    end = duration if end is None else end
    _number(start, 'start', 0, duration)
    _number(end, 'end', start, duration)
    _number(target_peak, 'target_peak', 0.000001, 1)
    if not isinstance(normalize, bool):
        raise ValueError('normalize must be bool')
    first = int(start * params.framerate)
    last = params.nframes if end == duration else int(end * params.framerate)
    stride = params.nchannels * params.sampwidth
    frames = frames[first * stride:last * stride]
    if normalize:
        width = params.sampwidth
        scale = 2 ** (8 * width - 1)
        peak = max((abs(x) for x in _samples(frames, width)), default=0)
        if peak:
            gain = (scale - 1) * target_peak / peak
            data = bytearray()
            for sample in _samples(frames, width):
                value = max(-scale, min(scale - 1, round(sample * gain)))
                data.extend((value + 128 if width == 1 else value).to_bytes(
                    width, 'little', signed=width != 1))
            frames = bytes(data)
    # Validate and render before exclusively creating the destination.
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as wav:
        wav.setparams(params)
        wav.writeframes(frames)
    with Path(output).open('xb') as destination:
        destination.write(buffer.getvalue())


def _wav_selftest():
    from tempfile import TemporaryDirectory

    def reject(call, errors=(ValueError,)):
        try:
            call()
        except errors:
            return
        raise AssertionError('expected WAV rejection')

    with TemporaryDirectory() as directory:
        root = Path(directory)
        src = root / 'messy name नमस्ते.wav'
        for width in (1, 2, 3, 4):
            scale = 2 ** (width * 8 - 1)
            values = [0, 0, scale // 2, -scale // 2, 0, 0]
            frames = b''.join((v + 128 if width == 1 else v).to_bytes(
                width, 'little', signed=width != 1) for v in values for _ in range(2))
            with wave.open(str(src), 'wb') as wav:
                wav.setparams((2, width, 10, 0, 'NONE', 'not compressed'))
                wav.writeframes(frames)
            info = suno(src, min_silence=0.2)
            assert info['duration'] == 0.6 and info['peak'] == 0.5
            assert abs(info['rms'] - math.sqrt(1 / 12)) < 1e-10
            assert info['silence_segments'] == [[0.0, 0.2], [0.4, 0.6]]
            out = root / ('trim%d.wav' % width)
            edit_wav(src, out, start=0.2, end=0.4, normalize=True, target_peak=0.8)
            result = suno(out)
            assert result['frames'] == 2 and result['channels'] == 2
            assert abs(result['peak'] - 0.8) <= 2 / scale
            reject(lambda: edit_wav(src, out), (FileExistsError,))
            reject(lambda: edit_wav(src, src), (FileExistsError,))
            assert read_wav(src)[1] == frames
        for kwargs in ({'start': -1}, {'end': 2}, {'start': 0.4, 'end': 0.1},
                       {'start': float('nan')}, {'target_peak': 0}, {'normalize': 'yes'}):
            reject(lambda: edit_wav(src, root / 'bad.wav', **kwargs))
            assert not (root / 'bad.wav').exists()
        for kwargs in ({'silence_threshold': -1}, {'min_silence': float('inf')},
                       {'silence_threshold': True}):
            reject(lambda: suno(src, **kwargs))
        reject(lambda: suno(root / 'missing.wav'), (FileNotFoundError,))
        for data in (b'', b'not a wave', src.read_bytes()[:-1]):
            bad = root / 'incomplete.wav'
            bad.write_bytes(data)
            reject(lambda: suno(bad))
        with wave.open(str(src), 'wb') as wav:
            wav.setparams((1, 1, 10, 0, 'NONE', 'not compressed'))
            wav.writeframes(bytes([128] * 10))
        quiet = root / 'quiet.wav'
        edit_wav(src, quiet, normalize=True)
        assert suno(quiet)['rms_dbfs'] is None
        assert suno(quiet)['silence_segments'] == [[0.0, 1.0]]
        empty = root / 'empty.wav'
        edit_wav(src, empty, start=0.5, end=0.5)
        assert suno(empty)['duration'] == 0 and suno(empty)['silence_segments'] == []
    print('vazir_voice WAV: PASS (PCM widths, stereo, silence, trim, normalize, failures)')


def _emphasis_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def audio(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            frames = wav.getnframes()
            samples = struct.unpack('<%dh' % frames, wav.readframes(frames))
            return frames, max(map(abs, samples))

    plain = synthesize('hello')
    marked = synthesize('*hello*')
    assert marked == synthesize('*hello*')
    assert audio(marked)[0] > audio(plain)[0]
    assert audio(marked)[1] > audio(plain)[1]
    assert tokenize('*hello* world') == tokenize('hello world')
    assert synthesize('HELLO') == plain  # CAPS remains legacy case folding
    assert audio(synthesize('*hello*', speed='slow'))[0] > audio(marked)[0]
    assert synthesize('  *HELLO* , world? 🙂 ') != synthesize('hello, world?')
    assert synthesize('*Hyderabad*', pronunciations={'Hyderabad': 'Haidarabad'}) == synthesize('*haidarabad*')
    assert synthesize('[budha] *hello*') == synthesize('*hello*', speed='slow', _pitch=30)
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('*hello*', voice='en') == marked
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        assert synthesize('hello *world*!', voice='en') == plain
        assert '-m' in run.call_args.args[0]
        spoken = run.call_args.kwargs['input'].decode('utf-8')
        assert '<prosody volume="loud" pitch="high">world</prosody>' in spoken
        assert '*' not in spoken
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('*hello*', voice='en') == marked
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('*hello*', root / 'one.wav')
        assert (root / 'one.wav').read_bytes() == marked
        write_wav('[chapter 1] [budha] *hello*', root / 'chapters')
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[budha] *hello*')
        for bad in ('*hello', 'hello*', '**', '**hello**', '* *', '*hello!*', '*hello\nworld*', '*🙂*'):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed emphasis')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        for bad in ('[budha] *hello', '[chapter 1] hello\n[chapter 2] *bye'):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_wav(bad, root / 'bad-chapters')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted incomplete marked story')
                render.assert_not_called()
                assert not (root / 'bad-chapters').exists()
    print('vazir_voice v9: PASS (emphasis, messy, incomplete, failures, speech fallback, characters, chapters, pronunciations)')



def _spelling_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    expected = 'aitch why dee ee ar ay bee ay dee'
    assert expand_numbers('spell: Hyderabad') == expected
    assert expand_numbers('  SpElL:  Ｈｙｄｅｒａｂａｄ! ') == '  ' + expected + '! '
    assert expand_numbers('spell: 0123456789') == 'zero one two three four five six seven eight nine'
    assert expand_numbers('spell: AB9, 15') == 'ay bee nine, fifteen'
    assert expand_numbers('spell: hi spell: bye') == 'aitch eye bee why ee'
    assert tokenize('spell: Hyderabad') == tokenize(expected)
    assert synthesize('spell: Hyderabad') == synthesize(expected)
    mapping = {'Hyderabad': 'Haidarabad'}
    assert synthesize('spell: Hyderabad', pronunciations=mapping) == synthesize(expected)
    assert synthesize('*spell: Hi*') == synthesize('*aitch eye*')
    assert synthesize('[budha] spell: Hi') == synthesize('[budha] aitch eye')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('spell: hi', voice='en') == synthesize('aitch eye')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = synthesize('a')
        synthesize('spell: hi', voice='en', speed='slow')
        assert run.call_args.kwargs['input'] == b'aitch eye'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('spell: hi', voice='en') == synthesize('aitch eye')
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('[chapter 1] [bachcha] spell: Hi', root / 'chapters')
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[bachcha] aitch eye')
        for bad in ('spell:', 'spell:   ', 'spell:\nhello', 'spell: ???',
                    'spell: 🙂', 'spell: ab_cd', 'spell: +123', 'spell: 12-34',
                    'spell: ' + 'w' * 150):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed/oversized spelling')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v10: PASS (spelling, phone digits, messy, incomplete, failures, fallback, integration)')



def _custom_pause_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.getframerate(), wav.readframes(wav.getnframes())

    for speed in _SPEEDS:
        rate, plain = pcm(synthesize('hello', speed=speed))
        _, paused = pcm(synthesize('[pause 250ms]hello[pause 0.5s][pause 0]', speed=speed))
        assert paused == bytes(round(rate * .25) * 2) + plain + bytes(round(rate * .5) * 2)
        _, middle = pcm(synthesize('hello,[pause 2]world?', speed=speed))
        _, first = pcm(synthesize('hello,', speed=speed))
        _, last = pcm(synthesize('world?', speed=speed))
        assert middle == first + bytes(rate * 4) + last
    assert tokenize('hello[pause 2]world') == tokenize('hello world')
    assert expand_numbers('15[pause 2]spell: AB9') == 'fifteen[pause 2]ay bee nine'
    assert synthesize('［PAUSE 250MS］hello') == synthesize('[pause 0.25]hello')
    assert synthesize('hello[pause 1seconds]') == synthesize('hello[pause 1000ms]')
    assert synthesize('*hello[pause 5ms]world*')
    assert synthesize('hello[pause 5ms]15 spell: AB', pronunciations={'hello': 'hi'})
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('[budha] [pause 5ms]hello', root / 'character.wav')
        write_wav('[chapter 1] [pause 5ms]hello\n[chapter 2] [bachcha] hi[pause 5ms]', root / 'chapters')
        assert (root / 'chapters' / 'chapter-2.wav').exists()
        write_wav('[chapter 1] ' + 'hello ' * 132 + '[pause 5ms]bye', root / 'long')
        for bad in ('hello[pause', 'hello[pause ]', 'hello[pause -1]',
                    'hello[pause NaN]', 'hello[pause inf]', 'hello[pause 2m]',
                    'hello[pause 61]', 'hello[pause 60001ms]',
                    'hello[pause 60][pause 60][pause 1]', '[pause 2]',
                    'hello[pause 2\n]', 'hello *world[pause 2]* *'):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed custom pause: ' + bad)
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        for bad in ('[budha] hello\n[bachcha] bye[pause -1]',
                    '[chapter 1] hello\n[chapter 2] bye[pause'):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_wav(bad, root / 'bad-story')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted invalid pause in story')
                render.assert_not_called()
                assert not (root / 'bad-story').exists()
    plain = synthesize('hello')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('hello[pause 1]world', voice='en') == synthesize('hello[pause 1]world')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        rate, frames = pcm(plain)
        assert pcm(synthesize('[pause 250ms]hello[pause 2]', voice='en'))[1] == bytes(rate // 4 * 2) + frames + bytes(rate * 4)
        assert run.call_args.kwargs['input'] == b'hello'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('hello[pause 1]world', voice='en') == synthesize('hello[pause 1]world')
        odd = io.BytesIO()
        with wave.open(odd, 'wb') as wav:
            wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
            wav.writeframes(bytes(100))
        run.side_effect = [type('Result', (), {'stdout': odd.getvalue()})(),
                           type('Result', (), {'stdout': plain})()]
        assert synthesize('hello[pause 1]world', voice='en') == synthesize('hello[pause 1]world')
    print('vazir_voice v11: PASS (seconds/ms, exact PCM, speed, punctuation, messy, incomplete, failures, fallback, stories)')


def _whisper_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            assert (wav.getnchannels(), wav.getsampwidth()) == (1, 2)
            return wav.getframerate(), wav.readframes(wav.getnframes())

    plain = synthesize('hello')
    quiet = synthesize('[whisper] hello')
    assert quiet == synthesize('［ＷＨＩＳＰＥＲ］ HELLO')
    assert quiet != plain
    rate, normal_pcm = pcm(plain)
    _, quiet_pcm = pcm(quiet)
    assert len(quiet_pcm) < len(normal_pcm)
    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', data))
    assert peak(quiet_pcm) < peak(normal_pcm) / 2
    assert tokenize('[whisper] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert tokenize('hello [whisper] world') == tokenize('hello world')
    assert pcm(synthesize('hello [whisper] hello'))[1] == normal_pcm + quiet_pcm
    assert pcm(synthesize('[whisper] hello\nhello'))[1] == quiet_pcm + normal_pcm
    assert synthesize('[whisper] hello', pronunciations={'hello': 'namaste'}) == synthesize('[whisper] namaste')
    assert synthesize('[budha] [whisper] hello') == synthesize('[whisper] hello', speed='slow', _pitch=30)
    for speed in _SPEEDS:
        base = synthesize('[whisper] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[whisper] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)[1]) - len(pcm(base)[1]) == 2 * round(RATE * 0.25)
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('[whisper] hello', voice='en') == quiet
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('hello [whisper] *hello* [pause 0.1] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert '-a' not in commands[0]
        for command in commands[1:]:
            assert command[command.index('-a') + 1] == '25'
            assert command[command.index('-p') + 1] == '30'
        assert all(b'whisper' not in call.kwargs['input'] for call in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[whisper] hello', voice='en') == quiet
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        path = root / 'quiet.wav'
        write_wav('[whisper] hello', path)
        assert path.read_bytes() == quiet
        chapters = _chapters('[chapter 1] [budha] [whisper] ' + 'hello ' * 180, None)
        assert len(chapters[1]) > 1
        assert all(line.startswith('[whisper]') for _, line in chapters[1])
        paths = write_chapters('[chapter 1] [whisper] hello\n[chapter 2] hello', root / 'book')
        assert paths[0].read_bytes() == quiet
        assert paths[1].read_bytes() == plain
        for bad in ('[whisper]', '[whisper', '[whisper 2] hello', '[whisper] ???',
                    '[whisper] [pause 2]', '[whisper] hello [whisper]',
                    '[whisper] spell:', '[whisper] 2026-12-',
                    '*hello [whisper] world*', '[whisper] hello\n[whisper'):
            target = root / 'bad.wav'
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, target, voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid whisper accepted: ' + bad)
                run.assert_not_called()
            assert not target.exists()
    print('vazir_voice v12: PASS (whisper, soft short tones, speech, mixed labels, chapters, messy, incomplete, failures)')


def _script_spelling_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    for word, names in [('ابپ', 'alif be pe'), ('اردو', 'alif re daal wao'),
                        ('سلام', 'seen laam alif meem'), ('क़', 'ka nukta'),
                        ('नमस्ते', 'na ma sa halant ta e'),
                        ('हिन्दी', 'ha i na halant da ee'),
                        ('اَ‌ب', 'alif be'), ('Aبक۹', 'ay be ka nine')]:
        assert expand_numbers('spell: ' + word) == names
        assert tokenize('spell: ' + word) == tokenize(names)
    assert expand_numbers(' SpElL: ابپ، spell: नमस्ते! ') == ' alif be pe، na ma sa halant ta e! '
    assert expand_numbers('spell: ०۱۲') == 'zero one two'
    expected = synthesize('alif be pe')
    assert synthesize('spell: ابپ', pronunciations={'ابپ': 'hello'}) == expected
    assert synthesize('*spell: ابپ*') == synthesize('*alif be pe*')
    assert synthesize('[whisper] spell: ابپ') == synthesize('[whisper] alif be pe')
    assert synthesize('[budha] spell: ابپ[pause 5ms]', speed='slow') == synthesize('[budha] alif be pe[pause 5ms]', speed='slow')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('spell: ابپ', voice='ur') == expected
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = expected
        synthesize('spell: ابپ', voice='ur')
        assert run.call_args.kwargs['input'] == b'alif be pe'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('spell: ابپ', voice='ur') == expected
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('[chapter 1] [bachcha] spell: ابپ', root / 'chapters')
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[bachcha] alif be pe')
        for bad in ('spell:', 'spell:\nاب', 'spell: ؟', 'spell: ـَ',
                    'spell: ि्', 'spell: اب_پ', 'spell: اب🙂',
                    'spell: اب/پ', 'spell: ' + 'پ' * 500):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav', voice='ur')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed script spelling')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        with patch('sys.argv', ['vazir_voice.py', 'wav', 'spell: ابپ', str(root / 'cli.wav'), '--tones']):
            main()
        assert (root / 'cli.wav').read_bytes() == expected
    print('vazir_voice v13: PASS (Urdu/Hindi spelling, messy, incomplete, failures, speech, fallback, CLI)')


def _natural_selftest():
    from unittest.mock import patch

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    assert list(_natural_parts([(False, ' hello, world...؟ ')])) == [
        (False, ' hello'), (False, 0.18), (False, ' world'), (False, 0.44)]
    assert list(_natural_parts([(True, 'dost'), (False, '!')])) == [(True, 'dost'), (False, '!')]
    constant = struct.pack('<h', 10000) * 1001
    shaped = struct.unpack('<1001h', _breath_pcm(constant))
    assert shaped[500] > shaped[0] > shaped[-1] > 0
    assert _breath_pcm(b'') == b''
    assert _breath_pcm(bytes(80)) == bytes(80)
    assert _breath_pcm(constant) == _breath_pcm(constant)
    assert len(_breath_pcm(constant)) == len(constant)
    assert pcm(synthesize('hello, world')) != pcm(synthesize('hello world'))
    assert tokenize('hello, world.') == tokenize('hello world')
    with TemporaryDirectory() as directory:
        model = Path(directory) / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        calls = []
        def render(args, **kwargs):
            calls.append(kwargs['input'].decode().strip())
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
                wav.writeframes(constant)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            for speed, rate in _SPEEDS.items():
                calls.clear()
                data = _speech(' hello,   world... ', 'en', speed=speed)
                frames = pcm(data)
                short = round(22050 * _PAUSES[','] * 175 / rate)
                long = round(22050 * _PAUSES['.'] * 175 / rate)
                assert calls == ['hello', 'world']
                assert len(frames) == 2 * (2002 + short + long)
                assert frames[2002:2002 + 2 * short] == bytes(2 * short)
                assert frames[-2 * long:] == bytes(2 * long)
            calls.clear()
            assert _speech('*hello*, world.', 'en', whisper=True) is not None
            assert calls == ['hello', 'world']
        with patch.object(shutil, 'which', return_value=None), patch.object(subprocess, 'run') as run:
            for bad in ('*hello', '[pause nope] hello', '[whisper]', '2026-12-'):
                try:
                    synthesize(bad, voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted incomplete natural prosody input')
            run.assert_not_called()
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=ValueError('bad engine WAV')):
            assert _neural([(False, 'hello, world.')], 'en', 175, None, False) is None
    print('vazir_voice v15: PASS (natural pacing, stress/release, mocked Piper, messy, incomplete, failures)')


def _shout_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    loud = synthesize('[shout] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(loud) > peak(plain) > peak(quiet)
    assert loud == synthesize('［ＳＨＯＵＴ］ HELLO')
    assert tokenize('[shout] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[shout] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [shout] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[shout] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [shout] hello') == synthesize('[shout] hello', speed='slow', _pitch=30)
    assert synthesize('[shout] hello', pronunciations={'hello': 'namaste'}) == synthesize('[shout] namaste')
    for speed in _SPEEDS:
        base = synthesize('[shout] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[shout] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[shout] hello [whisper] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '200'
        assert commands[0][commands[0].index('-p') + 1] == '65'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert all(b'shout' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[shout] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        def render(args, **kwargs):
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            shouted = _speech('hello', 'en', whisper='shout')
            whispered = _speech('hello', 'en', whisper=True)
            assert peak(shouted) > peak(normal) > peak(whispered)
            assert len(pcm(shouted)) < len(pcm(normal)) < len(pcm(whispered))
        lines = _chapters('[chapter 1] [shout] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[shout]') for _, line in lines)
        paths = write_chapters('[chapter 1] [shout] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[shout]', '[shout', '[shout 2] hello', '[shout] ???',
                    '[shout] [pause 2]', '[shout] hello [whisper]',
                    '[whisper] [shout] hello', '[shout] spell:',
                    '[shout] 2026-12-', '*hello [shout] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid shout accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v16: PASS (shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')


def _sad_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    loud = synthesize('[sad] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(plain) > peak(loud) > peak(quiet)
    assert len(pcm(loud)) > len(pcm(plain))
    assert pcm(synthesize('[sad] hello [shout] hello [whisper] hello')) == pcm(loud) + pcm(synthesize('[shout] hello')) + pcm(quiet)
    assert loud == synthesize('［ＳＡＤ］ HELLO')
    assert tokenize('[sad] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[sad] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [sad] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[sad] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [sad] hello') == synthesize('[sad] hello', speed='slow', _pitch=30)
    assert synthesize('[sad] hello', pronunciations={'hello': 'namaste'}) == synthesize('[sad] namaste')
    for speed in _SPEEDS:
        base = synthesize('[sad] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[sad] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[sad] hello [whisper] hello [shout] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '55'
        assert commands[0][commands[0].index('-p') + 1] == '35'
        assert commands[0][commands[0].index('-s') + 1] == '140'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert commands[2][commands[2].index('-a') + 1] == '200'
        assert commands[2][commands[2].index('-p') + 1] == '65'
        assert all(b'sad' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[sad] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        scales = []
        def render(args, **kwargs):
            scales.append(float(args[args.index('--length_scale') + 1]))
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            saddened = _speech('hello', 'en', whisper='sad')
            whispered = _speech('hello', 'en', whisper=True)
            shouted = _speech('hello', 'en', whisper='shout')
            assert peak(shouted) > peak(normal)
            assert math.isclose(scales[1] / scales[0], 1.25 * 2 ** (-15 / 100))
            assert peak(normal) > peak(saddened) > peak(whispered)
            assert len(pcm(saddened)) > len(pcm(normal))
        lines = _chapters('[chapter 1] [sad] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[sad]') for _, line in lines)
        paths = write_chapters('[chapter 1] [sad] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[sad]', '[sad', '[sad 2] hello', '[sad] ???',
                    '[sad] [pause 2]', '[sad] hello [whisper]',
                    '[whisper] [sad] hello', '[sad] spell:',
                    '[sad] 2026-12-', '*hello [sad] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid sad accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v17: PASS (sad/shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')


def _happy_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    tags = ('happy', 'sad', 'shout', 'whisper')
    combined = ' '.join('[' + tag + '] hello' for tag in tags)
    assert pcm(synthesize(combined)) == b''.join(pcm(synthesize('[' + tag + '] hello')) for tag in tags)
    loud = synthesize('[happy] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(loud) > peak(plain) > peak(quiet)
    assert len(pcm(loud)) < len(pcm(plain))
    assert pcm(synthesize('[happy] hello [shout] hello [whisper] hello')) == pcm(loud) + pcm(synthesize('[shout] hello')) + pcm(quiet)
    assert loud == synthesize('［ＨＡＰＰＹ］ HELLO')
    assert tokenize('[happy] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[happy] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [happy] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[happy] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [happy] hello') == synthesize('[happy] hello', speed='slow', _pitch=30)
    assert synthesize('[happy] hello', pronunciations={'hello': 'namaste'}) == synthesize('[happy] namaste')
    for speed in _SPEEDS:
        base = synthesize('[happy] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[happy] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[happy] hello [whisper] hello [shout] hello [sad] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '115'
        assert commands[0][commands[0].index('-p') + 1] == '60'
        assert commands[0][commands[0].index('-s') + 1] == '206'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert commands[2][commands[2].index('-a') + 1] == '200'
        assert commands[2][commands[2].index('-p') + 1] == '65'
        assert commands[3][commands[3].index('-a') + 1] == '55'
        assert commands[3][commands[3].index('-p') + 1] == '35'
        assert commands[3][commands[3].index('-s') + 1] == '140'
        assert all(b'happy' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[happy] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        scales = []
        def render(args, **kwargs):
            scales.append(float(args[args.index('--length_scale') + 1]))
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            brightened = _speech('hello', 'en', whisper='happy')
            whispered = _speech('hello', 'en', whisper=True)
            shouted = _speech('hello', 'en', whisper='shout')
            assert peak(shouted) > peak(normal)
            assert math.isclose(scales[1] / scales[0], 175 / 206 * 2 ** (10 / 100))
            assert peak(brightened) > peak(normal) > peak(whispered)
            assert len(pcm(brightened)) < len(pcm(normal))
            assert pcm(synthesize(combined, voice='en')) == b''.join(
                pcm(synthesize('[' + tag + '] hello', voice='en')) for tag in tags)
        lines = _chapters('[chapter 1] [happy] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[happy]') for _, line in lines)
        paths = write_chapters('[chapter 1] [happy] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[happy]', '[happy', '[happy 2] hello', '[happy] ???',
                    '[happy] [pause 2]', '[happy] hello [whisper]',
                    '[whisper] [happy] hello', '[happy] spell:',
                    '[happy] 2026-12-', '*hello [happy] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid happy accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v18: PASS (happy/sad/shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')



def _question_wav(data):
    """Raise the final voiced 250ms by up to three semitones; preserve silence.

    Linear interpolation is a bounded offline approximation, not neural prosody.
    Only the last nonzero run is shortened; literal silence is copied unchanged.
    """
    with wave.open(io.BytesIO(data), 'rb') as source:
        params = source.getparams()
        if params.nchannels != 1 or params.sampwidth != 2:
            raise ValueError('question contour needs mono 16-bit PCM')
        pcm = list(struct.unpack('<' + str(source.getnframes()) + 'h', source.readframes(source.getnframes())))
    end = len(pcm)
    while end and pcm[end - 1] == 0:
        end -= 1
    start = end
    while start and pcm[start - 1] != 0 and end - start < params.framerate // 4:
        start -= 1
    # Zero crossings inside speech are not pauses: include the bounded tail.
    start = max(0, end - params.framerate // 4)
    for i in range(end - 1, start - 1, -1):
        if i >= start + 16 and all(x == 0 for x in pcm[i - 15:i + 1]):
            start = i + 1
            break
    tail, at = [], float(start)
    while at < end:
        left = int(at)
        value = pcm[left] + (at - left) * (pcm[min(end - 1, left + 1)] - pcm[left])
        tail.append(max(-32768, min(32767, round(value))))
        at += 2 ** (3 * (at - start) / max(1, end - start) / 12)
    samples = pcm[:start] + tail + pcm[end:]
    output = io.BytesIO()
    with wave.open(output, 'wb') as target:
        target.setparams(params)
        target.writeframes(struct.pack('<' + str(len(samples)) + 'h', *samples))
    return output.getvalue()


def _question_selftest():
    from unittest.mock import patch
    plain = synthesize('hello')
    question = synthesize('[question] hello')
    assert question != plain and question == synthesize('［ＱＵＥＳＴＩＯＮ］ HELLO')
    assert tokenize('[question] 15 spell: AB') == tokenize('fifteen spell: AB')
    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as source:
            return source.readframes(source.getnframes())
    assert pcm(synthesize('[question] hello\nhello')) == pcm(question) + pcm(plain)
    for speed in _SPEEDS:
        a = pcm(synthesize('[question] hello [pause 0]', speed=speed))
        b = pcm(synthesize('[question] hello [pause 250ms]', speed=speed))
        assert len(b) - len(a) == RATE // 2
    with patch(__name__ + '._speech', return_value=plain) as speech:
        assert synthesize('[question] hello', voice='en') == _question_wav(plain)
        assert speech.call_args.kwargs['whisper'] is False
    for bad in ('[question]', '[question', '[question 2] hello', '[question] ???',
                '[question] [pause 1]', '[question] spell:', '[question] 2026-12-',
                '[whisper] [question] hello', '*hello [question] world*'):
        with patch.object(subprocess, 'run') as run:
            try:
                synthesize(bad, voice='en')
            except ValueError:
                pass
            else:
                raise AssertionError('invalid question: ' + bad)
            run.assert_not_called()
    print('vazir_voice v20: PASS (question, reset, silence, mocked speech, messy and failures)')

def _angry_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    tags = ('angry', 'happy', 'sad', 'shout', 'whisper')
    combined = ' '.join('[' + tag + '] hello' for tag in tags)
    assert pcm(synthesize(combined)) == b''.join(pcm(synthesize('[' + tag + '] hello')) for tag in tags)
    loud = synthesize('[angry] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(loud) > peak(plain) > peak(quiet)
    assert len(pcm(loud)) < len(pcm(plain))
    assert pcm(synthesize('[angry] hello [shout] hello [whisper] hello')) == pcm(loud) + pcm(synthesize('[shout] hello')) + pcm(quiet)
    assert loud == synthesize('［ＡＮＧＲＹ］ HELLO')
    assert tokenize('[angry] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[angry] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [angry] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[angry] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [angry] hello') == synthesize('[angry] hello', speed='slow', _pitch=30)
    assert synthesize('[angry] hello', pronunciations={'hello': 'namaste'}) == synthesize('[angry] namaste')
    for speed in _SPEEDS:
        base = synthesize('[angry] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[angry] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[angry] hello [whisper] hello [shout] hello [sad] hello [happy] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '200'
        assert commands[0][commands[0].index('-p') + 1] == '70'
        assert commands[0][commands[0].index('-s') + 1] == '233'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert commands[2][commands[2].index('-a') + 1] == '200'
        assert commands[2][commands[2].index('-p') + 1] == '65'
        assert commands[3][commands[3].index('-a') + 1] == '55'
        assert commands[3][commands[3].index('-p') + 1] == '35'
        assert commands[3][commands[3].index('-s') + 1] == '140'
        assert len(commands) == 5
        assert commands[4][commands[4].index('-a') + 1] == '115'
        assert commands[4][commands[4].index('-p') + 1] == '60'
        assert commands[4][commands[4].index('-s') + 1] == '206'
        assert all(b'angry' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[angry] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        scales = []
        def render(args, **kwargs):
            scales.append(float(args[args.index('--length_scale') + 1]))
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            brightened = _speech('hello', 'en', whisper='angry')
            whispered = _speech('hello', 'en', whisper=True)
            shouted = _speech('hello', 'en', whisper='shout')
            assert peak(shouted) > peak(normal)
            assert math.isclose(scales[1] / scales[0], 175 / 233 * 2 ** (20 / 100))
            assert peak(brightened) > peak(normal) > peak(whispered)
            assert len(pcm(brightened)) < len(pcm(normal))
            assert pcm(synthesize(combined, voice='en')) == b''.join(
                pcm(synthesize('[' + tag + '] hello', voice='en')) for tag in tags)
        lines = _chapters('[chapter 1] [angry] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[angry]') for _, line in lines)
        paths = write_chapters('[chapter 1] [angry] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[angry]', '[angry', '[angry 2] hello', '[angry] ???',
                    '[angry] [pause 2]', '[angry] hello [whisper]',
                    '[whisper] [angry] hello', '[angry] spell:',
                    '[angry] 2026-12-', '*hello [angry] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid angry accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v19: PASS (angry/happy/sad/shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')


def selftest():
    _question_selftest()
    _angry_selftest()
    _happy_selftest()
    _sad_selftest()
    _shout_selftest()
    _natural_selftest()
    _neural_selftest()
    _script_spelling_selftest()
    _whisper_selftest()
    _custom_pause_selftest()
    _spelling_selftest()
    _emphasis_selftest()
    _pronunciation_selftest()
    from tempfile import TemporaryDirectory
    from unittest.mock import patch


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
    for value, error in [('', ValueError), ('🙂्', ValueError), ('a' * 1001, ValueError),
                         ('ﬃ' * 400, ValueError), (None, TypeError)]:
        try:
            synthesize(value)
        except error:
            pass
        else:
            raise AssertionError('expected input rejection')
    with patch.object(shutil, 'which', return_value=None), patch.object(subprocess, 'run') as run:
        assert synthesize('a क्', voice='auto') == data
        run.assert_not_called()
        assert synthesize('سلام', voice='ur') == synthesize('slam')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = data
        for text, choice, expected in [('नमस्ते', 'auto', 'hi'), ('سلام', 'auto', 'ur'),
                                       ('Hello', 'auto', 'en'), ('salaam', 'ur', 'ur')]:
            assert synthesize(text, voice=choice) == data
            assert run.call_args.args[0] == ['/mock/espeak-ng', '-v', expected, '--stdout', '--stdin']
            assert run.call_args.kwargs['input'] == text.lower().encode('utf-8')
        run.return_value.stdout = b'invalid wav'
        assert synthesize('a क्', voice='hi') == data
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('a क्', voice='hi') == data
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = data
        assert synthesize('15 2026', voice='hi') == data
        assert run.call_args.kwargs['input'] == b'pandrah do hazaar chhabbis'
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('15', voice='ur') == synthesize('pandrah')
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
    _chapter_selftest()
    _character_selftest()
    _prosody_selftest()
    _text_selftest()
    _wav_selftest()
    print('vazir_voice: PASS')






def apply_pronunciations(text, pronunciations=None):
    """Apply a bounded, case-insensitive word dictionary once, outside tags.

    None/{} preserve the exact original text. Entries use NFKC lowercase;
    keys are single words, values are one or more spoken words. No cascading.
    Reject malformed dictionaries and excessive expansion before rendering/I/O.
    """
    if pronunciations is None:
        return text
    if not isinstance(pronunciations, dict):
        raise ValueError('pronunciations must be a dictionary of words to spoken words')
    if len(pronunciations) > 100:
        raise ValueError('pronunciations exceeds 100 entries')
    if not pronunciations:
        return text
    if not isinstance(text, str):
        raise TypeError('text must be str')
    limit = _CHAPTER_LIMIT if _has_chapters(text) else LIMIT
    if len(text) > limit:
        raise ValueError('text exceeds pronunciation input limit')
    entries = {}
    for key, value in pronunciations.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError('pronunciation keys and values must be strings')
        if len(key) > 200 or len(value) > 200:
            raise ValueError('pronunciation entry exceeds 200 characters')
        key = unicodedata.normalize('NFKC', key).strip().lower()
        value = unicodedata.normalize('NFKC', value).strip().lower()
        if (not key or not value or len(key) > 200 or len(value) > 200
                or any(unicodedata.category(c)[0] not in 'LM' for c in key)
                or any(c != ' ' and unicodedata.category(c)[0] not in 'LM' for c in value)):
            raise ValueError('use a single word key and spoken words only')
        if key in entries:
            raise ValueError('duplicate normalized pronunciation key')
        entries[key] = value
    text = unicodedata.normalize('NFKC', text).lower()
    if len(text) > limit:
        raise ValueError('normalized text exceeds pronunciation input limit')
    pattern = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(k) for k in sorted(entries, key=len, reverse=True)) + r')(?!\w)')
    # Preserve complete and incomplete bracket labels; never create/change tags.
    parts = re.split(r'(\[[^\]\n]*(?:\]|$)|(?<!\w)spell:[ \t]*[^\s*.,!?]*)', text, flags=re.MULTILINE)
    for i in range(0, len(parts), 2):
        parts[i] = pattern.sub(lambda m: entries[m.group()], parts[i])
    result = ''.join(parts)
    if len(result) > limit:
        raise ValueError('pronunciation expansion exceeds text limit')
    return result




def _pronunciation_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    mapping = {' Hyderabad ': ' Haidarabad ', 'HELLO': 'namaste'}
    assert apply_pronunciations('HYDERABAD, hello! Hyderabadish', mapping) == 'haidarabad, namaste! hyderabadish'
    assert apply_pronunciations('Ａ', {'a': 'bee', 'bee': 'see'}) == 'bee'
    assert apply_pronunciations('[BUDHA] Hyderabad', {'budha': 'hello', 'Hyderabad': 'Haidarabad'}) == '[budha] haidarabad'
    assert apply_pronunciations('Hello', {}) == 'Hello'
    assert apply_pronunciations('Hello') == 'Hello'
    assert tokenize('Hyderabad', pronunciations=mapping) == tokenize('Haidarabad')
    expected = synthesize('haidarabad')
    assert synthesize('Hyderabad', pronunciations=mapping) == expected
    assert synthesize('hello', pronunciations={}) == synthesize('hello')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('Hyderabad', voice='en', pronunciations=mapping) == expected
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = expected
        assert synthesize('Hyderabad 15!', voice='en', pronunciations=mapping) == expected
        assert run.call_args.kwargs['input'] == b'haidarabad fifteen!'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('Hyderabad', voice='en', pronunciations=mapping) == expected
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('Hyderabad', root / 'one.wav', pronunciations=mapping)
        assert (root / 'one.wav').read_bytes() == expected
        assert synthesize('[budha] Hyderabad!', pronunciations=mapping) == synthesize('[budha] Haidarabad!')
        write_wav('[chapter 1] [budha] Hyderabad!', root / 'chapters', pronunciations=mapping)
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[budha] Haidarabad!')
        write_chapters('[chapter 2] Hyderabad', root / 'direct', pronunciations=mapping)
        assert (root / 'direct' / 'chapter-2.wav').read_bytes() == synthesize('Haidarabad', _pitch=50)
        invalid = [[], 'x', {'': 'hi'}, {'a': ''}, {'a': None}, {1: 'hi'},
                   {'a': '[budha] hi'}, {'a': 'hi\nhello'}, {'two words': 'hi'},
                   {'a': 'x' * 201}, {'A': 'hi', 'ａ': 'bye'},
                   {'a': 'hello ' * 30}, {'a' * 201: 'hi'}]
        for dictionary in invalid:
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav('a ' * 400, root / 'bad.wav', voice='en', pronunciations=dictionary)
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed/oversized pronunciation dictionary')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        for bad in ('[budha', '[chapter 1]', '2026-12-'):
            try:
                write_wav(bad, root / 'bad.wav', pronunciations=mapping)
            except ValueError:
                pass
            else:
                raise AssertionError('accepted incomplete pronunciation input')
        for bad_json in ('{', '{"Hyderabad":}', '["hello"]'):
            with patch('sys.argv', ['vazir_voice.py', 'wav', 'hello', str(root / 'bad.wav'), '--pronunciations', bad_json]), patch('sys.stderr', new=io.StringIO()):
                try:
                    main()
                except SystemExit as exc:


  python3 vazir_voice.py tokens "Hello नमस्ते"
  python3 vazir_voice.py wav "Hello नमस्ते" greeting.wav
  python3 vazir_voice.py wav "السلام علیکم" greeting.wav --voice ur
  python3 vazir_voice.py wav "Hello" cues.wav --tones
  python3 vazir_voice.py suno recording.wav
  python3 vazir_voice.py trim recording.wav clip.wav --start 1 --end 3
  python3 vazir_voice.py normalize recording.wav normalized.wav
  python3 vazir_voice.py --test


v20 adds line-local [question] with a bounded rising tail pitch on speech or
tones. Tail resampling couples pitch and duration; silence remains literal.
No downloads or demo renders; offline mocked engine and failure tests.

v19 adds [angry] for harsh, faster, higher-pitched, louder delivery via
pitch/rate/gain (Piper), parameters (eSpeak), or approximate tones.
v18 adds [happy] for faster, brighter, slightly higher-pitched delivery.
All four line-local delivery tags switch/reset consistently; offline mocked
selftests cover Piper, eSpeak, tones and invalid input. No demo renders.

v17 adds [sad] for softer, slower, lower-pitched delivery; switches with
[shout]/[whisper] and resets at newline. Piper rate/pitch/gain, eSpeak
parameters and deterministic tone approximations are covered by mocked tests.
No new arguments, dependencies, downloads or demo renders.

v16 adds [shout] for the rest of a line, switching with [whisper]; newline
restores normal voice. Shout raises bounded pitch/gain in Piper, eSpeak
amplitude/pitch, and tone pitch/gain. Empty/malformed tags fail before I/O.
No new dependencies, public arguments or demo renders.

v15 adds natural phrase prosody without changing public arguments or tokens.
Piper clauses use bounded comma/stop/question silences, a gentle stress arch
and a soft breath-like release (not recorded breath or added noise). Tones
approximate this contour; eSpeak keeps its native punctuation/stress prosody.
Custom pauses remain literal seconds; whisper/character/emphasis still compose.
Offline stdlib core, optional local engines, no runtime downloads. --test mocks
engines; real voice quality requires a separate listening check. No demo here.

v14 prefers optional local Piper for spoken WAVs, then eSpeak NG, then tones.
Install piper-tts separately. Put the ONNX model and matching .onnx.json
side by side and set VAZIR_PIPER_MODEL_UR (or VAZIR_PIPER_MODEL_HI or
VAZIR_PIPER_MODEL_EN) to the local .onnx path. For Urdu, try
ur_PK-aegis_female-medium. No downloads occur at runtime. Whisper is a
quieter, lower-pitched approximation. --tones still bypasses speech engines.

v13 adds Urdu/Hindi letter-by-letter spell: alongside ASCII spelling.
Example: wav "spell: ابپ" letters.wav --voice ur (alif be pe).
Hindi vowel signs, halant and nukta are named explicitly; Urdu harakat,
tatweel and join controls are ignored inside named words. Decimal digits
use English digit names. Unsupported targets and mark-only targets fail
before audio/I/O. Script punctuation stays outside spelling. Normal text,
interfaces, offline stdlib and optional eSpeak/tone fallback are unchanged.

v12 adds [whisper] for the rest of its line (a newline restores normal voice).
Example: wav "Hello [whisper] secret" secret.wav --voice en.
Labels are NFKC/case-insensitive, omitted from tokens, and must precede spoken
text. Put labels outside emphasis spans. Speech uses reduced volume and pitch;
fallback uses softer, shorter cues. Character/chapter, speed, pronunciation,
spelling and literal pause support remain available. No new public arguments,
network or dependencies. Malformed/empty whisper labels fail before audio/I/O.

v11 adds custom silence anywhere: [pause 2], [pause 0.5s], [pause 250ms].
Bare values and s/seconds mean seconds. Labels are case-insensitive/NFKC.
Literal durations do not scale with speed; punctuation pauses remain separate.
Leading/trailing/adjacent labels work with characters, chapters, emphasis,
spelling and pronunciations. Tokens omit labels. Each pause is 0..60 seconds,
total at most 120 seconds per chunk. Invalid/unfinished labels and pause-only
input fail before audio/output files. Existing text/path interface unchanged.
Offline stdlib only, optional eSpeak NG with deterministic tone fallback.

v10 adds spell: WORD for one ASCII alphanumeric token (NFKC/case-insensitive).
Example: wav "spell: Hyderabad" spelling.wav --voice en; phone: "spell: 012345".
Letters use English letter names, digits are separate English digit names;
spaces separate names in speech and deterministic tone cues. Punctuation stays.
Multiple directives and *spell: word* emphasis work with characters/chapters.
Pronunciation dictionaries do not rewrite explicit spelling targets. Empty,
unsupported characters, formatted phone targets (remove +/hyphens/spaces first), and excessive
expansion fail before audio/I/O. Normal unmarked text is unchanged. No new
arguments, dependencies, network or changes to Vazir's text/path interface.

v9 adds explicit *word* emphasis (CAPS stays case-insensitive as before).
Example: wav "Hello *dost*!" greeting.wav --voice en (or --tones).
Star-delimited spoken words use eSpeak SSML loud/high prosody; fallback cues
are 30% longer and louder. Spaces inside a span are allowed, but punctuation,
newlines, nested/empty or unfinished stars fail before audio/output files.
Chapter spans must fit one bounded chunk. Public tokens omit the star markers;
text/path, speed, character, pronunciation and chapter interfaces are unchanged.
Unmarked audio keeps the old path. Offline stdlib only; no network.

v8 adds optional custom pronunciations before speech or tone rendering.
Python: synthesize("Hyderabad", pronunciations={"Hyderabad": "Haidarabad"});
write_wav/write_chapters/tokenize accept the same optional keyword. Existing
Vazir text/path calls remain unchanged. CLI wav --pronunciations DICTIONARY
accepts an inline JSON object, e.g. '{"Hyderabad":"Haidarabad"}'.
Up to 100 entries; single-word keys and spoken-word values (letters/marks/spaces),
200 characters each. NFKC/case-insensitive whole words, one pass, no cascading;
character/chapter labels are protected. Empty dictionaries preserve behavior.
Malformed/incomplete dictionaries or excessive expansion fail before audio/I/O.
Offline stdlib only; optional eSpeak and deterministic tones stay unchanged.

v7 adds chapter WAV directories through the existing write_wav(text, path) route:
  wav "[chapter 1] Hello!\n[chapter 2] [budha] Goodbye!" chapters --tones
Use actual newlines. Labels are case-insensitive, standalone or before text;
positive unique chapter numbers (1..9999) name chapter-N.wav in PATH (a directory).
No combined WAV is made. Plain text still writes the same single WAV as before.
To regenerate only one chapter: wav TEXT chapters --chapter 2 --replace.
Python: write_chapters(TEXT, directory, chapter=2, replace=True); write_wav
accepts the same optional chapter/replace keywords. No other chapter is rendered
or changed. Without --replace existing files fail; replace requires --chapter.
Vazir's unchanged text/path interface accepts chapter scripts and returns PATH,
now the chapter directory. tokenize/synthesize remain the single-WAV/token APIs.
Chapter scripts allow 100,000 characters before/after NFKC normalization, words
up to 800 characters; chunks still obey the existing 1,000-character expansion
limit. Blank lines are ignored. Empty/duplicate/malformed labels, preamble text,
invalid character tags/numbers and tokenless chunks fail before audio or files.
Chunk boundaries add normal line-join prosody; no seamless audiobook guarantee.
Each chapter has a consistent WAV format, with per-chapter tone fallback for
mixed speech formats. I/O failure may leave earlier completed chapter files.
Offline, stdlib only; no models/network. Tests include mocked failure/fallback.

v6 adds line voices: wav "[narrator] Hello!\n[budha] Namaste!\n[bachcha] Hi!" story.wav.
Use actual newlines between lines. Labels are case-insensitive; blank lines are
ignored, untagged lines use narrator. Unknown/incomplete/empty labels fail.
Presets: narrator pitch 50/normal, budha 30/slow, bachcha 75/fast.
Non-normal --speed overrides preset speed for all lines. Pitch uses eSpeak -p
or tone frequency scaling; these are stylized cues, not cloned voices.
No new CLI options or dependencies; tagged text also works through Vazir's
existing voice text/path route. Unmarked text and tokenize stay unchanged.
Mixed engine/fallback formats rerender the complete story as tones.

v5 adds punctuation pauses and slow/normal/fast speed control.
Use wav TEXT PATH --speed slow (also normal/fast); Python synthesize/write_wav
accept keyword-only speed, default normal. Invalid speed raises ValueError.
Speech delegates punctuation to offline eSpeak NG, using 120/175/240 words/min;
normal retains the engine default. Tone fallback inserts 180/360/440 ms pauses
for comma/stop/question; repeated marks use the longest pause. Speed scales
tone and pause duration, keeping pitch. Token API is unchanged.
v4 expands numbers/dates before speech and tone rendering (stdlib only).
Auto detects Hindi/Urdu scripts, otherwise English; --voice hi/ur selects
Roman Hindi/Urdu number cues (15 -> pandrah; 2026 -> do hazaar chhabbis).
Dates: YYYY-MM-DD or day-first DD/MM/YYYY / DD-MM-YYYY, validated calendar;
invalid/incomplete numeric dates raise ValueError. Numeric punctuation grouping
and alphanumeric identifiers are left uninterpreted. No new dependencies.
Input is Unicode text (at most 1,000 characters before/after expansion).
Tokens are JSON on stdout. WAV uses optional offline eSpeak NG speech with
Hindi (hi), Urdu (ur), or English (en); auto detects script, not language.
Use --voice hi for Roman Hindi or --voice ur for Roman Urdu. If the engine
is unavailable or fails, use the original mono 16-bit PCM tones at 16 kHz
using approximate Roman cues for Urdu script. --tones forces v1. No recognition.
Unsupported characters are boundaries; empty/tokenless input raises ValueError.
Non-string input raises TypeError. CLI errors exit nonzero; WAV files are never
overwritten. Offline WAV analysis supports integer PCM (8/16/24/32-bit, up to 8 channels,
64 MiB). suno emits JSON duration, RMS/peak loudness and silence segments;
trim/normalize create new WAV files. No transcription. Invalid/truncated WAV
raises ValueError; missing/existing paths raise OSError. No network, models or audio device. The Python API defaults
to v1 tones; pass voice="auto", "hi", "ur", or "en" to opt into speech.
"""


import argparse
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import unicodedata
import wave
from pathlib import Path
from tempfile import TemporaryDirectory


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




def _normalize(text):
    if not isinstance(text, str):
        raise TypeError('text must be str')
    if len(text) > LIMIT:
        raise ValueError('text exceeds 1,000 characters')
    text = unicodedata.normalize('NFKC', text).lower()
    if len(text) > LIMIT:
        raise ValueError('normalized text exceeds 1,000 characters')
    return text




# v11: explicit silence, independent of punctuation and speaking speed.
_PAUSE_TAG = re.compile(r'\[pause\b[^\]]*(?:\]|$)', re.I)


def _custom_parts(text):
    """Alternating text/seconds; validate all labels before any audio or I/O."""
    result, end, total = [], 0, 0.0
    for match in _PAUSE_TAG.finditer(text):
        label = re.fullmatch(r'\[pause[ \t]+([0-9]+(?:\.[0-9]+)?)[ \t]*(ms|s|seconds)?\]', match[0], re.I)
        if label is None:
            raise ValueError('use [pause 2], [pause 0.5s], or [pause 250ms]')
        seconds = float(label[1]) / (1000 if (label[2] or '').lower() == 'ms' else 1)
        total += seconds
        if not math.isfinite(seconds) or not 0 <= seconds <= 60 or total > 120:
            raise ValueError('pause must be 0..60 seconds; total at most 120 seconds per chunk')
        result.extend((text[end:match.start()], seconds))
        end = match.end()
    result.append(text[end:])
    return result


def _without_custom(text):
    return ''.join(part if isinstance(part, str) else ' ' for part in _custom_parts(text))


def _custom_audio(text, voice, speed, pitch, whisper=False):
    tokenize(text)  # validate entire utterance before starting an engine
    segments, current = [], ''
    for marked, part in _emphasis_parts(text):
        for fragment in _custom_parts(part):
            if isinstance(fragment, str):
                current += ('*' + fragment.strip() + '*' if marked and fragment.strip() else fragment)
            else:
                segments.extend((current, fragment))
                current = ''
    segments.append(current)
    selected = _voice_for(_without_custom(text), voice) if voice is not None else None

    def render(engine_voice):
        chunks, format_ = [], None
        for segment in segments:
            if not isinstance(segment, str) or not segment.strip():
                chunks.append(segment)
                continue
            if any(c.isalpha() for c in segment):
                data = synthesize(segment, voice=engine_voice, speed=speed,
                                  _pitch=pitch, _lines=False, _whisper=whisper)
                with wave.open(io.BytesIO(data), 'rb') as wav:
                    params = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate())
                    frames = wav.readframes(wav.getnframes())
                if format_ is not None and params != format_:
                    return None
                format_ = params
                chunks.append(frames)
            else:
                chunks.append(sum(max(_PAUSES[c] for c in m[0]) * 175 / _speed_value(speed)
                                  for m in re.finditer(r'[,،.۔?؟।]+', segment)))
        if format_ is None:
            raise ValueError('no supported text tokens')
        channels, width, rate = format_
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams((channels, width, rate, 0, 'NONE', 'not compressed'))
            for chunk in chunks:
                if isinstance(chunk, bytes):
                    wav.writeframesraw(chunk)
                elif isinstance(chunk, (int, float)):
                    silence = bytes([128]) if width == 1 else bytes(width)
                    wav.writeframesraw(silence * channels * round(rate * chunk))
        return output.getvalue()
    return render(selected) or render(None)


# Line-local delivery: False=normal, True=whisper, shout=loud, sad=soft/slow/low, happy=bright/fast/high.
# Keep the existing private whisper plumbing and public interface compatible.
_WHISPER_TAG = re.compile(r'\[(?:whisper|shout|sad|happy|angry|question)\b[^\]\n]*(?:\]|$)', re.I | re.M)


def _whisper_parts(text):
    parts = []
    for line in text.splitlines(keepends=True):
        end, quiet = 0, False
        for match in _WHISPER_TAG.finditer(line):
            if match[0].lower() not in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]'):
                raise ValueError('use [whisper], [shout], [sad], [happy] or [angry] followed by spoken text')
            fragment = line[end:match.start()]
            if quiet and not any(c.isalnum() for c in _without_custom(fragment)):
                raise ValueError('empty delivery section')
            parts.append((quiet, fragment))
            end, quiet = match.end(), ({'[shout]': 'shout', '[sad]': 'sad', '[happy]': 'happy', '[angry]': 'angry', '[question]': 'question'}.get(match[0].lower(), True))
        fragment = line[end:]
        if quiet and not any(c.isalnum() for c in _without_custom(fragment)):
            raise ValueError('empty delivery section')
        parts.append((quiet, fragment))
    return parts


def _without_whisper(text):
    return ''.join(part for _, part in _whisper_parts(text))


def _whisper_audio(text, voice, speed, pitch):
    parts = _whisper_parts(text)
    for _, part in parts:
        if any(c.isalpha() for c in _without_custom(part)):
            tokenize(part)  # every section validated before starting any engine
        else:
            _custom_parts(part)
            _emphasis_parts(part)
    selected = _voice_for(_without_whisper(text), voice) if voice is not None else None

    def render(engine_voice):
        chunks, format_ = [], None
        for quiet, part in parts:
            if any(c.isalpha() for c in _without_custom(part)):
                data = synthesize(part, voice=engine_voice, speed=speed,
                                  _pitch=pitch, _lines=False, _whisper=False if quiet == 'question' else quiet)
                if quiet == 'question':
                    data = _question_wav(data)
                with wave.open(io.BytesIO(data), 'rb') as wav:
                    params = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate())
                    frames = wav.readframes(wav.getnframes())
                if format_ is not None and params != format_:
                    return None
                format_ = params
                chunks.append(frames)
            else:
                seconds = sum(p for p in _custom_parts(part) if not isinstance(p, str))
                seconds += sum(max(_PAUSES[c] for c in m[0]) * 175 / _speed_value(speed)
                               for m in re.finditer(r'[,،.۔?؟।]+', part))
                chunks.append(seconds)
        if format_ is None:
            raise ValueError('no supported text tokens')
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            channels, width, rate = format_
            wav.setparams((*format_, 0, 'NONE', 'not compressed'))
            for chunk in chunks:
                silence = bytes([128]) if width == 1 else bytes(width)
                wav.writeframesraw(chunk if isinstance(chunk, bytes) else
                                   silence * channels * round(rate * chunk))
        return output.getvalue()
    return render(selected) or render(None)


# v4: deliberately bounded, deterministic speech text expansion (stdlib only).
_SMALL_EN = ('zero one two three four five six seven eight nine ten eleven twelve '
             'thirteen fourteen fifteen sixteen seventeen eighteen nineteen').split()
_SMALL_HI = ('shunya ek do teen chaar paanch chhah saat aath nau das gyarah barah terah chaudah pandrah solah satrah atharah unnis '
             'bees ikkis bais teis chaubis pachchis chhabbis sattais atthais untis '
             'tees ikattis battis taintis chauntis paintis chhattis saintis adtis untalis '
             'chalis iktalis bayalis taintalis chawalis paintalis chhiyalis saintalis adtalis unchas '
             'pachas ikyavan bavan tirpan chauvan pachpan chhappan sattavan atthavan unsath '
             'saath iksath baasath tirsath chaunsath painsath chhiyasath sadsath adsath unhattar '
             'sattar ikhattar bahattar tihattar chauhattar pachhattar chhihattar satattar athattar unasi '
             'assi ikyasi bayasi tirasi chaurasi pachasi chhiyasi sattasi atthasi navasi '
             'nabbe ikyanve baanve tiranve chauranve pachanve chhiyanve sattanve atthanve ninyanve').split()


def _voice_for(text, voice):
    if voice not in (None, 'auto', 'hi', 'ur', 'en'):
        raise ValueError('voice must be auto, hi, ur, or en')
    if voice not in (None, 'auto'):
        return voice
    if re.search(r'[؀-ۿ]', text):
        return 'ur'
    if re.search(r'[ऀ-ॿ]', text):
        return 'hi'
    # Roman Hindi/Urdu needs --voice hi/ur, just as speech did before v4.
    return 'en'


def _integer_words(n, language):
    if language == 'en':
        if n < 20:
            return _SMALL_EN[n]
        if n < 100:
            return ('twenty thirty forty fifty sixty seventy eighty ninety'.split()[n // 10 - 2]
                    + (' ' + _SMALL_EN[n % 10] if n % 10 else ''))
        scales = ((1000000000, 'billion'), (1000000, 'million'),
                  (1000, 'thousand'), (100, 'hundred'))
    else:
        if n < 100:
            return ('sifar' if language == 'ur' and n == 0 else _SMALL_HI[n])
        scales = ((10000000, 'crore'), (100000, 'lakh'), (1000, 'hazaar'), (100, 'sau'))
    for scale, word in scales:
        if n >= scale:
            return (_integer_words(n // scale, language) + ' ' + word
                    + (' ' + _integer_words(n % scale, language) if n % scale else ''))



# v10: explicit single-token spelling, expanded before numeric interpretation.
_SPELL = re.compile(r'(?<![\w])spell:[ \t]*([^\s*.,!?،؛؟।॥]+)?')
_LETTER_NAMES = dict(zip('abcdefghijklmnopqrstuvwxyz',
    'ay bee see dee ee eff gee aitch eye jay kay el em en oh pee cue ar ess tee you vee double-you ex why zee'.split()))


# Explicit script letter names; vowel signs are named, not transliterated.
_URDU_LETTERS = dict(zip(
    'اآأإٱبپتٹثجچحخدڈذرڑزژسشصضطظعغفقکكگلمنںوهھۃةؤیيئۓےء',
    'alif|alif madd|alif hamza|alif hamza|alif|be|pe|te|tte|se|jeem|che|bari he|khe|daal|ddaal|zaal|re|rre|ze|zhe|seen|sheen|suad|zuad|toe|zoe|ain|ghain|fe|qaaf|kaaf|kaaf|gaaf|laam|meem|noon|noon ghunna|wao|he|do chashmi he|he|te marbuta|wao hamza|ye|ye|ye hamza|bari ye hamza|bari ye|hamza'.split('|')))
_HINDI_LETTERS = dict(zip(
    'अआइईउऊऋॠऌॡऍऎएऐऑऒओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',
    'a|aa|i|ee|u|oo|ri|ree|li|lee|ae|e|e|ai|aw|o|o|au|ka|kha|ga|gha|nga|cha|chha|ja|jha|nya|tta|ttha|dda|ddha|nna|ta|tha|da|dha|na|pa|pha|ba|bha|ma|ya|ra|la|va|sha|ssha|sa|ha|lla'.split('|')))
_HINDI_LETTERS.update(dict(zip('ािीुूृॄॢॣॅॆेैॉॊोौंँः़्ऽ',
    'aa|i|ee|u|oo|ri|ree|li|lee|ae|e|e|ai|aw|o|o|au|anusvar|chandrabindu|visarg|halant|nukta|avagraha'.split('|'))))
_SCRIPT_LETTERS = dict(_URDU_LETTERS, **_HINDI_LETTERS)
_SPELL_MARKS = set('‌‍ـٰ') | {chr(n) for n in range(0x64b, 0x660)}


def _expand_spelling(text):
    def replace(match):
        names = []
        has_letter = False
        for c in match.group(1) or '':
            if c in _LETTER_NAMES:
                names.append(_LETTER_NAMES[c])
                has_letter = True
            elif c in _SCRIPT_LETTERS:
                names.append(_SCRIPT_LETTERS[c])
                has_letter |= unicodedata.category(c).startswith('L')
            elif c.isdecimal():
                names.append(_SMALL_EN[unicodedata.decimal(c)])
                has_letter = True
            elif c not in _SPELL_MARKS:
                raise ValueError('spell: requires letters or compact decimal digits')
        if not has_letter:
            raise ValueError('spell: requires a word or compact phone number')
        return ' '.join(names)
    result = _SPELL.sub(replace, text)
    if len(result) > LIMIT:
        raise ValueError('spelling expansion exceeds 1,000 characters')
    return result


def expand_numbers(text, voice='auto'):
    """Expand decimal digits and dates before rendering; returns normalized text.

    Auto: script-based hi/ur, otherwise English; hi/ur words are Roman cues.
    ISO YYYY-MM-DD and day-first DD/MM/YYYY or DD-MM-YYYY dates use real
    calendar validation and cardinal day/month/year. Ambiguous slash dates
    are always day-first. Invalid/incomplete numeric dates fail closed.
    Signed integers, decimal fractions, Unicode decimal digits and leading
    zero identifiers work; >9 digits are read digit-by-digit. Grouped numbers,
    scientific notation and numbers glued to letters are not interpreted.
    Both original and expanded text must fit LIMIT. No I/O or external engine.
    """
    from datetime import date
    text = _normalize(text)
    if _WHISPER_TAG.search(text):
        _custom_parts(text)
        _whisper_parts(text)
        result = ''.join(part if i % 2 else expand_numbers(part, voice) if part.strip() else part
                         for i, part in enumerate(re.split('(' + _WHISPER_TAG.pattern + ')', text, flags=re.I | re.M)))
        if len(result) > LIMIT:
            raise ValueError('expanded text exceeds 1,000 characters')
        return result
    parts = _custom_parts(text)
    if len(parts) > 1:
        language = _voice_for(_without_custom(text), voice)
        result = ''.join(expand_numbers(part, language) if i % 2 == 0 else part
                         for i, part in enumerate(re.split('(' + _PAUSE_TAG.pattern + ')', text, flags=re.I)))
        if len(result) > LIMIT:
            raise ValueError('expanded text exceeds 1,000 characters')
        return result
    text = _expand_spelling(text)
    language = _voice_for(text, voice)
    text = ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)

    def number(raw):
        sign = ''
        if raw[:1] in ('-', '+'):
            sign = ({'en': 'minus', 'hi': 'minus', 'ur': 'minus'}[language]
                    if raw[0] == '-' else 'plus') + ' '
            raw = raw[1:]
        whole, dot, fraction = raw.partition('.')
        if len(whole) > 9 or (len(whole) > 1 and whole[0] == '0'):
            words = ' '.join(_integer_words(int(c), language) for c in whole)
        else:
            words = _integer_words(int(whole), language)
        if dot:
            words += (' point ' if language == 'en' else ' dashamlav ' if language == 'hi' else ' ashariya ')
            words += ' '.join(_integer_words(int(c), language) for c in fraction)
        return sign + words

    def replace(match):
        raw = match.group()
        if '/' in raw or '-' in raw[1:]:
            sep = '/' if '/' in raw else '-'
            parts = raw.split(sep)
            if len(parts) != 3 or not all(parts):
                raise ValueError('incomplete numeric date')
            if len(parts[0]) == 4 and sep == '-':
                year, month, day = map(int, parts)
            elif len(parts[2]) == 4:
                day, month, year = map(int, parts)
            else:
                raise ValueError('date requires four-digit year')
            date(year, month, day)
            months = ('january february march april may june july august september october november december'
                      if language == 'en' else
                      'janvari farvari march april mai june july agast sitambar aktubar navambar disambar').split()
            return number(str(day)) + ' ' + months[month - 1] + ' ' + number(str(year))
        return number(raw)

    # Match complete date-shaped runs first: never read half an invalid date.
    pattern = r'(?<![\w.,/+-])(?:[0-9]+(?:[/-][0-9]*)+|[+-]?[0-9]+(?:\.[0-9]+)?)(?![\w,/+-]|\.[0-9])'
    result = re.sub(pattern, replace, text)
    if len(result) > LIMIT:
        raise ValueError('expanded text exceeds 1,000 characters')
    return result


def _text_selftest():
    assert len(_SMALL_HI) == 100
    assert expand_numbers('15 2026', 'hi') == 'pandrah do hazaar chhabbis'
    assert expand_numbers('15 2026', 'ur') == 'pandrah do hazaar chhabbis'
    assert expand_numbers('15.') == 'fifteen.'
    assert expand_numbers('15 2026') == 'fifteen two thousand twenty six'
    assert expand_numbers('१५ ۲۰۲۶', 'hi') == 'pandrah do hazaar chhabbis'
    assert expand_numbers('2026-12-29') == 'twenty nine december two thousand twenty six'
    assert expand_numbers('29/12/2026', 'hi') == 'untis disambar do hazaar chhabbis'
    assert expand_numbers('29-02-2024', 'ur') == 'untis farvari do hazaar chaubis'
    assert expand_numbers('  -15 +2 001 1.05  ') == '  minus fifteen plus two zero zero one one point zero five  '
    assert expand_numbers('Hello नमस्ते!') == 'hello नमस्ते!'
    assert expand_numbers('v4 1,000 2e3') == 'v4 1,000 2e3'
    assert expand_numbers(expand_numbers('15')) == expand_numbers('15')
    assert tokenize('15') == tokenize('fifteen')
    for value, choice, error in [('31/02/2026', 'en', ValueError),
                                  ('2026-12-', 'hi', ValueError),
                                  ('15/08', 'ur', ValueError),
                                  ('2026-02-29', 'en', ValueError),
                                  ('15', 'xx', ValueError),
                                  (None, 'en', TypeError),
                                  ('9 ' * 500, 'en', ValueError)]:
        try:
            expand_numbers(value, choice)
        except error:
            pass
        else:
            raise AssertionError('expected text expansion rejection')
    print('vazir_voice v4 text: PASS (numbers, dates, Unicode, messy, incomplete, failures)')


# v9: explicit star-delimited emphasis; no change to unmarked utterances.
def _emphasis_parts(text):
    parts = text.split('*')
    if len(parts) % 2 == 0:
        raise ValueError('unfinished emphasis: use *word*')
    for marked in parts[1::2]:
        marked = _without_custom(marked)
        if (not marked.strip() or '\n' in marked or '\r' in marked
                or not any(c.isalpha() for c in marked)
                or any(not (c.isalpha() or c.isspace() or
                            unicodedata.category(c).startswith('M')) for c in marked)):
            raise ValueError('emphasis requires spoken words inside *stars*')
    return [(i % 2 == 1, part) for i, part in enumerate(parts)]


def tokenize(text, *, pronunciations=None):
    """Return spelling cues separated by <gap>; pronunciation is approximate."""
    text = apply_pronunciations(text, pronunciations)
    text = _without_custom(_without_whisper(expand_numbers(text))).translate(URDU_CUES)
    text = "".join(part for _, part in _emphasis_parts(text))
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




URDU_CUES = str.maketrans(dict(zip(
    'اآبپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگلمنںوہھءییےئؤةك',
    'a aa b p t tt s j ch h kh d dd z r rr z zh s sh s z t z a gh f q k g l m n n o h h a y y e y o h k'.split(),
)))



_SPEEDS = {'slow': 120, 'normal': 175, 'fast': 240}
_PAUSES = {',': 0.18, '،': 0.18, '.': 0.36, '۔': 0.36,
           '?': 0.44, '؟': 0.44, '।': 0.36}


def _speed_value(speed):
    if not isinstance(speed, str) or speed not in _SPEEDS:
        raise ValueError('speed must be slow, normal, or fast')
    return _SPEEDS[speed]


def _tone_tokens(text):
    # Keep the public tokenizer and its integration contract unchanged.
    _emphasis_parts(text)  # validate all markers before any rendering
    tokenize(text)  # reject tokenless input, even if it contains punctuation
    result = []
    for part in re.split(r'([,،.۔?؟।]+)', text):
        if not part:
            continue
        if all(char in _PAUSES for char in part):
            # One bounded pause for repeated/mixed punctuation, not one per mark.
            result.append('<pause:%s>' % max(_PAUSES[c] for c in part))
        else:
            if '*' not in text:
                try:
                    result.extend(tokenize(part))
                except ValueError:
                    pass
                continue
            for emphasized, fragment in _emphasis_parts(part):
                try:
                    cues = tokenize(fragment)
                except ValueError:
                    continue  # whole utterance validated; ignore unsupported fragments
                if fragment[:1].isspace() and result and not result[-1].startswith('<'):
                    result.append('<gap>')
                result.extend(('!' + t if emphasized and not t.startswith('<') else t)
                              for t in cues)
                if fragment[-1:].isspace():
                    result.append('<gap>')
    return result


def _prosody_selftest():
    from unittest.mock import patch

    def frames(text, speed='normal'):
        with wave.open(io.BytesIO(synthesize(text, speed=speed)), 'rb') as wav:
            return wav.getnframes()

    assert frames('hello', 'slow') > frames('hello') > frames('hello', 'fast')
    assert frames('hello, world') < frames('hello. world') < frames('hello? world')
    assert frames('hello???') == frames('hello?')
    assert frames('hello،') == frames('hello,')
    assert frames('hello؟') == frames('hello?')
    assert frames('  hello,  🙂 world?  ') > frames('hello world')
    assert frames('12.5') == frames('twelve point five')
    for value in ('', 'SLOW', 'turbo', None, True, 1, []):
        try:
            synthesize('hello', speed=value)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid speed accepted')
    for text in ('???', ' , . ', '2026-12-'):
        try:
            synthesize(text, speed='slow')
        except ValueError:
            pass
        else:
            raise AssertionError('incomplete/tokenless input accepted')
    data = synthesize('hello')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = data
        for speed, rate in _SPEEDS.items():
            assert synthesize('hello, world?', voice='en', speed=speed) == data
            command = run.call_args.args[0]
            assert run.call_args.kwargs['input'] == b'hello, world?'
            if speed != 'normal':
                assert command[-2:] == ['-s', str(rate)]
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('hello, world?', voice='en', speed='slow') == synthesize('hello, world?', speed='slow')
    print('vazir_voice v5: PASS (pauses, speed, messy, incomplete, failures, speech fallback)')


# v6: line-oriented character presets; no speaker cloning or network.
_CHARACTERS = {'narrator': (50, 'normal'), 'budha': (30, 'slow'),
               'bachcha': (75, 'fast')}


def _story_lines(text, voice):
    text = _normalize(text)
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        character = 'narrator'
        if line.startswith('[') and not re.match(r'\[(?:pause|whisper|shout|sad|happy|angry|question)\b', line, re.I):
            match = re.fullmatch(r'\[([a-z]+)\]\s*(.+)', line)
            if match is None or match[1] not in _CHARACTERS:
                raise ValueError('expected [narrator], [budha], or [bachcha] and text')
            character, line = match.groups()
        line = expand_numbers(line, voice)
        tokenize(line)  # validate every line before starting an engine
        lines.append((character, line))
    if not lines:
        raise ValueError('empty story')
    if sum(len(line) for _, line in lines) > LIMIT:
        raise ValueError('expanded story exceeds 1,000 characters')
    return lines


def _story(text, voice, speed):
    return _render_story_lines(_story_lines(text, voice), voice, speed)


def _render_story_lines(lines, voice, speed):
    def render(selected_voice):
        parts, format_ = [], None
        for character, line in lines:
            pitch, preset_speed = _CHARACTERS[character]
            data = synthesize(line, voice=selected_voice,
                              speed=preset_speed if speed == 'normal' else speed,
                              _pitch=pitch, _lines=False)
            with wave.open(io.BytesIO(data), 'rb') as wav:
                current = (wav.getnchannels(), wav.getsampwidth(), wav.getframerate())
                if format_ is not None and current != format_:
                    return None
                format_ = current
                parts.append(wav.readframes(wav.getnframes()))
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams((*format_, 0, 'NONE', 'not compressed'))
            wav.writeframes(b''.join(parts))
        return output.getvalue()

    # Mixed speech/fallback sample rates must never be joined incorrectly.
    data = render(voice)
    return data if data is not None else render(None)


def _character_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def frames(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.getnframes()

    text = '[narrator] Hello!\n[budha] Hello!\n[bachcha] Hello!'
    data = synthesize(text)
    assert data == synthesize(text)
    pieces = [synthesize('hello!', speed=s, _pitch=p)
              for p, s in _CHARACTERS.values()]
    assert frames(data) == sum(frames(p) for p in pieces)
    assert frames(pieces[1]) > frames(pieces[0]) > frames(pieces[2])
    assert synthesize('hello', _pitch=30) != synthesize('hello', _pitch=75)
    assert _story_lines(' \n [BUDHA] 15! \n\nhello ', 'hi') == [
        ('budha', 'pandrah!'), ('narrator', 'hello')]
    for bad in ('[budha]', '[budha', '[unknown] hello', '[bachcha] ???',
                '[budha] 2026-12-', '[narrator] ' + 'a' * LIMIT):
        try:
            synthesize(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('expected story rejection')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize(text, voice='auto') == data
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = synthesize('hello')
        synthesize(text, voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert [c[c.index('-p') + 1] for c in commands] == ['50', '30', '75']
        assert [c[c.index('-s') + 1] for c in commands] == ['175', '120', '240']
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize(text, voice='en') == data
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'story.wav'
        write_wav(text, path)
        assert path.read_bytes() == data
        try:
            write_wav(text, path)
        except FileExistsError:
            pass
        else:
            raise AssertionError('overwrote story')
    print('vazir_voice v6: PASS (characters, pitch, speed, messy, incomplete, failures, fallback)')


def synthesize(text, *, voice=None, speed='normal', _pitch=None, _lines=True, pronunciations=None, _whisper=False):
    text = apply_pronunciations(text, pronunciations)
    rate = _speed_value(speed)
    """Return WAV bytes without touching disk; invalid input fails before rendering."""
    if _lines and isinstance(text, str) and any(line.lstrip().startswith('[') and not re.match(r'\[(?:pause|whisper|shout|sad|happy|angry|question)\b', line.lstrip(), re.I) for line in text.splitlines()):
        return _story(text, voice, speed)
    text = expand_numbers(text, voice)
    if _WHISPER_TAG.search(text):
        return _whisper_audio(text, voice, speed, _pitch)
    if len(_custom_parts(text)) > 1:
        return _custom_audio(text, voice, speed, _pitch, _whisper)
    if voice is not None:
        speech = _speech(text, voice, speed=speed, pitch=_pitch, whisper=_whisper)
        if speech is not None:
            return speech
        text = _normalize(text).translate(URDU_CUES)
    tokens = _tone_tokens(text)
    bank = {}
    for key in dict.fromkeys(tokens):
        emphasized = key.startswith('!')
        token = key[1:] if emphasized else key
        if token.startswith('<pause:'):
            bank[token] = bytes(2 * round(RATE * float(token[7:-1]) * 175 / rate))
            continue
        if token == '<gap>':
            bank[token] = bytes(2 * round(640 * 175 / rate))
            continue
        voiced = token in {'a', 'aa', 'i', 'ee', 'u', 'oo', 'e', 'ai', 'o', 'au', 'ri', 'uh'}
        length = round((1120 if voiced else 640) * 175 / rate * (1.3 if emphasized else 1) * (0.65 if _whisper is True else 1.25 if _whisper == 'sad' else 0.75 if _whisper == 'angry' else 0.85 if _whisper == 'happy' else 1))
        frequency = 180 + sum((i + 1) * ord(c) for i, c in enumerate(token)) % 380
        tone_pitch = max(0, (50 if _pitch is None else _pitch) - 20) if _whisper is True else min(99, (50 if _pitch is None else _pitch) + 15) if _whisper == 'shout' else max(0, (50 if _pitch is None else _pitch) - 15) if _whisper == 'sad' else min(99, (50 if _pitch is None else _pitch) + 20) if _whisper == 'angry' else min(99, (50 if _pitch is None else _pitch) + 10) if _whisper == 'happy' else _pitch
        if tone_pitch is not None:
            frequency *= 2 ** ((tone_pitch - 50) / 50)
        signal = bytearray(2 * length)
        for j in range(length):
            phase = math.tau * frequency * j / RATE
            envelope = min(1.0, j / 96, (length - 1 - j) / 96)
            sample = (9500 if emphasized else 6500) * (0.25 if _whisper is True else 1.65 if _whisper == 'shout' else 0.55 if _whisper == 'sad' else 1.85 if _whisper == 'angry' else 1.15 if _whisper == 'happy' else 1) * envelope * (math.sin(phase) + 0.25 * math.sin(2 * phase))
            struct.pack_into('<h', signal, 2 * j, int(sample))
        bank[key] = signal
    output = io.BytesIO()
    with wave.open(output, 'wb') as wav:
        wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        wav.writeframes(_natural_tones(tokens, bank))
    return output.getvalue()




def _breath_pcm(pcm):
    """Bounded deterministic stress arch and soft release; mono signed 16-bit PCM.

    No noise, random state, new silence, or time stretching: explicit pauses,
    speed, character pitch and whisper gain retain their existing meanings.
    """
    count = len(pcm) // 2
    output = bytearray(len(pcm))
    for i, (sample,) in enumerate(struct.iter_unpack('<h', pcm)):
        position = i / max(1, count - 1)
        gain = (0.86 + 0.14 * math.sin(math.pi * position))
        gain *= 1 - 0.18 * position ** 6
        struct.pack_into('<h', output, i * 2, round(sample * gain))
    return bytes(output)


def _natural_tones(tokens, bank):
    """Reset the stress/release contour at punctuation, never alter silence."""
    chunks, phrase = [], bytearray()
    for token in tokens:
        if token.startswith('<pause:'):
            chunks.extend((_breath_pcm(phrase), bank[token]))
            phrase.clear()
        else:
            phrase.extend(bank[token])
    chunks.append(_breath_pcm(phrase))
    return b''.join(chunks)


def _natural_parts(parts):
    """Piper phrase text or silence seconds; coalesce mixed punctuation runs."""
    for marked, text in parts:
        for part in re.split(r'([,،.۔?؟।]+)', text):
            if part and all(c in _PAUSES for c in part):
                yield False, max(_PAUSES[c] for c in part)
            elif part.strip():
                yield marked, part


def _neural(parts, voice, rate, pitch, whisper):
    """Use only explicitly configured local Piper models; never download."""
    model = os.environ.get('VAZIR_PIPER_MODEL_' + voice.upper())
    engine = shutil.which('piper') if model else None
    if not engine:
        return None
    try:
        model = Path(model).expanduser().resolve()
        config = Path(str(model) + '.json')
        if not (model.is_file() and config.is_file()):
            return None
        frames = bytearray()
        with TemporaryDirectory(prefix='vazir-piper-') as directory:
            output = Path(directory) / 'speech.wav'
            for marked, part in _natural_parts(parts):
                if isinstance(part, (int, float)):
                    frames.extend(bytes(2 * round(22050 * part * 175 / rate)))
                    continue
                if not part.strip():
                    continue
                shift = 2 ** (((50 if pitch is None else pitch) - 50 +
                               (5 if marked else 0) - (12 if whisper is True else -15 if whisper == 'shout' else 15 if whisper == 'sad' else -20 if whisper == 'angry' else -10 if whisper == 'happy' else 0)) / 100)
                subprocess.run([engine, '--model', str(model), '--config', str(config),
                                '--output_file', str(output), '--length_scale',
                                str(175 / rate * shift)],
                               input=(part.strip() + '\n').encode('utf-8'),
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               check=True, timeout=30)
                with wave.open(str(output), 'rb') as source:
                    hz = source.getframerate()
                    count = source.getnframes()
                    if (source.getnchannels(), source.getsampwidth()) != (1, 2) or not 0 < count <= hz * 600:
                        return None
                    pcm = source.readframes(count)
                    if len(pcm) != 2 * count:
                        return None
                output.unlink()
                pcm = _breath_pcm(pcm)
                samples = struct.unpack('<' + str(count) + 'h', pcm)
                step = hz * shift / 22050
                gain = (1.22 if marked else 1) * (0.25 if whisper is True else 1.65 if whisper == 'shout' else 0.55 if whisper == 'sad' else 1.85 if whisper == 'angry' else 1.15 if whisper == 'happy' else 1)
                for i in range(max(1, round(count / step))):
                    at = min(count - 1, i * step)
                    left = int(at)
                    sample = samples[left] + (at - left) * (samples[min(left + 1, count - 1)] - samples[left])
                    frames.extend(struct.pack('<h', max(-32768, min(32767, round(gain * sample)))))
        if not frames:
            return None
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
            wav.writeframes(frames)
        return output.getvalue()
    except (OSError, subprocess.SubprocessError, wave.Error, EOFError, ValueError):
        return None


def _neural_selftest():
    from unittest.mock import patch
    with TemporaryDirectory() as directory:
        model = Path(directory) / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_UR': str(model)}), patch.object(shutil, 'which', return_value='piper'):
            def render(args, **kwargs):
                assert kwargs['input'].decode() == 'سلام\n'
                with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                    wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
                    wav.writeframes(struct.pack('<h', 1000) * 100)
            with patch.object(subprocess, 'run', side_effect=render) as runner:
                data = _speech('سلام', 'auto')
                with wave.open(io.BytesIO(data), 'rb') as wav:
                    assert wav.getnframes() == 100
                assert runner.call_count == 1
            with patch.object(subprocess, 'run', side_effect=subprocess.TimeoutExpired('piper', 30)):
                assert _neural([(False, 'سلام')], 'ur', 175, None, False) is None
            model.unlink()
            assert _neural([(False, 'سلام')], 'ur', 175, None, False) is None


def _speech(text, voice, *, speed='normal', pitch=None, whisper=False):
    rate = _speed_value(speed)
    text = _normalize(text)
    if voice not in ('auto', 'hi', 'ur', 'en'):
        raise ValueError('voice must be auto, hi, ur, or en')
    if not any(char.isalpha() for char in text):
        raise ValueError('no supported text tokens')
    if voice == 'auto':
        if re.search(r'[؀-ۿ]', text):
            voice = 'ur'
        elif re.search(r'[ऀ-ॿ]', text):
            voice = 'hi'
        else:
            voice = 'en'
    parts = _emphasis_parts(text)
    if whisper == 'sad':
        rate = max(1, round(rate * 0.8))
    elif whisper == 'angry':
        rate = max(1, round(rate / 0.75))
    elif whisper == 'happy':
        rate = max(1, round(rate / 0.85))
    neural = _neural(parts, voice, rate, pitch, whisper)
    if neural is not None:
        return neural
    markup = '*' in text
    if markup:
        from html import escape
        text = ''.join('<prosody volume="loud" pitch="high">' + escape(part) +
                       '</prosody>' if marked else escape(part)
                       for marked, part in parts)
    if whisper == 'shout':
        pitch = min(99, (50 if pitch is None else pitch) + 15)
    elif whisper == 'sad':
        pitch = max(0, (50 if pitch is None else pitch) - 15)
    elif whisper == 'angry':
        pitch = min(99, (50 if pitch is None else pitch) + 20)
    elif whisper == 'happy':
        pitch = min(99, (50 if pitch is None else pitch) + 10)
    elif whisper:
        pitch = max(0, (50 if pitch is None else pitch) - 20)
    engine = shutil.which('espeak-ng')
    if engine is None:
        return None
    try:
        result = subprocess.run(
            [engine, '-v', voice, '--stdout', '--stdin'] + (['-a', '200'] if whisper == 'shout' else ['-a', '55'] if whisper == 'sad' else ['-a', '200'] if whisper == 'angry' else ['-a', '115'] if whisper == 'happy' else ['-a', '25'] if whisper else []) + (['-m'] if markup else []) +
            ([] if speed == 'normal' and pitch is None else ['-s', str(rate)]) +
            ([] if pitch is None else ['-p', str(pitch)]),
            input=text.encode('utf-8'), stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, check=True, timeout=15,
        )
        # eSpeak streams a WAV with placeholder lengths; write a finite header.
        with wave.open(io.BytesIO(result.stdout), 'rb') as source:
            frames = source.readframes(len(result.stdout) // source.getsampwidth())
            params = source.getparams()
        if not frames or len(frames) % (params.nchannels * params.sampwidth):
            return None
        output = io.BytesIO()
        with wave.open(output, 'wb') as wav:
            wav.setparams(params)
            wav.writeframes(frames)
        return output.getvalue()
    except (OSError, subprocess.SubprocessError, wave.Error, EOFError, ValueError):
        return None



# v7: chapter labels opt into a directory of independently rendered WAVs.
_CHAPTER_LIMIT = 100000


def _has_chapters(text):
    return isinstance(text, str) and bool(re.search(
        r'^\s*\[chapter', unicodedata.normalize('NFKC', text), re.I | re.M))


def _chapters(text, voice):
    if not isinstance(text, str):
        raise TypeError('text must be str')
    if len(text) > _CHAPTER_LIMIT:
        raise ValueError('chapter story exceeds 100,000 characters')
    text = unicodedata.normalize('NFKC', text).lower()
    if len(text) > _CHAPTER_LIMIT:
        raise ValueError('normalized chapter story exceeds 100,000 characters')
    chapters, current = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith('[chapter'):
            label = re.fullmatch(r'\[chapter\s+([1-9][0-9]{0,3})\]\s*(.*)', line)
            if label is None:
                raise ValueError('expected [chapter N], N from 1 to 9999')
            current = int(label[1])
            if current in chapters:
                raise ValueError('duplicate chapter number')
            chapters[current] = []
            line = label[2]
            if not line:
                continue
        if current is None:
            raise ValueError('text before first chapter label')
        character = 'narrator'
        if line.startswith('[') and not re.match(r'\[(?:pause|whisper|shout|sad|happy|angry|question)\b', line, re.I):
            tag = re.fullmatch(r'\[([a-z]+)\]\s*(.+)', line)
            if tag is None or tag[1] not in _CHARACTERS:
                raise ValueError('expected character label and text')
            character, line = tag.groups()
        # Split only at whitespace: never split a number/date or character tag.
        # Each bounded chunk reuses the existing number/phoneme validation.
        chunk = ''
        quiet = False
        _whisper_parts(line)
        _custom_parts(line)  # keep labels atomic across chapter chunks
        for word in re.findall(r'\[(?:whisper|shout|sad|happy|angry|question)\]|\[pause\b[^\]]*\]|\S+', line):
            if len(word) > 800:
                raise ValueError('chapter word exceeds 800 characters')
            if word in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]'):
                if chunk and chunk not in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]'):
                    expanded = expand_numbers(chunk, voice)
                    tokenize(expanded)
                    chapters[current].append((character, expanded))
                chunk, quiet = word, word
                continue
            if chunk and chunk not in ('[whisper]', '[shout]', '[sad]', '[happy]', '[angry]', '[question]') and len(chunk) + len(word) + 1 > 800:
                expanded = expand_numbers(chunk, voice)
                tokenize(expanded)
                chapters[current].append((character, expanded))
                chunk = quiet if quiet else ''
            chunk = (chunk + ' ' + word).strip()
        if chunk:
            expanded = expand_numbers(chunk, voice)
            tokenize(expanded)
            chapters[current].append((character, expanded))
    if not chapters or any(not lines for lines in chapters.values()):
        raise ValueError('each chapter needs supported text')
    return chapters


def write_chapters(text, directory, *, voice=None, speed='normal',
                   chapter=None, replace=False, pronunciations=None):
    """Write chapter-N.wav files; replace requires one explicitly selected chapter.

    Validate the whole script before audio/I/O. Only selected chapters render.
    Existing outputs fail by default. Replacement is atomic per file; earlier
    completed files may remain if a later chapter encounters an I/O failure.
    Returns output Paths in script order (or the selected chapter only).
    """
    text = apply_pronunciations(text, pronunciations)
    import os
    import tempfile
    _speed_value(speed)
    if chapter is not None and (isinstance(chapter, bool) or
                                not isinstance(chapter, int) or chapter <= 0):
        raise ValueError('chapter must be a positive integer')
    if not isinstance(replace, bool) or (replace and chapter is None):
        raise ValueError('replace requires one selected chapter')
    chapters = _chapters(text, voice)
    if chapter is not None:
        if chapter not in chapters:
            raise ValueError('selected chapter not found')
        chapters = {chapter: chapters[chapter]}
    directory = Path(directory)
    if directory.exists() and not directory.is_dir():
        raise FileExistsError('chapter output path is not a directory')
    paths = [directory / ('chapter-%d.wav' % n) for n in chapters]
    for path in paths:
        if path.is_symlink() or (path.exists() and (not replace or not path.is_file())):
            raise FileExistsError(str(path))
    directory.mkdir(exist_ok=True)
    for path, lines in zip(paths, chapters.values()):
        data = _render_story_lines(lines, voice, speed)
        if not replace:
            with path.open('xb') as output:
                output.write(data)
        else:
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(dir=directory, delete=False) as output:
                    temporary = Path(output.name)
                    output.write(data)
                os.replace(temporary, path)
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
    return paths


def _chapter_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    text = ' \n [CHAPTER 1] \n[BUDHA] Hello 15!\n\n[chapter 7] Hi?'
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        directory = root / 'chapters'
        paths = write_chapters(text, directory)
        assert [p.name for p in paths] == ['chapter-1.wav', 'chapter-7.wav']
        assert paths[0].read_bytes() == synthesize('[budha] Hello 15!')
        assert paths[1].read_bytes() == synthesize('hi?', _pitch=50)
        untouched = (paths[0].read_bytes(), paths[0].stat().st_mtime_ns)
        with patch(__name__ + '._render_story_lines', wraps=_render_story_lines) as render:
            write_chapters(text.replace('Hi?', 'Goodbye!'), directory, chapter=7, replace=True)
            assert render.call_count == 1
            assert render.call_args.args[0] == [('narrator', 'goodbye!')]
        assert untouched == (paths[0].read_bytes(), paths[0].stat().st_mtime_ns)
        assert paths[1].read_bytes() == synthesize('goodbye!', _pitch=50)
        with patch.object(shutil, 'which', return_value=None):
            write_wav('[chapter 2] Hello', root / 'route', voice='auto')
        assert (root / 'route' / 'chapter-2.wav').read_bytes() == synthesize('hello', _pitch=50)
        long = '[chapter 1] ' + 'hello! ' * 220 + '\n[chapter 2] Bye!'
        assert len(long) > LIMIT
        write_chapters(long, root / 'long')
        assert suno(root / 'long' / 'chapter-1.wav')['duration'] > 0
        for bad in ('', 'hello\n[chapter 1] hi', '[chapter 1]',
                    '[chapter 1] hi\n[chapter 1] bye', '[chapter 0] hi',
                    '[chapter -1] hi', '[chapter 1', '[chapter] hi',
                    '[chapter 1] [budha]', '[chapter 1] [unknown] hi',
                    '[chapter 1] hi\n[chapter 2] ???',
                    '[chapter 1] 2026-12-', '[chapter 1] ' + 'x' * 801,
                    '[chapter 1] ' + 'a' * _CHAPTER_LIMIT):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_chapters(bad, root / 'invalid')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted invalid chapter story')
                render.assert_not_called()
                assert not (root / 'invalid').exists()
        for options in ({}, {'chapter': 9}, {'chapter': True}, {'chapter': '1'},
                        {'replace': True}, {'speed': 'warp'}, {'voice': 'bad'}):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_chapters(text, directory, **options)
                except (ValueError, FileExistsError):
                    pass
                else:
                    raise AssertionError('expected chapter option/output rejection')
                render.assert_not_called()
        with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
            run.return_value.stdout = synthesize('hello')
            write_chapters(text, root / 'speech', voice='en', chapter=7)
            assert run.call_count == 1
            assert run.call_args.kwargs['input'] == b'hi?'
            run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
            write_chapters(text, root / 'fallback', voice='en', chapter=7)
            assert (root / 'fallback' / 'chapter-7.wav').read_bytes() == synthesize('hi?', _pitch=50)
        # A chapter alone rerenders as tones when speech/fallback formats differ.
        odd = io.BytesIO()
        with wave.open(odd, 'wb') as wav:
            wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
            wav.writeframes(bytes(100))
        mixed = '[chapter 3] [budha] Hello!\n[bachcha] Hi!'
        with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
            run.side_effect = [type('Result', (), {'stdout': odd.getvalue()})(),
                               subprocess.TimeoutExpired('espeak-ng', 15)]
            write_chapters(mixed, root / 'mixed', voice='en')
        assert (root / 'mixed' / 'chapter-3.wav').read_bytes() == synthesize('[budha] Hello!\n[bachcha] Hi!')
        before = paths[1].read_bytes()
        with patch(__name__ + '._render_story_lines', side_effect=OSError('mock failure')):
            try:
                write_chapters(text, directory, chapter=7, replace=True)
            except OSError:
                pass
            else:
                raise AssertionError('expected renderer failure')
        assert paths[1].read_bytes() == before
        assert sorted(p.name for p in directory.iterdir()) == ['chapter-1.wav', 'chapter-7.wav']
    print('vazir_voice v7: PASS (chapters, long, selected-only, messy, incomplete, failures)')


def write_wav(text, path, *, voice=None, speed='normal', chapter=None, replace=False, pronunciations=None):
    """Write WAV to a new file, never replacing an existing path."""
    text = apply_pronunciations(text, pronunciations)
    if _has_chapters(text):
        return write_chapters(text, path, voice=voice, speed=speed,
                              chapter=chapter, replace=replace)
    if chapter is not None or replace:
        raise ValueError('chapter/replace requires chapter labels')
    data = synthesize(text, voice=voice, speed=speed)
    with Path(path).open('xb') as output:
        output.write(data)





def _number(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + ' must be a finite number')
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(name + ' out of range')
    return value


def read_wav(path):
    """Read bounded integer PCM WAV; reject incomplete/unsupported data.

    Returns (wave params, raw frames). At most 64 MiB, 8 channels,
    8/16/24/32-bit little-endian PCM. No codecs or network required.
    """
    path = Path(path)
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError('WAV exceeds 64 MiB')
    try:
        with wave.open(str(path), 'rb') as source:
            params = source.getparams()
            if (params.comptype != 'NONE' or params.sampwidth not in (1, 2, 3, 4)
                    or not 1 <= params.nchannels <= 8 or params.framerate <= 0):
                raise ValueError('unsupported PCM WAV')
            size = params.nframes * params.nchannels * params.sampwidth
            if size > 64 * 1024 * 1024:
                raise ValueError('WAV frames exceed 64 MiB')
            frames = source.readframes(params.nframes)
            if len(frames) != size:
                raise ValueError('incomplete WAV frames')
    except (wave.Error, EOFError) as exc:
        raise ValueError('invalid or unsupported WAV') from exc
    return params, frames


def _samples(frames, width):
    for offset in range(0, len(frames), width):
        sample = int.from_bytes(frames[offset:offset + width], 'little', signed=width != 1)
        yield sample - 128 if width == 1 else sample


def analyze_wav(path, *, silence_threshold=0.01, min_silence=0.1):
    """Return duration, peak/RMS amplitude, dBFS and silence [start,end) seconds.

    Amplitudes are fractions of digital full scale, not perceptual LUFS.
    Silence requires ALL channels below threshold for min_silence seconds.
    Zero amplitude dBFS is None (JSON null). Empty WAV is valid.
    """
    _number(silence_threshold, 'silence_threshold', 0, 1)
    _number(min_silence, 'min_silence', 0, 86400)
    params, frames = read_wav(path)
    scale = 2 ** (8 * params.sampwidth - 1)
    peak, squares, start = 0, 0, None
    segments = []
    samples = iter(_samples(frames, params.sampwidth))
    minimum = max(1, math.ceil(min_silence * params.framerate))
    for index in range(params.nframes):
        level = 0
        for _ in range(params.nchannels):
            sample = next(samples)
            level = max(level, abs(sample))
            squares += sample * sample
        peak = max(peak, level)
        if level / scale <= silence_threshold:
            if start is None:
                start = index
        elif start is not None:
            if index - start >= minimum:
                segments.append([start / params.framerate, index / params.framerate])
            start = None
    if start is not None and params.nframes - start >= minimum:
        segments.append([start / params.framerate, params.nframes / params.framerate])
    count = params.nframes * params.nchannels
    rms = math.sqrt(squares / count) / scale if count else 0.0
    return dict(duration=params.nframes / params.framerate,
                sample_rate=params.framerate, channels=params.nchannels,
                sample_width=params.sampwidth, frames=params.nframes,
                peak=peak / scale, rms=rms,
                rms_dbfs=20 * math.log10(rms) if rms else None,
                silence_segments=segments)


# 'suno' is audio measurement, not speech recognition or transcription.
suno = analyze_wav


def edit_wav(path, output, *, start=0, end=None, normalize=False, target_peak=0.95):
    """Trim [start,end) in seconds (floor to frames), optionally peak-normalize.

    Retains rate/channels/width. New output only; no resampling or metadata
    preservation. Rejects invalid ranges rather than silently clamping them.
    """
    params, frames = read_wav(path)
    duration = params.nframes / params.framerate
    end = duration if end is None else end
    _number(start, 'start', 0, duration)
    _number(end, 'end', start, duration)
    _number(target_peak, 'target_peak', 0.000001, 1)
    if not isinstance(normalize, bool):
        raise ValueError('normalize must be bool')
    first = int(start * params.framerate)
    last = params.nframes if end == duration else int(end * params.framerate)
    stride = params.nchannels * params.sampwidth
    frames = frames[first * stride:last * stride]
    if normalize:
        width = params.sampwidth
        scale = 2 ** (8 * width - 1)
        peak = max((abs(x) for x in _samples(frames, width)), default=0)
        if peak:
            gain = (scale - 1) * target_peak / peak
            data = bytearray()
            for sample in _samples(frames, width):
                value = max(-scale, min(scale - 1, round(sample * gain)))
                data.extend((value + 128 if width == 1 else value).to_bytes(
                    width, 'little', signed=width != 1))
            frames = bytes(data)
    # Validate and render before exclusively creating the destination.
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as wav:
        wav.setparams(params)
        wav.writeframes(frames)
    with Path(output).open('xb') as destination:
        destination.write(buffer.getvalue())


def _wav_selftest():
    from tempfile import TemporaryDirectory

    def reject(call, errors=(ValueError,)):
        try:
            call()
        except errors:
            return
        raise AssertionError('expected WAV rejection')

    with TemporaryDirectory() as directory:
        root = Path(directory)
        src = root / 'messy name नमस्ते.wav'
        for width in (1, 2, 3, 4):
            scale = 2 ** (width * 8 - 1)
            values = [0, 0, scale // 2, -scale // 2, 0, 0]
            frames = b''.join((v + 128 if width == 1 else v).to_bytes(
                width, 'little', signed=width != 1) for v in values for _ in range(2))
            with wave.open(str(src), 'wb') as wav:
                wav.setparams((2, width, 10, 0, 'NONE', 'not compressed'))
                wav.writeframes(frames)
            info = suno(src, min_silence=0.2)
            assert info['duration'] == 0.6 and info['peak'] == 0.5
            assert abs(info['rms'] - math.sqrt(1 / 12)) < 1e-10
            assert info['silence_segments'] == [[0.0, 0.2], [0.4, 0.6]]
            out = root / ('trim%d.wav' % width)
            edit_wav(src, out, start=0.2, end=0.4, normalize=True, target_peak=0.8)
            result = suno(out)
            assert result['frames'] == 2 and result['channels'] == 2
            assert abs(result['peak'] - 0.8) <= 2 / scale
            reject(lambda: edit_wav(src, out), (FileExistsError,))
            reject(lambda: edit_wav(src, src), (FileExistsError,))
            assert read_wav(src)[1] == frames
        for kwargs in ({'start': -1}, {'end': 2}, {'start': 0.4, 'end': 0.1},
                       {'start': float('nan')}, {'target_peak': 0}, {'normalize': 'yes'}):
            reject(lambda: edit_wav(src, root / 'bad.wav', **kwargs))
            assert not (root / 'bad.wav').exists()
        for kwargs in ({'silence_threshold': -1}, {'min_silence': float('inf')},
                       {'silence_threshold': True}):
            reject(lambda: suno(src, **kwargs))
        reject(lambda: suno(root / 'missing.wav'), (FileNotFoundError,))
        for data in (b'', b'not a wave', src.read_bytes()[:-1]):
            bad = root / 'incomplete.wav'
            bad.write_bytes(data)
            reject(lambda: suno(bad))
        with wave.open(str(src), 'wb') as wav:
            wav.setparams((1, 1, 10, 0, 'NONE', 'not compressed'))
            wav.writeframes(bytes([128] * 10))
        quiet = root / 'quiet.wav'
        edit_wav(src, quiet, normalize=True)
        assert suno(quiet)['rms_dbfs'] is None
        assert suno(quiet)['silence_segments'] == [[0.0, 1.0]]
        empty = root / 'empty.wav'
        edit_wav(src, empty, start=0.5, end=0.5)
        assert suno(empty)['duration'] == 0 and suno(empty)['silence_segments'] == []
    print('vazir_voice WAV: PASS (PCM widths, stereo, silence, trim, normalize, failures)')


def _emphasis_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def audio(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            frames = wav.getnframes()
            samples = struct.unpack('<%dh' % frames, wav.readframes(frames))
            return frames, max(map(abs, samples))

    plain = synthesize('hello')
    marked = synthesize('*hello*')
    assert marked == synthesize('*hello*')
    assert audio(marked)[0] > audio(plain)[0]
    assert audio(marked)[1] > audio(plain)[1]
    assert tokenize('*hello* world') == tokenize('hello world')
    assert synthesize('HELLO') == plain  # CAPS remains legacy case folding
    assert audio(synthesize('*hello*', speed='slow'))[0] > audio(marked)[0]
    assert synthesize('  *HELLO* , world? 🙂 ') != synthesize('hello, world?')
    assert synthesize('*Hyderabad*', pronunciations={'Hyderabad': 'Haidarabad'}) == synthesize('*haidarabad*')
    assert synthesize('[budha] *hello*') == synthesize('*hello*', speed='slow', _pitch=30)
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('*hello*', voice='en') == marked
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        assert synthesize('hello *world*!', voice='en') == plain
        assert '-m' in run.call_args.args[0]
        spoken = run.call_args.kwargs['input'].decode('utf-8')
        assert '<prosody volume="loud" pitch="high">world</prosody>' in spoken
        assert '*' not in spoken
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('*hello*', voice='en') == marked
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('*hello*', root / 'one.wav')
        assert (root / 'one.wav').read_bytes() == marked
        write_wav('[chapter 1] [budha] *hello*', root / 'chapters')
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[budha] *hello*')
        for bad in ('*hello', 'hello*', '**', '**hello**', '* *', '*hello!*', '*hello\nworld*', '*🙂*'):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed emphasis')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        for bad in ('[budha] *hello', '[chapter 1] hello\n[chapter 2] *bye'):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_wav(bad, root / 'bad-chapters')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted incomplete marked story')
                render.assert_not_called()
                assert not (root / 'bad-chapters').exists()
    print('vazir_voice v9: PASS (emphasis, messy, incomplete, failures, speech fallback, characters, chapters, pronunciations)')



def _spelling_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    expected = 'aitch why dee ee ar ay bee ay dee'
    assert expand_numbers('spell: Hyderabad') == expected
    assert expand_numbers('  SpElL:  Ｈｙｄｅｒａｂａｄ! ') == '  ' + expected + '! '
    assert expand_numbers('spell: 0123456789') == 'zero one two three four five six seven eight nine'
    assert expand_numbers('spell: AB9, 15') == 'ay bee nine, fifteen'
    assert expand_numbers('spell: hi spell: bye') == 'aitch eye bee why ee'
    assert tokenize('spell: Hyderabad') == tokenize(expected)
    assert synthesize('spell: Hyderabad') == synthesize(expected)
    mapping = {'Hyderabad': 'Haidarabad'}
    assert synthesize('spell: Hyderabad', pronunciations=mapping) == synthesize(expected)
    assert synthesize('*spell: Hi*') == synthesize('*aitch eye*')
    assert synthesize('[budha] spell: Hi') == synthesize('[budha] aitch eye')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('spell: hi', voice='en') == synthesize('aitch eye')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = synthesize('a')
        synthesize('spell: hi', voice='en', speed='slow')
        assert run.call_args.kwargs['input'] == b'aitch eye'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('spell: hi', voice='en') == synthesize('aitch eye')
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('[chapter 1] [bachcha] spell: Hi', root / 'chapters')
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[bachcha] aitch eye')
        for bad in ('spell:', 'spell:   ', 'spell:\nhello', 'spell: ???',
                    'spell: 🙂', 'spell: ab_cd', 'spell: +123', 'spell: 12-34',
                    'spell: ' + 'w' * 150):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed/oversized spelling')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v10: PASS (spelling, phone digits, messy, incomplete, failures, fallback, integration)')



def _custom_pause_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.getframerate(), wav.readframes(wav.getnframes())

    for speed in _SPEEDS:
        rate, plain = pcm(synthesize('hello', speed=speed))
        _, paused = pcm(synthesize('[pause 250ms]hello[pause 0.5s][pause 0]', speed=speed))
        assert paused == bytes(round(rate * .25) * 2) + plain + bytes(round(rate * .5) * 2)
        _, middle = pcm(synthesize('hello,[pause 2]world?', speed=speed))
        _, first = pcm(synthesize('hello,', speed=speed))
        _, last = pcm(synthesize('world?', speed=speed))
        assert middle == first + bytes(rate * 4) + last
    assert tokenize('hello[pause 2]world') == tokenize('hello world')
    assert expand_numbers('15[pause 2]spell: AB9') == 'fifteen[pause 2]ay bee nine'
    assert synthesize('［PAUSE 250MS］hello') == synthesize('[pause 0.25]hello')
    assert synthesize('hello[pause 1seconds]') == synthesize('hello[pause 1000ms]')
    assert synthesize('*hello[pause 5ms]world*')
    assert synthesize('hello[pause 5ms]15 spell: AB', pronunciations={'hello': 'hi'})
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('[budha] [pause 5ms]hello', root / 'character.wav')
        write_wav('[chapter 1] [pause 5ms]hello\n[chapter 2] [bachcha] hi[pause 5ms]', root / 'chapters')
        assert (root / 'chapters' / 'chapter-2.wav').exists()
        write_wav('[chapter 1] ' + 'hello ' * 132 + '[pause 5ms]bye', root / 'long')
        for bad in ('hello[pause', 'hello[pause ]', 'hello[pause -1]',
                    'hello[pause NaN]', 'hello[pause inf]', 'hello[pause 2m]',
                    'hello[pause 61]', 'hello[pause 60001ms]',
                    'hello[pause 60][pause 60][pause 1]', '[pause 2]',
                    'hello[pause 2\n]', 'hello *world[pause 2]* *'):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed custom pause: ' + bad)
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        for bad in ('[budha] hello\n[bachcha] bye[pause -1]',
                    '[chapter 1] hello\n[chapter 2] bye[pause'):
            with patch(__name__ + '._render_story_lines') as render:
                try:
                    write_wav(bad, root / 'bad-story')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted invalid pause in story')
                render.assert_not_called()
                assert not (root / 'bad-story').exists()
    plain = synthesize('hello')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('hello[pause 1]world', voice='en') == synthesize('hello[pause 1]world')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        rate, frames = pcm(plain)
        assert pcm(synthesize('[pause 250ms]hello[pause 2]', voice='en'))[1] == bytes(rate // 4 * 2) + frames + bytes(rate * 4)
        assert run.call_args.kwargs['input'] == b'hello'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('hello[pause 1]world', voice='en') == synthesize('hello[pause 1]world')
        odd = io.BytesIO()
        with wave.open(odd, 'wb') as wav:
            wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
            wav.writeframes(bytes(100))
        run.side_effect = [type('Result', (), {'stdout': odd.getvalue()})(),
                           type('Result', (), {'stdout': plain})()]
        assert synthesize('hello[pause 1]world', voice='en') == synthesize('hello[pause 1]world')
    print('vazir_voice v11: PASS (seconds/ms, exact PCM, speed, punctuation, messy, incomplete, failures, fallback, stories)')


def _whisper_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            assert (wav.getnchannels(), wav.getsampwidth()) == (1, 2)
            return wav.getframerate(), wav.readframes(wav.getnframes())

    plain = synthesize('hello')
    quiet = synthesize('[whisper] hello')
    assert quiet == synthesize('［ＷＨＩＳＰＥＲ］ HELLO')
    assert quiet != plain
    rate, normal_pcm = pcm(plain)
    _, quiet_pcm = pcm(quiet)
    assert len(quiet_pcm) < len(normal_pcm)
    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', data))
    assert peak(quiet_pcm) < peak(normal_pcm) / 2
    assert tokenize('[whisper] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert tokenize('hello [whisper] world') == tokenize('hello world')
    assert pcm(synthesize('hello [whisper] hello'))[1] == normal_pcm + quiet_pcm
    assert pcm(synthesize('[whisper] hello\nhello'))[1] == quiet_pcm + normal_pcm
    assert synthesize('[whisper] hello', pronunciations={'hello': 'namaste'}) == synthesize('[whisper] namaste')
    assert synthesize('[budha] [whisper] hello') == synthesize('[whisper] hello', speed='slow', _pitch=30)
    for speed in _SPEEDS:
        base = synthesize('[whisper] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[whisper] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)[1]) - len(pcm(base)[1]) == 2 * round(RATE * 0.25)
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('[whisper] hello', voice='en') == quiet
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('hello [whisper] *hello* [pause 0.1] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert '-a' not in commands[0]
        for command in commands[1:]:
            assert command[command.index('-a') + 1] == '25'
            assert command[command.index('-p') + 1] == '30'
        assert all(b'whisper' not in call.kwargs['input'] for call in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[whisper] hello', voice='en') == quiet
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        path = root / 'quiet.wav'
        write_wav('[whisper] hello', path)
        assert path.read_bytes() == quiet
        chapters = _chapters('[chapter 1] [budha] [whisper] ' + 'hello ' * 180, None)
        assert len(chapters[1]) > 1
        assert all(line.startswith('[whisper]') for _, line in chapters[1])
        paths = write_chapters('[chapter 1] [whisper] hello\n[chapter 2] hello', root / 'book')
        assert paths[0].read_bytes() == quiet
        assert paths[1].read_bytes() == plain
        for bad in ('[whisper]', '[whisper', '[whisper 2] hello', '[whisper] ???',
                    '[whisper] [pause 2]', '[whisper] hello [whisper]',
                    '[whisper] spell:', '[whisper] 2026-12-',
                    '*hello [whisper] world*', '[whisper] hello\n[whisper'):
            target = root / 'bad.wav'
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, target, voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid whisper accepted: ' + bad)
                run.assert_not_called()
            assert not target.exists()
    print('vazir_voice v12: PASS (whisper, soft short tones, speech, mixed labels, chapters, messy, incomplete, failures)')


def _script_spelling_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    for word, names in [('ابپ', 'alif be pe'), ('اردو', 'alif re daal wao'),
                        ('سلام', 'seen laam alif meem'), ('क़', 'ka nukta'),
                        ('नमस्ते', 'na ma sa halant ta e'),
                        ('हिन्दी', 'ha i na halant da ee'),
                        ('اَ‌ب', 'alif be'), ('Aبक۹', 'ay be ka nine')]:
        assert expand_numbers('spell: ' + word) == names
        assert tokenize('spell: ' + word) == tokenize(names)
    assert expand_numbers(' SpElL: ابپ، spell: नमस्ते! ') == ' alif be pe، na ma sa halant ta e! '
    assert expand_numbers('spell: ०۱۲') == 'zero one two'
    expected = synthesize('alif be pe')
    assert synthesize('spell: ابپ', pronunciations={'ابپ': 'hello'}) == expected
    assert synthesize('*spell: ابپ*') == synthesize('*alif be pe*')
    assert synthesize('[whisper] spell: ابپ') == synthesize('[whisper] alif be pe')
    assert synthesize('[budha] spell: ابپ[pause 5ms]', speed='slow') == synthesize('[budha] alif be pe[pause 5ms]', speed='slow')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('spell: ابپ', voice='ur') == expected
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = expected
        synthesize('spell: ابپ', voice='ur')
        assert run.call_args.kwargs['input'] == b'alif be pe'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('spell: ابپ', voice='ur') == expected
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('[chapter 1] [bachcha] spell: ابپ', root / 'chapters')
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[bachcha] alif be pe')
        for bad in ('spell:', 'spell:\nاب', 'spell: ؟', 'spell: ـَ',
                    'spell: ि्', 'spell: اب_پ', 'spell: اب🙂',
                    'spell: اب/پ', 'spell: ' + 'پ' * 500):
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav(bad, root / 'bad.wav', voice='ur')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed script spelling')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        with patch('sys.argv', ['vazir_voice.py', 'wav', 'spell: ابپ', str(root / 'cli.wav'), '--tones']):
            main()
        assert (root / 'cli.wav').read_bytes() == expected
    print('vazir_voice v13: PASS (Urdu/Hindi spelling, messy, incomplete, failures, speech, fallback, CLI)')


def _natural_selftest():
    from unittest.mock import patch

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    assert list(_natural_parts([(False, ' hello, world...؟ ')])) == [
        (False, ' hello'), (False, 0.18), (False, ' world'), (False, 0.44)]
    assert list(_natural_parts([(True, 'dost'), (False, '!')])) == [(True, 'dost'), (False, '!')]
    constant = struct.pack('<h', 10000) * 1001
    shaped = struct.unpack('<1001h', _breath_pcm(constant))
    assert shaped[500] > shaped[0] > shaped[-1] > 0
    assert _breath_pcm(b'') == b''
    assert _breath_pcm(bytes(80)) == bytes(80)
    assert _breath_pcm(constant) == _breath_pcm(constant)
    assert len(_breath_pcm(constant)) == len(constant)
    assert pcm(synthesize('hello, world')) != pcm(synthesize('hello world'))
    assert tokenize('hello, world.') == tokenize('hello world')
    with TemporaryDirectory() as directory:
        model = Path(directory) / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        calls = []
        def render(args, **kwargs):
            calls.append(kwargs['input'].decode().strip())
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, 22050, 0, 'NONE', 'not compressed'))
                wav.writeframes(constant)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            for speed, rate in _SPEEDS.items():
                calls.clear()
                data = _speech(' hello,   world... ', 'en', speed=speed)
                frames = pcm(data)
                short = round(22050 * _PAUSES[','] * 175 / rate)
                long = round(22050 * _PAUSES['.'] * 175 / rate)
                assert calls == ['hello', 'world']
                assert len(frames) == 2 * (2002 + short + long)
                assert frames[2002:2002 + 2 * short] == bytes(2 * short)
                assert frames[-2 * long:] == bytes(2 * long)
            calls.clear()
            assert _speech('*hello*, world.', 'en', whisper=True) is not None
            assert calls == ['hello', 'world']
        with patch.object(shutil, 'which', return_value=None), patch.object(subprocess, 'run') as run:
            for bad in ('*hello', '[pause nope] hello', '[whisper]', '2026-12-'):
                try:
                    synthesize(bad, voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted incomplete natural prosody input')
            run.assert_not_called()
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=ValueError('bad engine WAV')):
            assert _neural([(False, 'hello, world.')], 'en', 175, None, False) is None
    print('vazir_voice v15: PASS (natural pacing, stress/release, mocked Piper, messy, incomplete, failures)')


def _shout_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    loud = synthesize('[shout] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(loud) > peak(plain) > peak(quiet)
    assert loud == synthesize('［ＳＨＯＵＴ］ HELLO')
    assert tokenize('[shout] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[shout] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [shout] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[shout] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [shout] hello') == synthesize('[shout] hello', speed='slow', _pitch=30)
    assert synthesize('[shout] hello', pronunciations={'hello': 'namaste'}) == synthesize('[shout] namaste')
    for speed in _SPEEDS:
        base = synthesize('[shout] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[shout] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[shout] hello [whisper] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '200'
        assert commands[0][commands[0].index('-p') + 1] == '65'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert all(b'shout' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[shout] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        def render(args, **kwargs):
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            shouted = _speech('hello', 'en', whisper='shout')
            whispered = _speech('hello', 'en', whisper=True)
            assert peak(shouted) > peak(normal) > peak(whispered)
            assert len(pcm(shouted)) < len(pcm(normal)) < len(pcm(whispered))
        lines = _chapters('[chapter 1] [shout] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[shout]') for _, line in lines)
        paths = write_chapters('[chapter 1] [shout] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[shout]', '[shout', '[shout 2] hello', '[shout] ???',
                    '[shout] [pause 2]', '[shout] hello [whisper]',
                    '[whisper] [shout] hello', '[shout] spell:',
                    '[shout] 2026-12-', '*hello [shout] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid shout accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v16: PASS (shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')


def _sad_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    loud = synthesize('[sad] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(plain) > peak(loud) > peak(quiet)
    assert len(pcm(loud)) > len(pcm(plain))
    assert pcm(synthesize('[sad] hello [shout] hello [whisper] hello')) == pcm(loud) + pcm(synthesize('[shout] hello')) + pcm(quiet)
    assert loud == synthesize('［ＳＡＤ］ HELLO')
    assert tokenize('[sad] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[sad] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [sad] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[sad] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [sad] hello') == synthesize('[sad] hello', speed='slow', _pitch=30)
    assert synthesize('[sad] hello', pronunciations={'hello': 'namaste'}) == synthesize('[sad] namaste')
    for speed in _SPEEDS:
        base = synthesize('[sad] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[sad] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[sad] hello [whisper] hello [shout] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '55'
        assert commands[0][commands[0].index('-p') + 1] == '35'
        assert commands[0][commands[0].index('-s') + 1] == '140'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert commands[2][commands[2].index('-a') + 1] == '200'
        assert commands[2][commands[2].index('-p') + 1] == '65'
        assert all(b'sad' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[sad] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        scales = []
        def render(args, **kwargs):
            scales.append(float(args[args.index('--length_scale') + 1]))
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            saddened = _speech('hello', 'en', whisper='sad')
            whispered = _speech('hello', 'en', whisper=True)
            shouted = _speech('hello', 'en', whisper='shout')
            assert peak(shouted) > peak(normal)
            assert math.isclose(scales[1] / scales[0], 1.25 * 2 ** (-15 / 100))
            assert peak(normal) > peak(saddened) > peak(whispered)
            assert len(pcm(saddened)) > len(pcm(normal))
        lines = _chapters('[chapter 1] [sad] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[sad]') for _, line in lines)
        paths = write_chapters('[chapter 1] [sad] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[sad]', '[sad', '[sad 2] hello', '[sad] ???',
                    '[sad] [pause 2]', '[sad] hello [whisper]',
                    '[whisper] [sad] hello', '[sad] spell:',
                    '[sad] 2026-12-', '*hello [sad] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid sad accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v17: PASS (sad/shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')


def _happy_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    tags = ('happy', 'sad', 'shout', 'whisper')
    combined = ' '.join('[' + tag + '] hello' for tag in tags)
    assert pcm(synthesize(combined)) == b''.join(pcm(synthesize('[' + tag + '] hello')) for tag in tags)
    loud = synthesize('[happy] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(loud) > peak(plain) > peak(quiet)
    assert len(pcm(loud)) < len(pcm(plain))
    assert pcm(synthesize('[happy] hello [shout] hello [whisper] hello')) == pcm(loud) + pcm(synthesize('[shout] hello')) + pcm(quiet)
    assert loud == synthesize('［ＨＡＰＰＹ］ HELLO')
    assert tokenize('[happy] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[happy] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [happy] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[happy] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [happy] hello') == synthesize('[happy] hello', speed='slow', _pitch=30)
    assert synthesize('[happy] hello', pronunciations={'hello': 'namaste'}) == synthesize('[happy] namaste')
    for speed in _SPEEDS:
        base = synthesize('[happy] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[happy] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[happy] hello [whisper] hello [shout] hello [sad] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '115'
        assert commands[0][commands[0].index('-p') + 1] == '60'
        assert commands[0][commands[0].index('-s') + 1] == '206'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert commands[2][commands[2].index('-a') + 1] == '200'
        assert commands[2][commands[2].index('-p') + 1] == '65'
        assert commands[3][commands[3].index('-a') + 1] == '55'
        assert commands[3][commands[3].index('-p') + 1] == '35'
        assert commands[3][commands[3].index('-s') + 1] == '140'
        assert all(b'happy' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[happy] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        scales = []
        def render(args, **kwargs):
            scales.append(float(args[args.index('--length_scale') + 1]))
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            brightened = _speech('hello', 'en', whisper='happy')
            whispered = _speech('hello', 'en', whisper=True)
            shouted = _speech('hello', 'en', whisper='shout')
            assert peak(shouted) > peak(normal)
            assert math.isclose(scales[1] / scales[0], 175 / 206 * 2 ** (10 / 100))
            assert peak(brightened) > peak(normal) > peak(whispered)
            assert len(pcm(brightened)) < len(pcm(normal))
            assert pcm(synthesize(combined, voice='en')) == b''.join(
                pcm(synthesize('[' + tag + '] hello', voice='en')) for tag in tags)
        lines = _chapters('[chapter 1] [happy] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[happy]') for _, line in lines)
        paths = write_chapters('[chapter 1] [happy] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[happy]', '[happy', '[happy 2] hello', '[happy] ???',
                    '[happy] [pause 2]', '[happy] hello [whisper]',
                    '[whisper] [happy] hello', '[happy] spell:',
                    '[happy] 2026-12-', '*hello [happy] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid happy accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v18: PASS (happy/sad/shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')



def _question_wav(data):
    """Raise the final voiced 250ms by up to three semitones; preserve silence.

    Linear interpolation is a bounded offline approximation, not neural prosody.
    Only the last nonzero run is shortened; literal silence is copied unchanged.
    """
    with wave.open(io.BytesIO(data), 'rb') as source:
        params = source.getparams()
        if params.nchannels != 1 or params.sampwidth != 2:
            raise ValueError('question contour needs mono 16-bit PCM')
        pcm = list(struct.unpack('<' + str(source.getnframes()) + 'h', source.readframes(source.getnframes())))
    end = len(pcm)
    while end and pcm[end - 1] == 0:
        end -= 1
    start = end
    while start and pcm[start - 1] != 0 and end - start < params.framerate // 4:
        start -= 1
    # Zero crossings inside speech are not pauses: include the bounded tail.
    start = max(0, end - params.framerate // 4)
    for i in range(end - 1, start - 1, -1):
        if i >= start + 16 and all(x == 0 for x in pcm[i - 15:i + 1]):
            start = i + 1
            break
    tail, at = [], float(start)
    while at < end:
        left = int(at)
        value = pcm[left] + (at - left) * (pcm[min(end - 1, left + 1)] - pcm[left])
        tail.append(max(-32768, min(32767, round(value))))
        at += 2 ** (3 * (at - start) / max(1, end - start) / 12)
    samples = pcm[:start] + tail + pcm[end:]
    output = io.BytesIO()
    with wave.open(output, 'wb') as target:
        target.setparams(params)
        target.writeframes(struct.pack('<' + str(len(samples)) + 'h', *samples))
    return output.getvalue()


def _question_selftest():
    from unittest.mock import patch
    plain = synthesize('hello')
    question = synthesize('[question] hello')
    assert question != plain and question == synthesize('［ＱＵＥＳＴＩＯＮ］ HELLO')
    assert tokenize('[question] 15 spell: AB') == tokenize('fifteen spell: AB')
    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as source:
            return source.readframes(source.getnframes())
    assert pcm(synthesize('[question] hello\nhello')) == pcm(question) + pcm(plain)
    for speed in _SPEEDS:
        a = pcm(synthesize('[question] hello [pause 0]', speed=speed))
        b = pcm(synthesize('[question] hello [pause 250ms]', speed=speed))
        assert len(b) - len(a) == RATE // 2
    with patch(__name__ + '._speech', return_value=plain) as speech:
        assert synthesize('[question] hello', voice='en') == _question_wav(plain)
        assert speech.call_args.kwargs['whisper'] is False
    for bad in ('[question]', '[question', '[question 2] hello', '[question] ???',
                '[question] [pause 1]', '[question] spell:', '[question] 2026-12-',
                '[whisper] [question] hello', '*hello [question] world*'):
        with patch.object(subprocess, 'run') as run:
            try:
                synthesize(bad, voice='en')
            except ValueError:
                pass
            else:
                raise AssertionError('invalid question: ' + bad)
            run.assert_not_called()
    print('vazir_voice v20: PASS (question, reset, silence, mocked speech, messy and failures)')

def _angry_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    import os

    def pcm(data):
        with wave.open(io.BytesIO(data), 'rb') as wav:
            return wav.readframes(wav.getnframes())

    peak = lambda data: max(abs(x[0]) for x in struct.iter_unpack('<h', pcm(data)))
    plain = synthesize('hello')
    tags = ('angry', 'happy', 'sad', 'shout', 'whisper')
    combined = ' '.join('[' + tag + '] hello' for tag in tags)
    assert pcm(synthesize(combined)) == b''.join(pcm(synthesize('[' + tag + '] hello')) for tag in tags)
    loud = synthesize('[angry] hello')
    quiet = synthesize('[whisper] hello')
    assert peak(loud) > peak(plain) > peak(quiet)
    assert len(pcm(loud)) < len(pcm(plain))
    assert pcm(synthesize('[angry] hello [shout] hello [whisper] hello')) == pcm(loud) + pcm(synthesize('[shout] hello')) + pcm(quiet)
    assert loud == synthesize('［ＡＮＧＲＹ］ HELLO')
    assert tokenize('[angry] 15 spell: AB') == tokenize('fifteen spell: AB')
    assert pcm(synthesize('[angry] hello [whisper] hello')) == pcm(loud) + pcm(quiet)
    assert pcm(synthesize('[whisper] hello [angry] hello')) == pcm(quiet) + pcm(loud)
    assert pcm(synthesize('[angry] hello\nhello')) == pcm(loud) + pcm(plain)
    assert synthesize('[budha] [angry] hello') == synthesize('[angry] hello', speed='slow', _pitch=30)
    assert synthesize('[angry] hello', pronunciations={'hello': 'namaste'}) == synthesize('[angry] namaste')
    for speed in _SPEEDS:
        base = synthesize('[angry] *hello* [pause 0] spell: AB', speed=speed)
        paused = synthesize('[angry] *hello* [pause 250ms] spell: AB', speed=speed)
        assert len(pcm(paused)) - len(pcm(base)) == 2 * round(RATE * 0.25)
    with patch(__name__ + '._neural', return_value=None), patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = plain
        synthesize('[angry] hello [whisper] hello [shout] hello [sad] hello [happy] hello', voice='en')
        commands = [call.args[0] for call in run.call_args_list]
        assert commands[0][commands[0].index('-a') + 1] == '200'
        assert commands[0][commands[0].index('-p') + 1] == '70'
        assert commands[0][commands[0].index('-s') + 1] == '233'
        assert commands[1][commands[1].index('-a') + 1] == '25'
        assert commands[2][commands[2].index('-a') + 1] == '200'
        assert commands[2][commands[2].index('-p') + 1] == '65'
        assert commands[3][commands[3].index('-a') + 1] == '55'
        assert commands[3][commands[3].index('-p') + 1] == '35'
        assert commands[3][commands[3].index('-s') + 1] == '140'
        assert len(commands) == 5
        assert commands[4][commands[4].index('-a') + 1] == '115'
        assert commands[4][commands[4].index('-p') + 1] == '60'
        assert commands[4][commands[4].index('-s') + 1] == '206'
        assert all(b'angry' not in c.kwargs['input'] for c in run.call_args_list)
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('[angry] hello', voice='en') == loud
    with TemporaryDirectory() as directory:
        root = Path(directory)
        model = root / 'voice.onnx'
        model.touch()
        Path(str(model) + '.json').touch()
        scales = []
        def render(args, **kwargs):
            scales.append(float(args[args.index('--length_scale') + 1]))
            with wave.open(args[args.index('--output_file') + 1], 'wb') as wav:
                wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
                wav.writeframes(struct.pack('<h', 2000) * 2000)
        with patch.dict(os.environ, {'VAZIR_PIPER_MODEL_EN': str(model)}), patch.object(shutil, 'which', return_value='piper'), patch.object(subprocess, 'run', side_effect=render):
            normal = _speech('hello', 'en')
            brightened = _speech('hello', 'en', whisper='angry')
            whispered = _speech('hello', 'en', whisper=True)
            shouted = _speech('hello', 'en', whisper='shout')
            assert peak(shouted) > peak(normal)
            assert math.isclose(scales[1] / scales[0], 175 / 233 * 2 ** (20 / 100))
            assert peak(brightened) > peak(normal) > peak(whispered)
            assert len(pcm(brightened)) < len(pcm(normal))
            assert pcm(synthesize(combined, voice='en')) == b''.join(
                pcm(synthesize('[' + tag + '] hello', voice='en')) for tag in tags)
        lines = _chapters('[chapter 1] [angry] ' + 'hello ' * 180, None)[1]
        assert len(lines) > 1 and all(line.startswith('[angry]') for _, line in lines)
        paths = write_chapters('[chapter 1] [angry] hello\n[chapter 2] [whisper] hello', root / 'book')
        assert paths[0].read_bytes() == loud and paths[1].read_bytes() == quiet
        for bad in ('[angry]', '[angry', '[angry 2] hello', '[angry] ???',
                    '[angry] [pause 2]', '[angry] hello [whisper]',
                    '[whisper] [angry] hello', '[angry] spell:',
                    '[angry] 2026-12-', '*hello [angry] world*'):
            with patch.object(subprocess, 'run') as run:
                try:
                    write_wav(bad, root / 'bad.wav', voice='en')
                except ValueError:
                    pass
                else:
                    raise AssertionError('invalid angry accepted: ' + bad)
                run.assert_not_called()
                assert not (root / 'bad.wav').exists()
    print('vazir_voice v19: PASS (angry/happy/sad/shout/whisper, tones, mocked engines, chapters, messy, incomplete, failures)')


def selftest():
    _question_selftest()
    _angry_selftest()
    _happy_selftest()
    _sad_selftest()
    _shout_selftest()
    _natural_selftest()
    _neural_selftest()
    _script_spelling_selftest()
    _whisper_selftest()
    _custom_pause_selftest()
    _spelling_selftest()
    _emphasis_selftest()
    _pronunciation_selftest()
    from tempfile import TemporaryDirectory
    from unittest.mock import patch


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
    for value, error in [('', ValueError), ('🙂्', ValueError), ('a' * 1001, ValueError),
                         ('ﬃ' * 400, ValueError), (None, TypeError)]:
        try:
            synthesize(value)
        except error:
            pass
        else:
            raise AssertionError('expected input rejection')
    with patch.object(shutil, 'which', return_value=None), patch.object(subprocess, 'run') as run:
        assert synthesize('a क्', voice='auto') == data
        run.assert_not_called()
        assert synthesize('سلام', voice='ur') == synthesize('slam')
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = data
        for text, choice, expected in [('नमस्ते', 'auto', 'hi'), ('سلام', 'auto', 'ur'),
                                       ('Hello', 'auto', 'en'), ('salaam', 'ur', 'ur')]:
            assert synthesize(text, voice=choice) == data
            assert run.call_args.args[0] == ['/mock/espeak-ng', '-v', expected, '--stdout', '--stdin']
            assert run.call_args.kwargs['input'] == text.lower().encode('utf-8')
        run.return_value.stdout = b'invalid wav'
        assert synthesize('a क्', voice='hi') == data
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('a क्', voice='hi') == data
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = data
        assert synthesize('15 2026', voice='hi') == data
        assert run.call_args.kwargs['input'] == b'pandrah do hazaar chhabbis'
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('15', voice='ur') == synthesize('pandrah')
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
    _chapter_selftest()
    _character_selftest()
    _prosody_selftest()
    _text_selftest()
    _wav_selftest()
    print('vazir_voice: PASS')






def apply_pronunciations(text, pronunciations=None):
    """Apply a bounded, case-insensitive word dictionary once, outside tags.

    None/{} preserve the exact original text. Entries use NFKC lowercase;
    keys are single words, values are one or more spoken words. No cascading.
    Reject malformed dictionaries and excessive expansion before rendering/I/O.
    """
    if pronunciations is None:
        return text
    if not isinstance(pronunciations, dict):
        raise ValueError('pronunciations must be a dictionary of words to spoken words')
    if len(pronunciations) > 100:
        raise ValueError('pronunciations exceeds 100 entries')
    if not pronunciations:
        return text
    if not isinstance(text, str):
        raise TypeError('text must be str')
    limit = _CHAPTER_LIMIT if _has_chapters(text) else LIMIT
    if len(text) > limit:
        raise ValueError('text exceeds pronunciation input limit')
    entries = {}
    for key, value in pronunciations.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError('pronunciation keys and values must be strings')
        if len(key) > 200 or len(value) > 200:
            raise ValueError('pronunciation entry exceeds 200 characters')
        key = unicodedata.normalize('NFKC', key).strip().lower()
        value = unicodedata.normalize('NFKC', value).strip().lower()
        if (not key or not value or len(key) > 200 or len(value) > 200
                or any(unicodedata.category(c)[0] not in 'LM' for c in key)
                or any(c != ' ' and unicodedata.category(c)[0] not in 'LM' for c in value)):
            raise ValueError('use a single word key and spoken words only')
        if key in entries:
            raise ValueError('duplicate normalized pronunciation key')
        entries[key] = value
    text = unicodedata.normalize('NFKC', text).lower()
    if len(text) > limit:
        raise ValueError('normalized text exceeds pronunciation input limit')
    pattern = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(k) for k in sorted(entries, key=len, reverse=True)) + r')(?!\w)')
    # Preserve complete and incomplete bracket labels; never create/change tags.
    parts = re.split(r'(\[[^\]\n]*(?:\]|$)|(?<!\w)spell:[ \t]*[^\s*.,!?]*)', text, flags=re.MULTILINE)
    for i in range(0, len(parts), 2):
        parts[i] = pattern.sub(lambda m: entries[m.group()], parts[i])
    result = ''.join(parts)
    if len(result) > limit:
        raise ValueError('pronunciation expansion exceeds text limit')
    return result




def _pronunciation_selftest():
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    mapping = {' Hyderabad ': ' Haidarabad ', 'HELLO': 'namaste'}
    assert apply_pronunciations('HYDERABAD, hello! Hyderabadish', mapping) == 'haidarabad, namaste! hyderabadish'
    assert apply_pronunciations('Ａ', {'a': 'bee', 'bee': 'see'}) == 'bee'
    assert apply_pronunciations('[BUDHA] Hyderabad', {'budha': 'hello', 'Hyderabad': 'Haidarabad'}) == '[budha] haidarabad'
    assert apply_pronunciations('Hello', {}) == 'Hello'
    assert apply_pronunciations('Hello') == 'Hello'
    assert tokenize('Hyderabad', pronunciations=mapping) == tokenize('Haidarabad')
    expected = synthesize('haidarabad')
    assert synthesize('Hyderabad', pronunciations=mapping) == expected
    assert synthesize('hello', pronunciations={}) == synthesize('hello')
    with patch.object(shutil, 'which', return_value=None):
        assert synthesize('Hyderabad', voice='en', pronunciations=mapping) == expected
    with patch.object(shutil, 'which', return_value='/mock/espeak-ng'), patch.object(subprocess, 'run') as run:
        run.return_value.stdout = expected
        assert synthesize('Hyderabad 15!', voice='en', pronunciations=mapping) == expected
        assert run.call_args.kwargs['input'] == b'haidarabad fifteen!'
        run.side_effect = subprocess.TimeoutExpired('espeak-ng', 15)
        assert synthesize('Hyderabad', voice='en', pronunciations=mapping) == expected
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write_wav('Hyderabad', root / 'one.wav', pronunciations=mapping)
        assert (root / 'one.wav').read_bytes() == expected
        assert synthesize('[budha] Hyderabad!', pronunciations=mapping) == synthesize('[budha] Haidarabad!')
        write_wav('[chapter 1] [budha] Hyderabad!', root / 'chapters', pronunciations=mapping)
        assert (root / 'chapters' / 'chapter-1.wav').read_bytes() == synthesize('[budha] Haidarabad!')
        write_chapters('[chapter 2] Hyderabad', root / 'direct', pronunciations=mapping)
        assert (root / 'direct' / 'chapter-2.wav').read_bytes() == synthesize('Haidarabad', _pitch=50)
        invalid = [[], 'x', {'': 'hi'}, {'a': ''}, {'a': None}, {1: 'hi'},
                   {'a': '[budha] hi'}, {'a': 'hi\nhello'}, {'two words': 'hi'},
                   {'a': 'x' * 201}, {'A': 'hi', 'ａ': 'bye'},
                   {'a': 'hello ' * 30}, {'a' * 201: 'hi'}]
        for dictionary in invalid:
            with patch(__name__ + '._speech') as speech:
                try:
                    write_wav('a ' * 400, root / 'bad.wav', voice='en', pronunciations=dictionary)
                except ValueError:
                    pass
                else:
                    raise AssertionError('accepted malformed/oversized pronunciation dictionary')
                speech.assert_not_called()
                assert not (root / 'bad.wav').exists()
        for bad in ('[budha', '[chapter 1]', '2026-12-'):
            try:
                write_wav(bad, root / 'bad.wav', pronunciations=mapping)
            except ValueError:
                pass
            else:
                raise AssertionError('accepted incomplete pronunciation input')
        for bad_json in ('{', '{"Hyderabad":}', '["hello"]'):
            with patch('sys.argv', ['vazir_voice.py', 'wav', 'hello', str(root / 'bad.wav'), '--pronunciations', bad_json]), patch('sys.stderr', new=io.StringIO()):
                try:
                    main()
                except SystemExit as exc:
                    assert exc.code == 2
                else:
                    raise AssertionError('accepted incomplete CLI dictionary')
        with patch('sys.argv', ['vazir_voice.py', 'wav', 'Hyderabad', str(root / 'cli.wav'), '--tones', '--pronunciations', '{"Hyderabad":"Haidarabad"}']):
            main()
        assert (root / 'cli.wav').read_bytes() == expected
    print('vazir_voice v8: PASS (pronunciations, messy, incomplete, failures, speech, tones, characters, chapters, CLI)')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--test', action='store_true')
    commands = parser.add_subparsers(dest='command')
    commands.add_parser('tokens').add_argument('text')
    wav = commands.add_parser('wav')
    wav.add_argument('text')
    wav.add_argument('path')
    wav.add_argument('--pronunciations', help='inline JSON word-to-pronunciation object')
    wav.add_argument('--chapter', type=int)
    wav.add_argument('--replace', action='store_true')
    wav.add_argument('--speed', choices=('slow', 'normal', 'fast'), default='normal')
    mode = wav.add_mutually_exclusive_group()
    mode.add_argument('--voice', choices=('auto', 'hi', 'ur', 'en'), default='auto')
    mode.add_argument('--tones', action='store_true')
    for name in ('suno', 'analyze', 'trim', 'normalize'):
        command = commands.add_parser(name)
        command.add_argument('path')
        if name in ('suno', 'analyze'):
            command.add_argument('--silence-threshold', type=float, default=0.01)
            command.add_argument('--min-silence', type=float, default=0.1)
        else:
            command.add_argument('output')
            command.add_argument('--start', type=float, default=0)
            command.add_argument('--end', type=float)
            command.add_argument('--target-peak', type=float, default=0.95)
    args = parser.parse_args()
    if args.test and args.command is None:
        selftest()
        return
    if args.test or args.command is None:
        parser.error('choose exactly one of --test, tokens or wav')
    try:
        if args.command == 'tokens':
            print(json.dumps(tokenize(args.text)))
        elif args.command in ('suno', 'analyze'):
            print(json.dumps(suno(args.path, silence_threshold=args.silence_threshold,
                                  min_silence=args.min_silence), allow_nan=False))
        elif args.command in ('trim', 'normalize'):
            edit_wav(args.path, args.output, start=args.start, end=args.end,
                     normalize=args.command == 'normalize', target_peak=args.target_peak)
        else:
            write_wav(args.text, args.path, voice=None if args.tones else args.voice, speed=args.speed,
                      chapter=args.chapter, replace=args.replace,
                      pronunciations=json.loads(args.pronunciations) if args.pronunciations is not None else None)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))




if __name__ == '__main__':
    main()
