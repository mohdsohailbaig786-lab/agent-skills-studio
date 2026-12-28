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
