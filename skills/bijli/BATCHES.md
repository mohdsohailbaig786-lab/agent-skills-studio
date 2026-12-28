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

## Batch 4 (partial release)

Four new offline standard-library audio skills committed on 28 December 2026:

- [polarity_invert](polarity_invert.py): invert mono sample polarity.
- [sample_reverse](sample_reverse.py): reverse mono sample order.
- [moving_average](moving_average.py): causal boxcar smoother with available-sample startup.
- [pre_emphasis](pre_emphasis.py): first-order FIR pre-emphasis.

Each has a usage docstring, JSON CLI and deterministic `selftest()` via `--test`, covering normal, messy and adhura/invalid inputs. No network, packages, secrets or file writes. Inputs capped at 100000 finite samples with absolute value <=1000000. No anti-aliasing or production mastering guarantee.

The planned remaining skills, `slew_limiter` and `peak_decay_envelope`, are NOT released: GitHub rejected further commits with HTTP 429 even after cooldown. Batch 4 is not complete until those files and final Actions verification are added. Scope restricted to skills/bijli/; no TEAM.md or other-member edits.
