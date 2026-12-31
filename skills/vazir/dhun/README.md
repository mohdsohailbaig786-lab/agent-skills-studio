# Vazir DHUN v4

DHUN chhoti polyphonic dhun ko offline sine-wave PCM16 WAV mein banata hai. Sirf Python stdlib chahiye; koi network, API, model ya asli saaz/speech engine nahin. Yeh fixed C-major sargam mapping hai, raag ki samajh ka dawa nahin.

## v4 mein naya

- --fade-in aur --fade-out se seconds mein izafi fades dein: finite 0..120 seconds. Dono default 0 hain.
- --fade-scope song default hai aur poori dhun par fade lagata hai; note se har event par fade dobara lagta hai. Purana 5ms edge fade bhi rehta hai.
- --export-sections DIRECTORY poori dhun ke saath har named section ko NAME.wav mein alag likhta hai. Directory pehle banani hai; har section aik martaba export hota hai, arrangement ke repeats ke mutabiq baar baar nahin.
- Zero fades par v3 ke PCM bytes aur return metadata barqarar hain. Tempo, section/repeat, chord, duration aur stereo features bhi maujood hain.

## Sur, raftaar aur hudood

A-G, C# ya Bb, octave 3..6 (default 4), sa/re/ga/ma/pa/dha/ni aur waqfe ke liye - likhein. Sa=C, re=D, ga=E, ma=F, pa=G, dha=A, ni=B. C4+E4+G4 chord hai; A4@0.5 aadha volume hai. Har sur ka volume 0..1 aur chord mein 1..16 sur ho sakte hain.

Saada event aik beat hai; :whole, :half, :quarter, :eighth se 4, 2, 1, 0.5 beats dein. Tempo 30..300 BPM, default 120; khulne ke baad 1..64 events aur kul 120 seconds tak. Section ke andar doosra section nahin. WAV 22050 Hz little-endian signed PCM16 hai; default mono, --stereo par do channels aur --left/--right se 0..1 volume (default 1).

## CLI misalein

Repo ki root se chalayein. WAV ke paths naye hon; export directory pehle maujood ho aur target section files na hon.

~~~sh
# Saada sargam aur poori dhun ke fades
python3 skills/vazir/dhun/vazir_dhun.py "sa re ga ma pa dha ni sa5" dhun-v4.wav --tempo 120 --fade-in 0.1 --fade-out 0.2 --fade-scope song

# Chord, duration, waqfa aur har event ka fade
python3 skills/vazir/dhun/vazir_dhun.py "C4+E4@0.5+G4:half - D4:eighth" notes-v4.wav --tempo 100 --fade-in 0.02 --fade-out 0.05 --fade-scope note

# A do martaba bajega; export mein A.wav aur B.wav aik aik martaba banenge
mkdir dhun-sections-v4
python3 skills/vazir/dhun/vazir_dhun.py "A x2 B" arrangement-v4.wav --section "A=C4:half D4" --section "B=E4 G4" --tempo 120 --stereo --left 1 --right 0.5 --fade-in 0.1 --fade-out 0.2 --export-sections dhun-sections-v4

# Offline selftests; test_dhun.py saath rehni chahiye
python3 skills/vazir/dhun/vazir_dhun.py --test
~~~

## Python API aur ehtiyaat

melody_wav(notes, output, tempo=120, sections=None, stereo=False, left=1.0, right=1.0, fade_in=0.0, fade_out=0.0, fade_scope="song") mein tempo ke baad options keyword-only hain. Nateeja frames, sample_rate aur notes wala metadata hai. export_sections(sections, directory, tempo=120, **options) har naam ko us ke render metadata se map karta hai; tempo, stereo aur fades dono raaston par lagte hain.

Mojooda file overwrite nahin hoti. Ghalat input ValueError, mojooda target FileExistsError deta hai. I/O kharabi par adhoori nayi file ya pehle bani section files reh sakti hain. CLI pehle main WAV likhti hai, phir exports; export fail ho to main WAV pehle se ban chuki ho sakti hai.

## Release gate

Push ke baad isi commit par GitHub Actions ke poore suite ke selftests PASS hon. Sirf DHUN ka test pass hona release gate ke liye kaafi nahin.
