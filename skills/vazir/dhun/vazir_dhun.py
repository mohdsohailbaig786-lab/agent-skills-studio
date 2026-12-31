"""DHUN v2: chhoti polyphonic dhun ko offline PCM16 WAV mein banayein.

Misal: python vazir_dhun.py "sa re ga ma pa dha ni sa5" nayi.wav --tempo 120
A-G (C4 pehle se), octave 3..6, sa/re/ga/ma/pa/dha/ni aur '-' waqfa.
C# aur Bb bhi chalein; C4+E4+G4 aik chord, A4@0.5 aadha volume.
Chord ke har sur par @volume lag sakta hai; 0 khamosh aur 1 poora.
Har note ya chord aik beat; sa=C, re=D, ga=E, ma=F, pa=G, dha=A, ni=B.
Yeh fixed C-major mapping hai, raag ya asli saaz/speech engine nahin.
1..64 notes, tempo 30..300 BPM, kul 120 second tak. 22050 Hz mono,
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


def plan(notes, tempo=120):
    """Pehle tamam input jaanchein aur notes ke sample boundaries banayein."""
    if type(tempo) not in (int, float) or not math.isfinite(tempo) or not 30 <= tempo <= 300:
        raise ValueError('tempo 30..300 finite BPM chahiye')
    if isinstance(notes, str):
        notes = notes.replace(',', ' ').split()
    if not isinstance(notes, (list, tuple)) or not 1 <= len(notes) <= 64:
        raise ValueError('1..64 notes chahiye')
    hz = [event(n) for n in notes]
    if len(hz) * 60 / tempo > 120:
        raise ValueError('dhun 120 second se bari hai')
    bounds = [math.floor(i * RATE * 60 / tempo + 0.5) for i in range(len(hz) + 1)]
    return [(f, bounds[i + 1] - bounds[i]) for i, f in enumerate(hz)]


def melody_wav(notes, output, tempo=120):
    """Sine dhun nayi WAV mein likhein; purani file kabhi na mitayein."""
    events = plan(notes, tempo)
    with open(output, 'xb') as stream:
        with wave.open(stream, 'wb') as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(RATE)
            for hz, count in events:
                fade = max(1, min(round(RATE * 0.005), count // 2))
                samples = bytearray()
                for i in range(count):
                    gain = min(1.0, i / fade, (count - 1 - i) / fade)
                    if isinstance(hz, tuple):
                        signal = sum(v * math.sin(2 * math.pi * f * i / RATE)
                                     for f, v in hz) / len(hz)
                    else:
                        signal = math.sin(2 * math.pi * hz * i / RATE)
                    value = round(12000 * gain * signal)
                    samples.extend(struct.pack('<h', value))
                wav.writeframesraw(samples)
    return {'frames': sum(n for _, n in events), 'sample_rate': RATE, 'notes': len(events)}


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
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS: DHUN v2 selftests')
    elif args.notes is None or args.output is None:
        parser.error('notes aur nayi WAV ka path chahiye')
    else:
        try:
            print(melody_wav(args.notes, args.output, args.tempo))
        except (ValueError, TypeError, OSError, wave.Error) as exc:
            parser.exit(2, 'ghalati: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
