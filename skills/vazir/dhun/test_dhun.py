"""DHUN v4 ke offline imtehan; python test_dhun.py --test chalayein.

Temporary WAV files khud saaf hoti hain; network aur bahari package nahin.
Normal, kinare aur na-mukammal input sab jaanche jate hain.
"""
import math
from pathlib import Path
import struct
import tempfile
import wave

from vazir_dhun import RATE, frequency, melody_wav, plan, export_sections


def reject(call, kind=ValueError):
    """Lazmi inkaar na mile to imtehan nakam karein."""
    try:
        call()
    except kind:
        return
    raise AssertionError('ghalat input qabool hua')


def selftest():
    """Sur, tempo, WAV, waqfa aur file hifazat jaanchein."""
    test_v4()
    test_v3()
    assert frequency('C#') == frequency('Db4')
    assert frequency('Bb') == frequency('A#4')
    assert frequency('B#4') == frequency('C5')
    assert frequency('Cb4') == frequency('B3')
    assert abs(frequency('C#4') - 277.18263098) < 0.00001
    assert plan('A')[0] == (440.0, 11025)
    assert plan('C+E+G')[0][0] == tuple((frequency(n), 1.0) for n in ('C', 'E', 'G'))
    for bad in ('C+', '+C', 'C++E', 'C@', 'C@-1', 'C@1.1', 'C@nan',
                'C@inf', 'C@0.5@0.2', 'C@True', '+'.join(['C'] * 17)):
        reject(lambda: plan(bad))
    assert frequency('A') == 440.0
    assert frequency('A5') == 880.0
    assert abs(frequency('C4') - 261.6255653) < 0.00001
    for a, b in zip('sa re ga ma pa dha ni'.split(), 'C D E F G A B'.split()):
        assert frequency(a) == frequency(b)
    assert frequency(' SA5 ') == frequency('C5')
    assert frequency('-') == 0
    assert len(plan('sa, re  ga')) == 3
    for bad in ('', 'H', 'C##', 'Cb#', 'C#2', 'C@nan', 'C2', 'A7', 'sa44', 'rest', None, True):
        reject(lambda: frequency(bad))
    for bad in (0, -1, 29, 301, float('nan'), float('inf'), True, '120', None):
        reject(lambda: plan('C', bad))
    for bad in ('', [], None, ['H'], ['C'] * 65, 42):
        reject(lambda: plan(bad))
    reject(lambda: plan(['C'] * 64, 30))
    assert sum(n for _, n in plan(['C'] * 60, 30)) == 120 * RATE
    assert sum(n for _, n in plan(['C'] * 64, 137.5)) == math.floor(64 * RATE * 60 / 137.5 + 0.5)
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        first = root / 'first.wav'
        info = melody_wav('A - sa5', first, 120)
        assert info == {'frames': 33075, 'sample_rate': RATE, 'notes': 3}
        with wave.open(str(first), 'rb') as wav:
            assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) == (1, 2, RATE, 33075)
            assert wav.getcomptype() == 'NONE'
            raw = wav.readframes(wav.getnframes())
        samples = [v[0] for v in struct.iter_unpack('<h', raw)]
        assert len(samples) == 33075
        assert max(samples) <= 12000 and min(samples) >= -12000
        assert max(samples) > 10000 and min(samples) < -10000
        assert all(v == 0 for v in samples[11025:22050])
        assert all(samples[i] == 0 for i in (0, 11024, 11025, 22049, 22050, 33074))
        crossings = sum(a <= 0 < b for a, b in zip(samples[:11024], samples[1:11025]))
        assert abs(crossings - 220) <= 1
        before = first.read_bytes()
        reject(lambda: melody_wav('C', first), FileExistsError)
        assert first.read_bytes() == before
        second = root / 'second.wav'
        melody_wav(['A4', '-', 'C5'], second, 120)
        assert second.read_bytes() == before
        slow = root / 'slow.wav'
        melody_wav('A', slow, 60)
        with wave.open(str(slow), 'rb') as wav:
            assert wav.getnframes() == RATE
        def read_samples(notes, name):
            """Nayi dhun ke PCM samples parhein."""
            target = root / name
            melody_wav(notes, target)
            with wave.open(str(target), 'rb') as wav:
                assert wav.getnframes() == 11025
                return [v[0] for v in struct.iter_unpack('<h', wav.readframes(11025))]

        sharp = read_samples('C#4', 'sharp.wav')
        assert sharp == read_samples('Db4', 'flat.wav')
        full = read_samples('A4', 'full.wav')
        half = read_samples('A4@0.5', 'half.wav')
        assert max(half) <= 6000
        assert all(abs(h - f / 2) <= 0.5 for h, f in zip(half, full))
        assert not any(read_samples('A@0', 'mute.wav'))
        assert full == read_samples('A@1', 'unity.wav')
        chord = read_samples('C4@0.25+E4@0.5+G4@1', 'chord.wav')
        assert max(chord) <= 12000 and min(chord) >= -12000
        for i in range(11025):
            gain = min(1.0, i / 110, (11024 - i) / 110)
            expected = round(12000 * gain * (sum(v * math.sin(2 * math.pi * frequency(n) * i / RATE)
                             for n, v in (('C4', .25), ('E4', .5), ('G4', 1))) / 3))
            assert chord[i] == expected
            assert full[i] == round(12000 * gain * math.sin(2 * math.pi * 440.0 * i / RATE))
        invalid = root / 'bad.wav'
        reject(lambda: melody_wav('C H', invalid))
        assert not invalid.exists()
        missing = root / 'missing' / 'out.wav'
        reject(lambda: melody_wav('C', missing), OSError)


def test_v3():
    """Lambai, repeat aur stereo ke saath purana rawayya jaanchein."""
    assert [n for _, n in plan('A:whole A:half A:quarter A:eighth')] == [44100, 22050, 11025, 5513]
    assert plan('A:quarter') == plan('A')
    assert sum(n for _, n in plan(['C:eighth'] * 63, 137.5)) == math.floor(31.5 * RATE * 60 / 137.5 + 0.5)
    assert plan('C+E@0.5:half')[0][1] == 22050
    sections = {'A': 'C:half D:eighth', 'B': '-:quarter E'}
    assert plan('A x2 B', sections=sections) == plan('C:half D:eighth C:half D:eighth -:quarter E')
    assert len(plan('A x64', sections={'A': 'C:eighth'})) == 64
    for bad in ('C:', 'C:full', 'C:half:whole', ':half'):
        reject(lambda: plan(bad))
    for bad in ('A x0', 'A x65', 'A x-1', 'A x2 x2', 'Unknown x2'):
        reject(lambda: plan(bad, sections=sections))
    reject(lambda: plan('A x33', sections={'A': 'C D'}))
    reject(lambda: plan('A', sections={'A': 'A x2'}))
    reject(lambda: plan('A', sections={'A': 'H'}))
    reject(lambda: plan('A', sections={}))
    reject(lambda: plan(['C:whole'] * 16, 30))
    assert sum(n for _, n in plan(['C:whole'] * 15, 30)) == 120 * RATE
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        def render(name, notes='A', **kwargs):
            """WAV ke channels, frames aur PCM aik saath wapas dein."""
            path = root / (name + '.wav')
            info = melody_wav(notes, path, **kwargs)
            with wave.open(str(path), 'rb') as wav:
                channels, frames = wav.getnchannels(), wav.getnframes()
                assert wav.getsampwidth() == 2 and wav.getframerate() == RATE
                raw = wav.readframes(frames)
            return channels, frames, raw, info
        mono = render('mono')
        stereo = render('stereo', stereo=True, left=1, right=0.5)
        assert stereo[:2] == (2, 11025)
        assert mono[:2] == (1, 11025)
        assert stereo[3] == mono[3]
        pairs = list(struct.iter_unpack('<hh', stereo[2]))
        values = [v[0] for v in struct.iter_unpack('<h', mono[2])]
        assert [left for left, _ in pairs] == values
        assert all(abs(right - left / 2) <= 0.5 for left, right in pairs)
        assert any(right for _, right in pairs)
        muted = render('muted', stereo=True, left=0, right=1)
        assert all(left == 0 for left, _ in struct.iter_unpack('<hh', muted[2]))
        assert [right for _, right in struct.iter_unpack('<hh', muted[2])] == values
        silence = render('silence', '-', stereo=True)
        assert not any(silence[2])
        duration = render('duration', 'A:whole -:half C:eighth')
        assert duration[1] == 71663
        repeated = render('repeat', 'A x2', sections={'A': 'C:half D:eighth'})
        explicit = render('explicit', 'C:half D:eighth C:half D:eighth')
        assert repeated == explicit
        assert render('quarter', 'A:quarter') == mono
        assert render('unity', stereo=True)[2] == b''.join(struct.pack('<hh', v, v) for v in values)
        badpath = root / 'invalid.wav'
        for bad in (-1, 1.1, True, float('nan'), float('inf'), '1'):
            reject(lambda: melody_wav('A', badpath, stereo=True, left=bad))
            reject(lambda: melody_wav('A', badpath, stereo=True, right=bad))
        reject(lambda: melody_wav('A', badpath, stereo='yes'))
        reject(lambda: melody_wav('A x0', badpath, sections=sections))
        assert not badpath.exists()


def test_v4():
    """BPM, dono fades, alag section WAV aur purane bytes jaanchein."""
    import subprocess
    import sys
    for bpm in (30, 60, 120, 137.5, 300):
        assert sum(n for _, n in plan('C:half D:eighth', bpm)) == math.floor(2.5 * RATE * 60 / bpm + .5)
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        def render(name, **options):
            """Do suron ke PCM samples lein."""
            path = root / (name + '.wav')
            info = melody_wav('A A', path, **options)
            with wave.open(str(path), 'rb') as wav:
                raw = wav.readframes(wav.getnframes())
            return info, [s[0] for s in struct.iter_unpack('<h', raw)]
        legacy, plain = render('plain')
        assert render('zero', fade_in=0, fade_out=0)[1] == plain
        for scope in ('note', 'song'):
            for fi, fo in ((.2, 0), (0, .3), (.2, .3), (2, 2)):
                info, samples = render(scope + str(fi) + str(fo), fade_in=fi, fade_out=fo, fade_scope=scope)
                assert info == legacy and samples != plain
                for j in range(len(samples)):
                    i = j % 11025
                    p = i if scope == 'note' else j
                    size = 11025 if scope == 'note' else 22050
                    gain = min(1.0, i / 110, (11024 - i) / 110)
                    if fi:
                        gain *= min(1.0, p / round(fi * RATE))
                    if fo:
                        gain *= min(1.0, (size - 1 - p) / round(fo * RATE))
                    assert samples[j] == round(12000 * gain * math.sin(2 * math.pi * 440 * i / RATE))
        badpath = root / 'bad.wav'
        for value in (-1, 121, True, None, '1', float('nan'), float('inf')):
            reject(lambda: melody_wav('A', badpath, fade_in=value))
            reject(lambda: melody_wav('A', badpath, fade_out=value))
        reject(lambda: melody_wav('A', badpath, fade_scope='bad'))
        assert not badpath.exists()
        sections = {'Intro': 'C:half -:eighth', 'Verse': 'E@.5+G A'}
        options = dict(stereo=True, left=.5, right=1, fade_in=.05, fade_out=.1)
        result = export_sections(sections, root, 90, **options)
        assert set(result) == set(sections)
        for name, body in sections.items():
            expected = root / (name + '_expected.wav')
            assert melody_wav(body, expected, 90, **options) == result[name]
            assert expected.read_bytes() == (root / (name + '.wav')).read_bytes()
        before = (root / 'Verse.wav').read_bytes()
        reject(lambda: export_sections({'Fresh': 'C', 'Verse': 'D'}, root), FileExistsError)
        assert not (root / 'Fresh.wav').exists()
        assert (root / 'Verse.wav').read_bytes() == before
        reject(lambda: export_sections({'Safe': 'C', '../bad': 'D'}, root))
        reject(lambda: export_sections({'Safe': 'C', 'Bad': 'H'}, root))
        reject(lambda: export_sections({'Safe': 'C'}, root, fade_in=-1))
        assert not (root / 'Safe.wav').exists()
        cli_dir = root / 'cli'
        cli_dir.mkdir()
        cli = subprocess.run([sys.executable, str(Path(__file__).with_name('vazir_dhun.py')),
                              'Intro', str(root / 'cli.wav'), '--section', 'Intro=A',
                              '--tempo', '60', '--fade-in', '.1', '--fade-out', '.2',
                              '--fade-scope', 'note', '--export-sections', str(cli_dir)],
                             capture_output=True, text=True)
        assert cli.returncode == 0, cli.stderr
        with wave.open(str(cli_dir / 'Intro.wav'), 'rb') as wav:
            assert wav.getnframes() == RATE


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.parse_args()
    selftest()
    print('PASS: DHUN v3 lambai, repeat, stereo, v2/v1 regression, safety')
