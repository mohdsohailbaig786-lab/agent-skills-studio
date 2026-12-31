"""DHUN v4: chhoti polyphonic dhun ko offline PCM16 WAV mein banayein.

Misal: python vazir_dhun.py "sa re ga ma pa dha ni sa5" nayi.wav --tempo 120
A-G (C4 pehle se), octave 3..6, sa/re/ga/ma/pa/dha/ni aur '-' waqfa.
C# aur Bb bhi chalein; C4+E4+G4 aik chord, A4@0.5 aadha volume.
Chord ke har sur par @volume lag sakta hai; 0 khamosh aur 1 poora.
Saada note ya chord aik beat; sa=C, re=D, ga=E, ma=F, pa=G, dha=A, ni=B.
Yeh fixed C-major mapping hai, raag ya asli saaz/speech engine nahin.
Lambai :whole/:half/:quarter/:eighth se 4/2/1/0.5 beats dein.
Sections API: melody_wav("A x2", path, sections={"A": "C:half D"}).
v4: fade_in/fade_out second mein, fade_scope="song" ya "note".
CLI: --fade-in 0.1 --fade-out 0.2 --fade-scope note.
export_sections(sections, directory, tempo=120) har naam ko NAME.wav banata hai.
CLI --export-sections DIRECTORY poori dhun ke saath sections bhi likhta hai.
Zero fades par v3 ke PCM bytes aur return metadata bilkul wohi hain.
Stereo API: stereo=True, left=1.0, right=0.5; dono volume 0..1.
CLI: --section "A=C:half D" --stereo --left 1 --right 0.5.
1..64 khule notes, tempo 30..300 BPM, kul 120 second tak. 22050 Hz mono,
little-endian signed PCM16; sine ke dono siron par 5ms fade hai.
Nayi file hi likhti hai; ghalat input par ValueError, mojooda file par
FileExistsError; I/O kharabi par adhoori nayi file reh sakti hai.
Sirf Python stdlib; koi network, API, model ya import-time kaam nahin.
Selftest: python vazir_dhun.py --test (test_dhun.py saath rakhein).
"""
import math
import re
import struct
import wave

RATE = 22050
ALIASES = dict(sa='C', re='D', ga='E', ma='F', pa='G', dha='A', ni='B')
SEMITONES = dict(C=-9, D=-7, E=-5, F=-4, G=-2, A=0, B=2)


def frequency(note):
    """Note ki Hz dein; waqfe ke liye zero, ghalat note par inkaar."""
    if not isinstance(note, str):
        raise ValueError('note matn hona chahiye')
    token = note.strip().lower()
    if token == '-':
        return 0.0
    octave = 4
    if token and token[-1].isdigit():
        octave = int(token[-1])
        token = token[:-1]
    accidental = 0
    if len(token) == 2 and token[0] in 'abcdefg' and token[1] in '#b':
        accidental = 1 if token[1] == '#' else -1
        token = token[0]
    letter = ALIASES.get(token, token.upper())
    if letter not in SEMITONES or not 3 <= octave <= 6:
        raise ValueError('note A-G ya sa re ga ma pa dha ni, octave 3..6 chahiye')
    return 440.0 * 2 ** ((SEMITONES[letter] + accidental + 12 * (octave - 4)) / 12)


def event(note):
    """C#4+E4@0.5 jaisa aik beat parhein; har sur ka volume 0..1 hai.

    Plus se 1..16 sur aik saath bajte hain; @ ke baghair volume 1 hai.
    Chord ka mix suron ki tadaad se taqseem hota hai taa-ke clipping na ho.
    Saada v1 note ke liye purana float nateeja barqarar rehta hai.
    """
    if not isinstance(note, str):
        raise ValueError('note matn hona chahiye')
    if '+' not in note and '@' not in note:
        return frequency(note)
    parts = note.split('+')
    if not 1 <= len(parts) <= 16:
        raise ValueError('chord mein 1..16 sur chahiye')
    voices = []
    for part in parts:
        fields = part.split('@')
        if len(fields) > 2:
            raise ValueError('har sur ka sirf aik volume chahiye')
        volume = 1.0
        if len(fields) == 2:
            if not re.fullmatch(r'(?:[01](?:\.[0-9]+)?|\.[0-9]+)', fields[1]):
                raise ValueError('volume 0..1 finite adad chahiye')
            volume = float(fields[1])
            if not 0 <= volume <= 1:
                raise ValueError('volume 0..1 chahiye')
        voices.append((frequency(fields[0]), volume))
    return tuple(voices)


DURATIONS = {'whole': 4, 'half': 2, 'quarter': 1, 'eighth': 0.5}


def expand_sections(notes, sections=None):
    """A x2 jaisi tartib kholein; sections mein A ka suron wala matn dein.

    Misal: plan('A x2', sections={'A': 'C:half D:eighth'}).
    Section ke andar doosra section nahin; khulne par bhi 1..64 sur hain.
    """
    def tokens(value):
        """Matn ya fehrist se sur lein aur had jaanchein."""
        if isinstance(value, str):
            value = value.replace(',', ' ').split()
        if not isinstance(value, (list, tuple)) or not 1 <= len(value) <= 64:
            raise ValueError('1..64 notes chahiye')
        if any(not isinstance(n, str) for n in value):
            raise ValueError('note matn hona chahiye')
        return list(value)

    notes = tokens(notes)
    if sections is None:
        return notes
    if not isinstance(sections, dict) or not 1 <= len(sections) <= 64:
        raise ValueError('sections ki 1..64 entries chahiye')
    for name, body in sections.items():
        if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', name):
            raise ValueError('section ka saada naam chahiye')
        for token in tokens(body):
            timed_event(token)
    result = []
    i = 0
    while i < len(notes):
        token = notes[i]
        group = tokens(sections[token]) if token in sections else [token]
        repeat = 1
        if i + 1 < len(notes) and re.fullmatch(r'x[0-9]+', notes[i + 1]):
            if token not in sections:
                raise ValueError('repeat sirf section ke baad chahiye')
            repeat = int(notes[i + 1][1:])
            if not 1 <= repeat <= 64:
                raise ValueError('repeat 1..64 chahiye')
            i += 1
        if len(result) + len(group) * repeat > 64:
            raise ValueError('khulne par 1..64 notes chahiye')
        result.extend(group * repeat)
        i += 1
    return result


def timed_event(note):
    """C:whole, D:half, E:quarter ya -:eighth parhein; saada sur aik beat hai.

    Whole chaar, half do, quarter aik aur eighth aadha beat hai.
    Chord ki lambai aakhir mein dein: C@0.5+E+G:half.
    """
    if not isinstance(note, str):
        raise ValueError('note matn hona chahiye')
    fields = note.split(':')
    if len(fields) > 2 or (len(fields) == 2 and fields[1] not in DURATIONS):
        raise ValueError('lambai whole, half, quarter ya eighth chahiye')
    return event(fields[0]), DURATIONS[fields[1]] if len(fields) == 2 else 1


def plan(notes, tempo=120, sections=None):
    """Sur, repeat aur lambai jaanch kar jama beats se sample sarhadein banayein."""
    if type(tempo) not in (int, float) or not math.isfinite(tempo) or not 30 <= tempo <= 300:
        raise ValueError('tempo 30..300 finite BPM chahiye')
    events = [timed_event(n) for n in expand_sections(notes, sections)]
    beats = sum(length for _, length in events)
    if beats * 60 / tempo > 120:
        raise ValueError('dhun 120 second se bari hai')
    result = []
    elapsed = 0
    previous = 0
    for hz, length in events:
        elapsed += length
        boundary = math.floor(elapsed * RATE * 60 / tempo + 0.5)
        result.append((hz, boundary - previous))
        previous = boundary
    return result


def melody_wav(notes, output, tempo=120, *, sections=None, stereo=False, left=1.0, right=1.0,
               fade_in=0.0, fade_out=0.0, fade_scope="song"):
    """Sine dhun nayi WAV mein likhein; purani file kabhi na mitayein."""
    if type(stereo) is not bool:
        raise ValueError('stereo bool chahiye')
    for volume in (left, right):
        if type(volume) not in (int, float) or not math.isfinite(volume) or not 0 <= volume <= 1:
            raise ValueError('left aur right volume 0..1 finite chahiye')
    for duration in (fade_in, fade_out):
        if type(duration) not in (int, float) or not math.isfinite(duration) or not 0 <= duration <= 120:
            raise ValueError('fade 0..120 finite second chahiye')
    if fade_scope not in ('note', 'song'):
        raise ValueError('fade_scope note ya song chahiye')
    events = plan(notes, tempo, sections)
    total = sum(n for _, n in events)
    offset = 0
    with open(output, 'xb') as stream:
        with wave.open(stream, 'wb') as wav:
            wav.setnchannels(2 if stereo else 1)
            wav.setsampwidth(2)
            wav.setframerate(RATE)
            for hz, count in events:
                fade = max(1, min(round(RATE * 0.005), count // 2))
                samples = bytearray()
                for i in range(count):
                    gain = min(1.0, i / fade, (count - 1 - i) / fade)
                    position = i if fade_scope == 'note' else offset + i
                    length = count if fade_scope == 'note' else total
                    if fade_in:
                        gain *= min(1.0, position / max(1, round(fade_in * RATE)))
                    if fade_out:
                        gain *= min(1.0, (length - 1 - position) / max(1, round(fade_out * RATE)))
                    if isinstance(hz, tuple):
                        signal = sum(v * math.sin(2 * math.pi * f * i / RATE)
                                     for f, v in hz) / len(hz)
                    else:
                        signal = math.sin(2 * math.pi * hz * i / RATE)
                    value = round(12000 * gain * signal)
                    if stereo:
                        samples.extend(struct.pack('<hh', round(12000 * gain * signal * left),
                                                   round(12000 * gain * signal * right)))
                    else:
                        samples.extend(struct.pack('<h', value))
                wav.writeframesraw(samples)
                offset += count
    return {'frames': sum(n for _, n in events), 'sample_rate': RATE, 'notes': len(events)}


def export_sections(sections, directory, tempo=120, **options):
    """Har naam wala section alag NAME.wav mein likhein; overwrite nahin hota.

    Har section aik martaba export hota hai, tartib ke repeats ke baghair.
    Directory pehle se honi chahiye; sab input aur takrao pehle jaanchein.
    I/O kharabi par pehle bani files reh sakti hain; tempo aur fades wohi hain.
    """
    from pathlib import Path
    import inspect
    if not isinstance(sections, dict) or not sections:
        raise ValueError('sections ki 1..64 entries chahiye')
    if 'sections' in options:
        raise ValueError('nested sections nahin chahiye')
    root = Path(directory)
    if not root.is_dir():
        raise ValueError('export directory pehle banayein')
    expand_sections(next(iter(sections)), sections)
    targets = [(name, root / (name + '.wav')) for name in sections]
    if len({str(path).casefold() for _, path in targets}) != len(targets):
        raise ValueError('section filenames mukhtalif chahiye')
    for name, target in targets:
        inspect.signature(melody_wav).bind(sections[name], target, tempo, **options)
        plan(sections[name], tempo)
        if target.exists():
            raise FileExistsError(str(target))
    # Be-file validation bhi renderer ki tarah karein.
    for key, value in options.items():
        if key == 'stereo':
            if type(value) is not bool:
                raise ValueError('stereo bool chahiye')
        elif key == 'fade_scope':
            if value not in ('note', 'song'):
                raise ValueError('fade_scope note ya song chahiye')
        else:
            maximum = 120 if key in ('fade_in', 'fade_out') else 1
            if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= maximum:
                raise ValueError('export option ki had ghalat hai')
    return {name: melody_wav(sections[name], target, tempo, **options)
            for name, target in targets}


def selftest():
    """Saath wali file ke offline imtehan chalayein."""
    from test_dhun import selftest as run_tests
    run_tests()


def main():
    """Command line input lein aur samajhne layak nateeja dein."""
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('notes', nargs='?')
    parser.add_argument('output', nargs='?')
    parser.add_argument('--tempo', type=float, default=120)
    parser.add_argument('--fade-in', type=float, default=0.0)
    parser.add_argument('--fade-out', type=float, default=0.0)
    parser.add_argument('--fade-scope', choices=('note', 'song'), default='song')
    parser.add_argument('--export-sections', metavar='DIRECTORY')
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--section', action='append', default=[])
    parser.add_argument('--stereo', action='store_true')
    parser.add_argument('--left', type=float, default=1.0)
    parser.add_argument('--right', type=float, default=1.0)
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS: DHUN v4 selftests')
    elif args.notes is None or args.output is None:
        parser.error('notes aur nayi WAV ka path chahiye')
    else:
        try:
            sections = {}
            for item in args.section:
                name, separator, body = item.partition('=')
                if not separator or name in sections:
                    raise ValueError('har section aik martaba NAME=notes dein')
                sections[name] = body
            print(melody_wav(args.notes, args.output, args.tempo,
                             sections=sections if args.section else None,
                             stereo=args.stereo, left=args.left, right=args.right,
                             fade_in=args.fade_in, fade_out=args.fade_out, fade_scope=args.fade_scope))
            if args.export_sections:
                print(export_sections(sections, args.export_sections, args.tempo,
                                      stereo=args.stereo, left=args.left, right=args.right,
                                      fade_in=args.fade_in, fade_out=args.fade_out,
                                      fade_scope=args.fade_scope))
        except (ValueError, TypeError, OSError, wave.Error) as exc:
            parser.exit(2, 'ghalati: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
