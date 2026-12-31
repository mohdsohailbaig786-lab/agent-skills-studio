# Bijli batches


## Batch 1


- [`wav_tools`](wav_tools.py)
- [`silence_cutter`](silence_cutter.py)
- [`transcript_srt`](transcript_srt.py)
- [`audio_probe`](audio_probe.py)
- [`loudness_report`](loudness_report.py)
- [`srt_validator`](srt_validator.py)

## Batch 2

Six new standard-library-only offline modules (28 December 2026):

| Skill | Purpose |
|---|---|
| [dc_offset_remove](dc_offset_remove.py) | Center normalized PCM samples; report over-range rather than silently clip. |
| [mid_side_codec](mid_side_codec.py) | Reversible L/R to mid/side transform; no gain normalization. |
| [pcm_quantizer](pcm_quantizer.py) | Signed 8/16/24/32-bit PCM integers, ties-to-even and saturation accounting. |
| [beat_grid](beat_grid.py) | Constant-tempo beat markers with independent sample rounding. |
| [channel_router](channel_router.py) | Reorder/duplicate channels and insert silence without mixing. |
| [cue_sheet_parser](cue_sheet_parser.py) | Strict single-file AUDIO/WAVE CUE subset to 75fps track offsets. |

### Usage and test evidence

Each module starts with a purpose/input/output/failure/network usage docstring.
Run `python3 skills/bijli/<module>.py input.json` for JSON output on stdout;
run `python3 skills/bijli/<module>.py --test` for deterministic offline
`selftest()` assertions grouped as normal, messy, and adhura/failure.
No external packages, API calls, keys, binary assets or output-file writes.

[Skill selftests run #75](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52260935887)
reported **Success**, and all six Batch 2 rows **PASS**, at code commit
[891e6d7](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/891e6d75170374ea8f482998d1d759be14c8a6b8) (includes all six modules).
The workflow also runs for this index update; its final result is reported in the release handoff.

### Scope and limitations

The PCM tools operate on finite in-memory JSON arrays, not WAV decoding,
speech recognition, integrated loudness measurement or silence cutting.
DC removal and mid/side decoding can produce over-range output; no hidden
normalization. Quantization has no dither/noise shaping. Beat grid is not
beat detection and has no tempo map. Routing is not a downmix. CUE parsing
rejects unsupported directives/multiple files and does not inspect source audio.

Distinct from the six existing Bijli modules and the inspected Studio member
folders. Signal Desk's skill indexes and `two_d_sounds.py` were checked:
that module synthesizes game effects through FFmpeg; these six process
explicit sample arrays or edit metadata and neither synthesize effects nor
copy Signal Desk code. No edits outside `skills/bijli/`.


## Batch 3

Six new standard-library-only offline audio modules (28 December 2026).

| Skill | Purpose |
|---|---|
| [equal_power_pan](equal_power_pan.py) | Pan mono samples into stereo with equal-power gains. |
| [sample_crossfade](sample_crossfade.py) | Blend equal-length mono arrays with a linear fade. |
| [single_tap_echo](single_tap_echo.py) | Add one delayed dry-signal copy, retaining the full tail. |
| [linear_resample](linear_resample.py) | Interpolate mono samples at an explicit positive rate ratio. |
| [zero_crossing_rate](zero_crossing_rate.py) | Measure sign transitions while ignoring exact-zero samples. |
| [tanh_waveshaper](tanh_waveshaper.py) | Apply a bounded monotonic tanh soft saturation curve. |

### Usage and tests

Each module documents purpose, JSON inputs/output, command/example, failures and no-network execution. Run `python3 skills/bijli/<module>.py input.json`; run `python3 skills/bijli/<module>.py --test` for `selftest()` with normal, messy/edge and adhura/invalid-input assertions. Missing fields, booleans/nonfinite samples and invalid controls fail closed with exit 2. No dependencies, network, secrets, file writes or import-time effects. Arrays are capped at 100000 samples.

### Distinct scope and limits

- **equal_power_pan**: No binaural processing; no limiting; center channel amplitudes are sqrt(0.5).
- **sample_crossfade**: Whole-array blend, not clip splicing; singleton uses midpoint; no equal-power curve.
- **single_tap_echo**: No feedback/reverb; can exceed unit amplitude; delay is samples, not milliseconds.
- **linear_resample**: No anti-alias filter: unsuitable for production downsampling; endpoint held; output ceil(N*ratio).
- **zero_crossing_rate**: Rate denominator is adjacent NONZERO samples, not elapsed time; not pitch or speech detection.
- **tanh_waveshaper**: Unnormalized tanh changes gain; introduces harmonics; no oversampling or anti-aliasing.

These are sample-domain transforms/analysis, not Batch 1 WAV inspection, silence editing, subtitle tools or loudness reporting; not Batch 2 DC centering, M/S transform, quantization, beat markers, channel mapping or CUE parsing. Compared with linked Signal Desk skill indexes: no provider routing, message automation, model calls or FFmpeg game-effect synthesis. No Signal Desk code copied.

### Release evidence

[Code commit 9601b31](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/9601b31) contains all six modules. The repository skill-selftests.yml workflow runs all modules with --test; final index-commit workflow result and link are reported in the release handoff, not assumed here. Changes restricted to skills/bijli/; root README and TEAM.md intentionally untouched.

## Batch 4

Six new standard-library-only offline mono audio skills (28 December 2026):

| Skill | Purpose and limits |
|---|---|
| [polarity_invert](polarity_invert.py) | Invert polarity; no normalization or phase rotation. |
| [sample_reverse](sample_reverse.py) | Reverse sample order; no stretching or resampling. |
| [moving_average](moving_average.py) | Causal boxcar smoother; startup uses available samples; not a production anti-alias filter. |
| [pre_emphasis](pre_emphasis.py) | First-order FIR y[n]=x[n]-coefficient*x[n-1], previous input initially zero; may exceed unit amplitude. |
| [slew_limiter](slew_limiter.py) | Bound per-sample output change; first sample unchanged; not a peak ceiling or compressor. |
| [peak_decay_envelope](peak_decay_envelope.py) | Instant attack, multiplicative per-sample decay; starts at zero, no tail; not RMS/LUFS. |

### Usage and tests

Each module starts with purpose, usage/example JSON, input/output, failures and no-network docstring. Run `python3 skills/bijli/<module>.py input.json` for JSON stdout, or `python3 skills/bijli/<module>.py --test` for deterministic `selftest()` with normal, messy/edge and adhura/failure assertions. Tests include empty clips and invalid/missing input. Invalid CLI input/I/O exits 2. No dependencies, network, secrets, output files or import-time I/O. Input arrays are capped at 100000 finite numbers, absolute value <=1000000; booleans and numeric strings rejected. Unknown keys ignored. Controls: window integer 1..100000; coefficient/decay 0..1; max_step >0 and <=1000000.

### Distinct scope and verification

Compared with Bijli Batches 1–3 and linked Signal Desk SKILLS.md/SKILLS-2.md indexes: no WAV decoding, silence/subtitle/loudness tooling, DC centering, M/S, quantization, beat/CUE generation, channel routing, panning, crossfading, echo, resampling, zero-crossing or tanh saturation. No provider routing, message automation or FFmpeg game-effect synthesis; no Signal Desk code copied. Only skills/bijli/ changed. TEAM.md, root README and other member files untouched.

GitHub temporarily rate-limited new commits; cooldown recovery completed the remaining two modules. The existing skill-selftests.yml runs all modules with --test; the final index-commit result and exact Actions link are verified in the release handoff, not assumed here.

## Batch 5

Six new standard-library-only offline audio modules (28 December 2026).

| Skill | Purpose and limits |
|---|---|
| [goertzel_tone_power](goertzel_tone_power.py) | Measure unnormalized squared DFT magnitude at one requested audio frequency. No window, pitch detection or calibrated loudness; frequency need not be a DFT bin. |
| [autocorrelation_lags](autocorrelation_lags.py) | Compute raw finite mono autocorrelation for lags zero through max_lag. Unnormalized dot products, no mean subtraction and no pitch estimate; out-of-clip lags yield zero. |
| [haar_wavelet](haar_wavelet.py) | Compute one orthonormal Haar analysis level of paired audio samples. One analysis level only; no inverse, padding, denoising or compression codec. |
| [hadamard_audio_transform](hadamard_audio_transform.py) | Compute an orthonormal Walsh-Hadamard transform of a short audio block. Natural Sylvester order, not sequency order or FFT; block transform only, no codec. |
| [convolution_reverb](convolution_reverb.py) | Apply full finite convolution to mono audio with an explicit impulse response. Direct O(N*M) convolution, not real-time; wet-only full tail; no normalization or dry mix. |
| [mu_law_compand](mu_law_compand.py) | Apply continuous mu-law amplitude compression to normalized mono audio. Continuous floating-point compressor, NOT G.711 byte encoding, PCM quantization or a decoder. |

### Usage and tests

Each module starts with a usage docstring documenting purpose, command/example JSON, inputs, output, failure behavior and offline requirements. Run `python3 skills/bijli/<module>.py input.json` for JSON stdout, or `python3 skills/bijli/<module>.py --test` for `selftest()` with three named normal, messy and adhura tests. Invalid/missing data and I/O fail with exit 2. No dependencies, network, keys, output-file writes or import-time I/O. Arrays are capped at 2048 finite numbers (absolute value <=1000000); booleans and numeric strings are rejected. JSON input is capped at one million characters. Unknown keys are ignored. Numerical checks and examples are deterministic, not audio-quality benchmarks.

### Distinct scope and release evidence

Compared with Batches 1–4 above and Signal Desk [SKILLS.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md) / [SKILLS-2.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md): these add single-frequency spectral power, lag-domain analysis, Haar and Hadamard block transforms, arbitrary impulse-response convolution, and continuous mu-law compression. Convolution is full wet-only arbitrary-IR filtering, not the existing one-tap dry-plus-echo effect. Mu-law is not PCM quantization or tanh saturation. No Signal Desk code copied and no model routing, messaging or FFmpeg sound-effect synthesis. Changes confined to `skills/bijli/`; TEAM.md, root README and other member files intentionally untouched.

Code commit [290115d](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/290115d) includes all six modules. [Skill selftests run #205](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52282543730) reported **Success**, with all six Batch 5 rows **PASS**. The final index-commit run is checked separately in the release handoff.

## Batch 6

Six new standard-library-only offline audio modules (28 December 2026).

| Skill | Purpose and limits |
|---|---|
| [hann_window](hann_window.py) | Apply a symmetric Hann taper to an audio block. No FFT or amplitude normalization. Singleton gain is one; empty stays empty. |
| [dct_audio_transform](dct_audio_transform.py) | Compute an orthonormal type-II discrete cosine transform of a mono block. Direct O(N squared) block analysis, no inverse, codec or FFT. Empty yields empty. |
| [median_despike](median_despike.py) | Remove short audio impulses with an odd-width centered median filter. Nonlinear, not moving average. Boundaries use available neighbors, even edge counts use their mean. Width 1..101 odd; no padding or latency compensation. |
| [schroeder_allpass](schroeder_allpass.py) | Process mono audio through a feedback Schroeder all-pass delay section. y[n]=-g*x[n]+x[n-delay]+g*y[n-delay], zero initial state. Delay 1..2048 samples, abs(gain)<1. Output retains input length (tail truncated), no dry mix; not a one-tap echo or FIR convolution. |
| [ring_modulate](ring_modulate.py) | Multiply input audio by a sinusoidal carrier for ring modulation. Carrier phase resets to zero for each block. No oscillator-only synthesis, oversampling or anti-alias filtering; sidebands may alias. Positive sample_rate <=384000; frequency 0..Nyquist. |
| [static_compressor](static_compressor.py) | Apply an instantaneous hard-knee amplitude-domain compressor. Below threshold unchanged; above it sign(x)*(threshold+(abs(x)-threshold)/ratio). Positive threshold <=1000000, ratio 1..1000. Linear amplitude law, NOT a dB compressor, envelope follower, limiter, mu-law or tanh; no attack/release or makeup gain. |

### Usage and tests

Each module starts with a usage docstring covering purpose, command/example, inputs, outputs, failure behavior and no-network requirements. Run `python3 skills/bijli/<module>.py input.json`, or `python3 skills/bijli/<module>.py --test` for deterministic `selftest()` with three named normal, messy and adhura tests. Normal covers a known numerical result, messy covers empty and boundary inputs, adhura rejects missing/invalid data. No dependencies, API calls, secrets, binary assets, output-file writes or import-time I/O. Arrays are limited to 2048 finite numeric samples with absolute value <=1000000; booleans and numeric strings rejected. JSON is limited to 1000000 characters; unknown keys ignored. Invalid input/I/O exits 2. These are bounded block tools, not real-time processors or audio-quality benchmarks.

### Distinct scope and release evidence

Compared against Bijli Batches 1–5 above and Signal Desk [SKILLS.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS.md), [SKILLS-2.md](https://github.com/shkshair-create/signal-desk-agent/blob/main/SKILLS-2.md), Python file inventory and [two_d_sounds.py](https://github.com/shkshair-create/signal-desk-agent/blob/main/two_d_sounds.py). These add block tapering, DCT-II analysis, nonlinear median impulse filtering, recursive all-pass processing, audio-input ring modulation and a piecewise amplitude compressor. DCT is not Haar/Hadamard; median is not moving average; recursive all-pass is not the single-tap echo or finite IR convolution; ring modulation processes supplied samples rather than synthesizing FFmpeg game effects; the linear hard-knee compressor is neither mu-law nor tanh saturation. No Signal Desk code copied. Changes confined to `skills/bijli/`; TEAM.md, root README and other member files untouched.

Code commit [3c65caa](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/3c65caaed277ed9c36b52cd156c7ec2cc03f273f) contains all six modules. [Skill selftests run](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52287599287) reported **Success**. The final index-commit workflow result is checked separately in the release handoff.

## Batch 7

Six offline Python standard-library skills. All take bounded mono JSON samples and provide deterministic normal, messy/edge, and missing-input tests via `--test`.

| Skill | Purpose and limits |
| --- | --- |
| [crest_factor](crest_factor.py) | Peak-to-RMS amplitude ratio; silence returns null |
| [cumulative_energy](cumulative_energy.py) | Running sum of squared mono samples |
| [sample_difference](sample_difference.py) | First differences between adjacent samples, with no boundary padding |
| [rail_run_report](rail_run_report.py) | Half-open spans of consecutive full-scale or over-range samples |
| [sign_occupancy](sign_occupancy.py) | Counts of negative, zero and positive samples, not transitions |
| [energy_centroid](energy_centroid.py) | Energy-weighted sample position; silence returns null |

These are sample-domain diagnostics and transforms. They do not calculate calibrated loudness, count zero crossings, apply a pre-emphasis filter with a retained initial sample, or modify clipped samples. No network or binary assets.

## Open Source Collection

29 December 2026: six compact standard-library Python adaptations of the MIT-licensed
[python_speech_features](https://github.com/jameslyons/python_speech_features),
pinned to [e280ac2b5797a3445c34820b0110885cd6609e5f](https://github.com/jameslyons/python_speech_features/commit/e280ac2b5797a3445c34820b0110885cd6609e5f).
Copyright (c) 2013 James Lyons. Each module retains the full MIT notice, source URL,
upstream commit and adaptation notes after its usage docstring.

| Skill | Upstream routine | Purpose / limits |
|---|---|---|
| [speech_frames](speech_frames.py) | sigproc.py:framesig | Split mono audio into zero-padded overlapping rectangular speech frames. Integer frame controls only; rectangular window, no FFT or speech recognition. Empty input yields one zero frame. |
| [speech_overlap_add](speech_overlap_add.py) | sigproc.py:deframesig | Reconstruct rectangular speech frames by overlap-add and coverage normalization. Rectangular analysis windows only; no custom-window inversion. Frames must be a nonempty rectangular matrix; hop <= frame width. siglen 0 means full padded length. |
| [speech_mel_scale](speech_mel_scale.py) | base.py:hz2mel,mel2hz | Convert speech feature frequency coordinates between Hertz and HTK Mel units. HTK-style scale only, not a resampler or audio pitch shifter. Hz 0..384000; Mel 0..10000. |
| [speech_cepstral_lifter](speech_cepstral_lifter.py) | base.py:lifter | Apply sinusoidal liftering to precomputed speech cepstral feature rows. Operates on supplied cepstra, not raw audio; does not compute MFCCs. L=0 bypass; negative L rejected rather than upstream bypass. |
| [speech_delta_features](speech_delta_features.py) | base.py:delta | Compute regression delta speech features using replicated edge frames. Regression across feature frames, not adjacent raw-sample differences. Edge replication; no timestamps or acceleration features. |
| [speech_mel_filterbank](speech_mel_filterbank.py) | base.py:get_filterbanks | Build triangular Mel-spaced weights for an existing real-FFT power spectrum. Weights only: no FFT/MFCC extraction. Coincident FFT bins may yield degenerate/zero filters; no hidden bin deduplication. Bins clamped to available real-FFT range. |

### Usage and tests

Run `python3 skills/bijli/<module>.py input.json` for JSON stdout, or
`python3 skills/bijli/<module>.py --test` for offline deterministic `selftest()`.
Each module has three named tests: normal (known numerical result), messy
(empty/boundary/degenerate data as appropriate), and adhura (missing/invalid fields
plus boolean rejection). No NumPy/SciPy dependency, network, keys, binary assets,
output-file writes or import-time I/O. JSON <=1000000 characters; vectors <=4096;
matrices <=512 rows/8192 cells; generated frame/filterbank matrices <=65536 cells.
Finite numeric values only; numeric strings and booleans rejected; unknown fields
ignored; invalid input/I/O exits 2. Adaptations narrow upstream APIs: rectangular
windows and integer controls, bounded blocks, no full MFCC or ASR engine.

### Duplicate review and release evidence

Compared with Bijli Batches 1–7 and Signal Desk SKILLS.md / SKILLS-2.md and file index.
Existing pre_emphasis was deliberately excluded. Mel coordinates, spectral-bank
weights, cepstral liftering and feature-frame regression are not sample-domain
resampling, DCT analysis, loudness reports or adjacent sample differences.
Speech framing and coverage-normalized overlap-add are analysis preparation and
reconstruction, not channel routing, fades, silence cutting or convolution.
Signal Desk's FFmpeg game-effect synthesis is distinct; no Signal Desk code copied.
Only skills/bijli/ changed; root README and other member folders left untouched.

Code commit `8dd3151` contains all six modules.
[Skill selftests #346](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52457866509)
reported **Success**, with all six new module rows **PASS**.
The workflow for this index commit is verified separately in the final handoff.


## Post-v1.0.0 audio/speech round — 31 December 2026

Three original offline standard-library companion skills. These live in Bijli's
folder and do not modify or silently replace the existing Vazir interfaces.

| Skill | New capability | Deliberate limits |
|---|---|---|
| [voice_duck_envelope](voice_duck_envelope.py) | Narration-sidechain attenuation of a supplied music bed, instant attack, sample-count hold and linear release; returns gains and attenuated samples. | Not speech detection, peak compression, mastering, synthesis or a voice/music mixer. Both mono arrays must already share a rate/alignment. |
| [dhun_tempo_map](dhun_tempo_map.py) | Integrates an explicit piecewise-constant BPM map and converts arbitrary beat queries to seconds and independently rounded sample positions. | No tempo inference/ramp, WAV rendering or resampling. Binary floating arithmetic; rounding is half-up. Query order/duplicates preserved. |
| [kaan_word_error](kaan_word_error.py) | Scores supplied reference/hypothesis transcripts with word-level S/D/I counts, WER and token-index alignment. | No recognition, model download, semantic judgement, punctuation removal or transliteration. Empty-reference WER is null except both-empty=0; WER may exceed 1. |

### Duplicate check and scope

Checked the repository SKILLS.md gallery, Bijli file inventory/BATCHES, and
existing skills/vazir/voice/vazir_voice.py (v35), dhun/vazir_dhun.py (v4), and
kaan/vazir_kaan.py (v3) before implementation. Existing beat_grid assumes a
constant tempo; DHUN rendering likewise takes one tempo. The new map integrates
tempo changes without rendering. Existing static_compressor controls a signal
from its own amplitude, while the new duck envelope controls a separate bed
from a supplied narration sidechain. KAAN recognizes/echoes audio; this companion
scores supplied text. Existing Parwaaz/Shaheen edit-distance tools compare
characters, not word alignments with S/D/I and WER. No existing code copied.

Only skills/bijli/ changed. TEAM.md, root gallery, workflows and all other member
folders intentionally left untouched under the round's scope restriction.
This is a companion-feature round, NOT a claim that the Vazir VOICE/DHUN/KAAN
versions or router have been upgraded/integrated.

### Usage and validation

For each module:

~~~sh
python3 skills/bijli/voice_duck_envelope.py --test
python3 skills/bijli/dhun_tempo_map.py --test
python3 skills/bijli/kaan_word_error.py --test
# Replace --test with a UTF-8 input.json path for JSON output on stdout.
~~~

Each has a usage/input/output/failure docstring, selftest(), and --test entry.
Deterministic normal, messy/edge and adhura/invalid cases cover numerical results,
reset/boundary/tie behavior, empty inputs and invalid/missing/boolean fields.
Unicode Hindi/Urdu fixtures are included for word scoring. No dependency,
network, secret, paid route, output-file write or import-time I/O.
JSON is capped at 1,000,000 characters; failure exits 2 with stderr.
VOICE: <=100000 finite normalized samples per array, threshold (0,1], floor
[0,1], integer hold/release 0..100000. DHUN: 1..256 ordered changes starting
at beat 0, BPM 1..1000, <=4096 query beats 0..1000000, integer rate 1..384000.
KAAN: <=20000 characters and <=512 whitespace tokens per transcript; exact
case/punctuation unless boolean casefold is requested; ties prefer diagonal,
then deletion, then insertion. Word scoring uses bounded O(N*M) memory/time.

### Code commits and CI evidence

- [3395338](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/339533808af8708a9e60e11605cfb5785deaf3ac): VOICE sidechain envelope.
- [8edede0](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/8edede09ee23396e8fb0386dc9cdc6c43a411d85): DHUN tempo-map timing.
- [71ddace](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/71ddace3af09ae4b7637d14f3ca53725b6f36fad): KAAN word-error alignment.

[Code push run #762](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52964570937)
completed **Success** (56s) at code commit 71ddace. The summary explicitly
lists voice_duck_envelope.py, dhun_tempo_map.py and kaan_word_error.py as **PASS**,
as well as every pre-existing Bijli module. No unrelated failing Python row was
reported. The final documentation-push run is independently checked and linked
in the release handoff; no unobserved future run is claimed here.

## Round 10 — Cue budgets, cyclic grooves aur revisable listening (2026-12-31)

Teen naye offline stdlib companions; existing VOICE v35 / DHUN v4 / KAAN v3
interfaces aur router ko tabdeel nahin kiya. Asal modules ki replacement ya
speech-quality improvement ka dawa nahin.

| Module | Naya kaam | Hudood |
|---|---|---|
| [voice_cue_fit](voice_cue_fit.py) | Narration cues ke liye whitespace word count, constant-WPM duration estimate, required WPM, slack aur over-budget flags. | Actual synthesis/duration measurement nahin; punctuation/pause allowance nahin. Urdu/Hindi whitespace tokenization heuristic hai. |
| [dhun_euclidean_rhythm](dhun_euclidean_rhythm.py) | Cyclic step grid par pulses ki even distribution, right rotation, onset indices aur wrap-around gaps. | Modular-accumulator convention; doosre Euclidean renderers se rotation mukhtalif ho sakti hai. Tempo/audio rendering nahin. |
| [kaan_partial_stability](kaan_partial_stability.py) | Supplied ASR partial hypotheses ke rolling window ka exact common token prefix aur display ke liye retract/append events. | Stable prefix bhi revise ho sakta hai; final transcript/confidence/recognition nahin. No case/punctuation normalization. |

### Pehle duplicate review

Repo SKILLS.md, Bijli inventory aur puri BATCHES history, aur existing
VOICE/DHUN/KAAN source/README dekhe. Existing voice batches/speeds/pauses audio
banate hain, cue-fit timing budget estimate nahin. SRT validator ordering aur
syntax check karta hai, speaking-rate feasibility nahin. Existing beat_grid
constant tempo markers aur dhun_tempo_map piecewise timing deta hai; naya rhythm
planner pulses choose karta hai. KAAN local Vosk recognition/echo karta hai aur
kaan_word_error reference ke saath WER; naya companion recognition ke baghair
partial hypotheses ki revisable display stability deta hai. Prior ducking,
tempo-map aur WER features dobara nahin banaye. No existing code copied.

### Istemal aur contract

Har script ka selftest() aur --test entry hai:

~~~sh
python3 skills/bijli/voice_cue_fit.py --test
python3 skills/bijli/dhun_euclidean_rhythm.py --test
python3 skills/bijli/kaan_partial_stability.py --test
# --test ki jagah UTF-8 input.json dein; result JSON stdout par aata hai.
~~~

Input examples (har object apni file mein):

~~~json
{"cues":[{"start":0,"end":1,"text":"hello world"}],"wpm":120}
{"steps":8,"pulses":3,"rotation":1}
{"partials":["salaam","salaam duniya","salaam dost"],"window":2}
~~~

VOICE: <=512 ordered positive-duration non-overlapping cues, endpoints
0..86400 seconds, WPM 30..600, <=20000 total text characters. Empty list/text
allowed; actual vocal pace may differ. DHUN: integer steps 1..1024, pulses
0..steps, rotation -1000000..1000000; positive rotation means right. Zero pulses
returns no onsets/gaps; one pulse has a full-cycle gap. KAAN: <=256 partials,
window integer 2..32, <=512 tokens each and <=20000 total characters. No stable
prefix before a full window. Apply each event by deleting retract tokens from
the previous stable display then appending append tokens; final is always false.

Each CLI reads at most 1000001 characters and rejects >1000000. Invalid,
missing, boolean-as-number, nonfinite/out-of-range inputs and I/O failures exit
2 with stderr. No dependency, network, secret, paid route, output-file write or
import-time I/O. Normal, messy/Unicode/empty, adhura/invalid tests included;
DHUN also exhaustively checks pulse counts and balanced cyclic gaps on grids
1..32, KAAN reconstructs displays from events. Existing modules/workflow and
other member folders untouched; this round changes only skills/bijli/.

### Code commits aur release gate

- a3ecc34 — VOICE cue fit.
- ff01975 — DHUN cyclic pulse planner.
- 4e3f059 — KAAN partial stability.

Existing Skill selftests workflow discovers all Python files and invokes each
with --test after push. The final handoff records the observed run/commit and
these three PASS rows; a queued or unobserved run is not a completed gate.


## Round 11 — Narration pickups, swing timing aur confidence audit (2026-12-31)

Teen naye offline stdlib companions; VOICE v35, DHUN v4 aur KAAN v3 ke
interfaces/router unchanged. Yeh original synthesis/recognition engines ka
replacement ya speech quality improvement ka dawa nahin.

| Companion | Naya kaam | Hudood |
|---|---|---|
| [voice_pickup_plan](voice_pickup_plan.py) | Old/new index-aligned narration lines compare karke context ke saath merged half-open pickup ranges deta hai. | Equal-length scripts only; insert/delete alignment, audio edits ya synthesis nahin. Exact case/whitespace comparison. |
| [dhun_swing_grid](dhun_swing_grid.py) | Har beat ke do subdivisions ko explicit long:short ratio par seconds aur independent half-up sample positions deta hai. | Constant BPM; koi inference, tempo map, humanization ya audio rendering nahin. |
| [kaan_confidence_audit](kaan_confidence_audit.py) | Evaluator-supplied word correctness/confidence se Brier, ECE aur equal-width reliability bins deta hai. | Recognition, alignment, WER, model training/recalibration ya confidence creation nahin. |

### Duplicate review

Before implementation: Bijli inventory and full BATCHES history, repository
SKILLS.md gallery, core VOICE/DHUN/KAAN source/README and skill conventions
checked. Prior cue-fit estimates duration, not script-change pickup ranges;
ducking processes audio, not recording plans. Existing beat_grid/tempo_map
place beats, Euclidean rhythm chooses pulses; swing_grid places unequal paired
subdivisions within each beat. Prior word_error scores aligned transcripts and
partial_stability tracks hypothesis revisions; neither audits supplied
probability calibration. No existing implementation copied.

### Usage, examples and bounds

All scripts accept one UTF-8 JSON file and print JSON, or --test for deterministic
offline selftest(). No network, dependencies, output writes or import-time I/O.
Invalid/oversized/missing input and I/O errors exit 2 with stderr.

~~~sh
python3 skills/bijli/voice_pickup_plan.py --test
python3 skills/bijli/dhun_swing_grid.py --test
python3 skills/bijli/kaan_confidence_audit.py --test
~~~

Example inputs (one object per file):

~~~json
{"before":["hello","world"],"after":["hello","duniya"],"context":1}
{"pairs":2,"bpm":120,"ratio":2,"sample_rate":48000}
{"observations":[{"confidence":0.8,"correct":true}],"bins":10}
~~~

Pickup: <=512 lines per script, <=40000 total characters, context integer 0..32.
Swing: pairs 1..1024, BPM 30..300, ratio 1..4 (1=straight eighths), sample rate
8000..192000; sample rounding is independent, not accumulated. Confidence:
<=10000 observations, bins 1..100, finite probabilities 0..1, boolean labels;
last bin includes 1. Empty observations return null aggregate scores, empty bins
null means. ECE is bin-dependent and neither score proves recognition quality.

Tests cover normal cases, Unicode/empty/boundaries, merging, exact sample
markers, perfect/wrong/calibrated predictions and malformed/nonfinite/boolean
numeric inputs. The existing push workflow runs every script with --test.
A queued or unobserved run is not a completed gate: the final handoff records
the actual commit/run and PASS rows after push. Other members' failures are
reported separately without changing their modules.

### Observed code-push gate

Code commits: 6522171 (VOICE pickups), 0eb6845 (DHUN swing), 610d6c1 (KAAN
confidence). [Skill selftests #814](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52987732551)
on code commit 610d6c1 completed **Success** in **1m 3s**. The summary explicitly
shows all three new companions **PASS**, plus core vazir_voice.py,
vazir_dhun.py, test_dhun.py and vazir_kaan.py **PASS**. No unrelated Python
failure row was observed. This is an observed code-push result; the final
index-push workflow is verified separately in the handoff.

## Round 12 — Takes, voice leading aur speaker occupancy (2026-12-31)

Teen naye offline stdlib companions. Existing VOICE v35 / DHUN v4 / KAAN v3
interfaces aur router ko nahin badla; in ki replacement ya recognition-quality
improvement ka dawa nahin.

| Companion | Naya kaam | Hudood |
|---|---|---|
| [voice_take_selector](voice_take_selector.py) | Caller ke noise/clipped metrics se har cue ke eligible takes rank karta hai, rejected reasons aur null selection deta hai. | Audio nahin parhta; subjective quality, dBFS/SNR ya comp/edit nahin. |
| [dhun_voice_leading](dhun_voice_leading.py) | Do fixed MIDI chords mein minimum total semitone motion assignment; ties mein smallest largest leap, phir original target indices. | 1..6 equal-size chords; octave search, no-crossing rule, progression planning aur rendering nahin. |
| [kaan_speaker_occupancy](kaan_speaker_occupancy.py) | Supplied diarization timeline se silence, single-speaker, distinct-speaker overlap, union aur per-speaker union seconds. | Labels/times caller deta hai; diarization, identity recognition, DER ya turn count nahin. Same-speaker self-overlap ek martaba ginta hai. |

### Duplicate review
Bijli inventory, poori BATCHES history, SKILLS.md gallery aur existing core
VOICE/DHUN/KAAN source/features check kiye. Pickup-plan recording ranges deta
hai, takes choose nahin karta. Loudness tools waveform metrics nikalte hain,
caller-supplied competing take metrics par eligibility/ranking nahin. DHUN
chords synthesize karta hai aur companions rhythm/timing dete hain, magar
fixed-register chord-to-chord assignment nahin. KAAN ASR/echo, WER, partial
stability aur confidence audit alag kaam hain; speech_overlap_add frame
reconstruction hai, distinct-speaker time union nahin. Koi existing code copy
nahin kiya. Sirf skills/bijli/ badla; core versions, gallery, workflows aur
dusre members ke modules untouched.

### Usage aur reproducible bounds
Har script input.json par UTF-8 JSON stdout deta hai; docstring mein example,
API run(data), failure behavior aur limitations hain. Test commands:

~~~sh
python3 skills/bijli/voice_take_selector.py --test
python3 skills/bijli/dhun_voice_leading.py --test
python3 skills/bijli/kaan_speaker_occupancy.py --test
~~~

Har module mein selftest() aur normal, messy/boundary, adhura/invalid checks
hain. Tests deterministic/offline: ties, duplicate IDs/pitches/segments,
Unicode cue/speaker, no eligible take, exact MIDI costs, touching half-open
intervals, same-speaker overlap aur malformed/missing/boolean inputs cover
hote hain. No dependencies, network, keys, writes ya import-time I/O.
CLI JSON <=1,000,000 chars; bad input/I/O exit 2. Unknown keys ignored.
VOICE <=1024 takes; globally unique IDs, noise [0,1], clipped integer
0..1,000,000, duration (0,3600]. DHUN integer MIDI 0..127, <=720
permutations. KAAN <=4096 segments within finite duration (0,86400];
float arithmetic approximate, no hidden rounding. Speaker-union accumulation
can take quadratic time in segment count, bounded by the input cap.

### Code pushes aur gate
Code commits: c190d43 (VOICE), 610556a (DHUN), af5e123 (KAAN).
[Code-push Skill selftests #840](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52994156333)
contains all three additions. Final post-documentation-push Actions result
is checked separately in the release handoff; this record does not claim an
unobserved future PASS.


## Round 13 — Splice seams, polyrhythm rendezvous aur clock calibration (2026-12-31)

Teen naye stdlib/offline companions. Core VOICE v35 / DHUN v4 / KAAN v3
interfaces aur router unchanged; yeh synthesis/recognition engines ka replacement
ya speech-quality improvement ka dawa nahin.

| Companion | Naya kaam | Hudood |
|---|---|---|
| [voice_seam_audit](voice_seam_audit.py) | Proposed cuts par sample jump, adjacent slopes, slope change, local mean/DC jump aur threshold flags. | Explicit normalized mono arrays; audio decode/edit ya audible-click guarantee nahin. |
| [dhun_polyrhythm](dhun_polyrhythm.py) | Multiple equal-spacing pulse tracks ko exact LCM tick grid par milata hai; shared/all-track rendezvous aur seconds deta hai. | No Euclidean selection, phase offsets, tempo inference, swing ya rendering. Duplicate pulse counts separate input-index tracks hain. |
| [kaan_clock_calibration](kaan_clock_calibration.py) | Paired timestamp anchors se affine OLS clock mapping, offset, drift ppm, residual flags aur query extrapolation. | Caller anchors deta hai; ASR/audio alignment, robust outlier rejection, file correction ya clamping nahin. |

### Duplicate review
Before implementation: repository recursive inventory, skills/INDEX.md, Bijli
BATCHES history aur core VOICE/DHUN/KAAN source definitions/features checked.
Existing sample_difference is whole-array first difference, not cut-local seam
context/threshold review; sample_crossfade edits samples, not seam auditing.
Euclidean rhythm chooses pulses in one cyclic grid; new polyrhythm overlays
independently spaced tracks. Tempo-map and beat/swing grids map musical beats,
not timestamp anchors from two clocks. Existing KAAN WER, confidence, partial
stability, SRT and speaker occupancy do not estimate affine clock drift.
Only skills/bijli/ changed; no other member files or workflows touched.

### Usage, bounds aur selftests
Each file exposes run(data), selftest(), JSON-file CLI and --test. No network,
keys, third-party packages, import-time I/O or output file writes. Unknown keys
ignored. UTF-8 input <=1,000,000 characters; invalid input/I/O exits 2.

~~~sh
python3 skills/bijli/voice_seam_audit.py --test
python3 skills/bijli/dhun_polyrhythm.py --test
python3 skills/bijli/kaan_clock_calibration.py --test
~~~

Example JSON inputs, one object per input.json:

~~~json
{"samples":[0,0,0.8,0.8],"cuts":[2],"threshold":0.1,"window":2}
{"pulses":[3,4],"cycles":2,"cycle_seconds":2}
{"anchors":[[0,2],[100,103],[200,204]],"queries":[50]}
~~~

VOICE: 2..100000 samples in [-1,1], <=4096 interior cut indices (order and
duplicates preserved), integer window 1..1024. Risk iff abs(jump)>threshold
in [0,2]; unavailable edge slopes are null. Local windows truncate at clip ends.
DHUN: 1..8 tracks, integer pulses 1..64, cycles 1..32, cycle seconds (0,3600],
LCM <=65536 ticks/cycle. Half-open cycle, final endpoint excluded; integer ticks
are exact, seconds approximate. KAAN: 2..1024 strictly increasing source/target
pairs in [0,86400], <=4096 queries in same range, tolerance [0,3600]. Centered
least-squares, no anchor removal. Residual flags are diagnostics, not proofs of
bad anchors. Mapped values may be negative; extrapolation explicitly labeled.
Ill-conditioned/underflowed or nonfinite fits rejected; no accuracy guarantee
for near-identical timestamps. All float metrics are approximate.

Tests cover exact fixtures, boundary cuts, duplicate/order preservation,
input immutability, 3:4 timing, duplicate-track coincidences, clock offset/drift,
noisy-anchor residual flags, extrapolation, malformed/missing/boolean/nonfinite
inputs and excessive LCM. Existing push workflow runs every Python file --test.

### Code commits aur gate
- a0e5deb — VOICE seam audit.
- 1b47187 — DHUN polyrhythm planner.
- e5d4e95 — KAAN clock calibration.
Code-push run: https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/53001293619
Final documentation-push run and the three explicit PASS rows are verified in
the release handoff. A queued/unobserved run is not treated as a completed gate.


## Round 14 — Lexicon coverage, pitch profiles aur timed phrase lookup (2026-12-31)

Teen naye offline stdlib companions; core VOICE v35 / DHUN v4 / KAAN v3
interfaces/router unchanged. Yeh synthesis/recognition engines ka replacement
ya speech-quality improvement ka dawa nahin.

| Companion | Naya kaam | Hudood |
|---|---|---|
| [voice_lexicon_audit](voice_lexicon_audit.py) | Explicit pronunciation dictionary ke covered token occurrences, uncovered type counts aur unused keys. | Whitespace/casefold policy; punctuation literal. Pronunciation correctness ya auto-guess nahin. |
| [dhun_pitch_profile](dhun_pitch_profile.py) | Supplied MIDI note durations ko 12 pitch classes mein jama, normalize aur dominant ties report karta hai. | Symbolic note-beats, timeline union/key detection/audio pitch extraction nahin. |
| [kaan_phrase_locator](kaan_phrase_locator.py) | Supplied timed words mein exact phrase occurrences aur seekable time spans; explicit maximum interword gap. | Nonoverlapping ordered word times required; no ASR, fuzzy alignment ya audio edits. |

### Duplicate review
Bijli inventory and complete BATCHES history, SKILLS.md gallery, core
VOICE/DHUN/KAAN source features and selftest workflow inspected before coding.
VOICE guesses/applies pronunciations but did not inventory explicit dictionary
coverage/unused entries. Prior cue fit counts words for timing, not lexicon
coverage. DHUN renders notes/chords and voice-leading assigns fixed chords;
this profile aggregates octave-independent pitch-class note durations instead.
KAAN transcribes/echoes; WER aligns reference text, clock calibration maps
clocks, and occupancy measures speaker union. None locates all timed exact
phrase hits under a stated gap policy. No existing code copied.
Only skills/bijli/ changed; other member modules and workflows untouched.

### Usage, examples aur contracts
Each script exposes run(data), selftest(), JSON-file CLI and --test. No network,
keys, dependencies, output writes or import-time I/O. Unknown keys ignored.
Missing/invalid input, oversized JSON and I/O errors exit 2 with stderr.

~~~sh
python3 skills/bijli/voice_lexicon_audit.py --test
python3 skills/bijli/dhun_pitch_profile.py --test
python3 skills/bijli/kaan_phrase_locator.py --test
# Replace --test with input.json to emit UTF-8 JSON on stdout.
~~~

Example JSON inputs, one per file:
~~~json
{"text":"Salaam dost salaam","lexicon":{"salaam":"sa-laam"}}
{"notes":[{"midi":60,"beats":2},{"midi":67,"beats":1}]}
{"words":[{"text":"hello","start":0,"end":0.4}],"phrase":"hello","max_gap":1}
~~~

All CLI files <=1,000,000 characters. VOICE <=40000 text characters/4096
tokens and 1024 lexicon entries; keys single unpadded tokens <=256 characters,
pronunciation strings nonblank <=256. Casefold collisions rejected; empty
text gives null coverage. DHUN <=4096 note objects, integer MIDI 0..127,
finite positive beats <=1024; empty gives zero bins/null fractions/no dominant.
Pitch classes C=0 through B=11; simultaneous notes counted separately; float
ties exact. KAAN <=4096 words, phrase <=64 whitespace tokens/4096 characters;
word tokens <=256 characters, finite times 0..86400 and end>start. Gap 0..3600,
default 1 second; casefold default true, punctuation literal. All matches,
including overlapping token matches, returned with half-open first/stop word
indices and start/end seconds. Times need not start at zero.

Selftests cover exact results, empty/Unicode data, case sensitivity, unused
entries/collisions, octave aggregation/transposition, dominant ties, timed
phrase overlaps and gap boundaries, nonmutation and missing/malformed/boolean
numeric/nonfinite inputs. Existing Skill selftests workflow invokes each
Python file with --test after push. Actual commits, final run and explicit
PASS rows are recorded in the release handoff after inspection; no queued or
unobserved run is counted as passing the BOSS gate.


## Round 15 — Speech packet deadline audit (2026-12-31)

One original stdlib/offline companion: [kaan_packet_playout](kaan_packet_playout.py).
Audits fixed-frame speech packet arrivals against explicit playout deadlines;
reports on-time/late/missing frames, per-frame slack, duplicate arrivals,
concealment milliseconds, loss fraction and longest consecutive loss burst.
Earliest duplicate wins regardless of input order; deadline equality is on time.
Empty stream returns null loss fraction. No mutation of caller input.

### Duplicate review and scope
Inspected Bijli's inventory and BATCHES history plus core KAAN source and
VOICE/DHUN feature documentation before implementation. Existing clock
calibration estimates an affine mapping from paired anchors; this tool assumes
one supplied clock and audits fixed playout deadlines. WER, confidence, partial
stability, phrase location and speaker occupancy do not model packet delivery.
No existing implementation copied. Core interfaces and versions unchanged.
Only skills/bijli/kaan_packet_playout.py and this BATCHES.md changed;
TEAM.md, workflows and all other files intentionally untouched.

### Usage and limitations
~~~sh
python3 skills/bijli/kaan_packet_playout.py --test
python3 skills/bijli/kaan_packet_playout.py input.json
~~~
~~~json
{"count":3,"frame_ms":20,"delay_ms":30,"packets":[{"seq":0,"arrival_ms":12}]}
~~~
API run(data) returns a JSON-compatible dict. count 0..4096; frame_ms
0.001..1000; delay_ms 0..60000; <=8192 arrivals in 0..86400000 ms.
seq is an integer 0..count-1 and arrival cannot precede seq*frame_ms.
Booleans, nonfinite numbers, invalid objects and missing fields rejected.
CLI UTF-8 JSON <=1,000,000 chars; invalid input/I/O exits 2. Unknown keys ignored.
selftest() covers normal, boundary/deadline equality, unsorted duplicates,
empty/all-lost/max-size streams, nonmutation and malformed/invalid inputs.
No dependencies, network, keys, writes or import-time I/O. This is not a live
receiver, adaptive jitter buffer, clock estimator, audio decoder or actual
concealment. No sequence wrapping or audio/ASR quality guarantee; float times
have approximate binary arithmetic. Generated deadlines include all expected
frames, even when no packet arrived. Source generation starts at time zero.

### Release gate
Code and documentation are pushed to main; the post-push Skill selftests run
and this module's explicit PASS row are verified separately in the release
handoff. No unobserved future PASS is claimed here.
