# Vazir Voice v35

Yeh offline Hindi/Hinglish/English aur Urdu ke taqribi phoneme tokens aur WAV cues ka auzar hai. CLI optional offline speech engine istemal kar sakti hai; engine na mile ya fail ho to deterministic tones milte hain. Roman Urdu ke liye --voice ur dein; --tones se jaan boojh kar tones banayein. Yeh voice cloning ya speech recognition nahin hai.

## v35 mein naya

- Batch ki har string ki alag raftaar: --speeds ki JSON list mein slow, normal ya fast dein. List ki lambai strings jitni ho. Is ke baghair --speed (default normal) sab par lagta hai; local [slow]/[fast] tags apne hisse par tarjeeh rakhte hain.
- --pause seconds ka JSON adad ya har darmiyani gap ki list leta hai (n strings ke liye n-1 gaps). Har gap 0..60 seconds, majmua zyada se zyada 120 seconds; finite adad lazmi hai. Raftaar se yeh chuppi nahin badalti.
- --split default hai: nayi directory mein 001.wav, 002.wav waghera. Gap pichhli clip ke aakhir mein aata hai; aakhri clip ke baad koi izafi gap nahin.
- --join se ek nayi juri WAV file banti hai. Sab clips ke channels, sample width aur sample rate ek jaise hone chahiye; warna --split istemal karein.
- Purana batch rawayya barqarar hai: speeds ke baghair aik global speed, pause=0 aur split=True.

## CLI misalein

Repo ki root se chalayein; har misal ka output path naya hona chahiye.

~~~sh
# Roman Urdu ki aik WAV
python3 skills/vazir/voice/vazir_voice.py wav "Salaam duniya" salaam.wav --voice ur

# Har string ki raftaar, aadha second ka gap, alag files
python3 skills/vazir/voice/vazir_voice.py batch '["hello", "salaam"]' voice-clips --speeds '["slow", "fast"]' --pause 0.5 --split --tones

# Teen strings, do mukhtalif gaps, aik juri file
python3 skills/vazir/voice/vazir_voice.py batch '["hello", "salaam", "goodbye"]' joined.wav --speeds '["slow", "normal", "fast"]' --pause '[0.25, 0.5]' --join --tones

# Purana saada batch bhi chalta hai
python3 skills/vazir/voice/vazir_voice.py batch '["hello", "salaam"]' purane-clips --speed fast --tones

# Offline selftests
python3 skills/vazir/voice/vazir_voice.py --test
~~~

## Python API aur hudood

synthesize_batch(lines, speeds=None, pause=0, split=True) default par WAV bytes ki list aur split=False par aik WAV ke bytes deta hai; koi file nahin likhta. write_batch(lines, directory, ...) alag files ki paths ki list deta hai; split=False mein doosra argument nayi WAV file ka path hai aur wahi path wapas milta hai. Python API default tones rakhti hai; speech ke liye voice="auto", "hi", "ur" ya "en" dein.

Batch mein 1..32 strings, kul 8,000 haroof aur har item ki 1,000-haroof wali normalization/expansion had hai. Chapter labels batch mein mana hain. Kaam serial aur offline hai, parallel engine nahin. Mojooda output path overwrite nahin hota; I/O kharabi se nayi directory adhoori reh sakti hai.

Purane tokens, wav, guess, suno/analyze, trim, normalize, pitch, ramp, jitter, master, noise-detect, noise-cancel aur polish commands bhi maujood hain. suno/analyze WAV ka hisaab dete hain, transcription nahin. Noise reduction/polish heuristics hain, insani jaisi awaaz ki guarantee nahin; sun kar jaanch zaroor karein.

## Release gate

Push ke baad isi commit par GitHub Actions mein poore suite ke selftests PASS hon. Sirf voice ka local test release gate ka badal nahin.
