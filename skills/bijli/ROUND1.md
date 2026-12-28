# Bijli Round 1 — audio / speech

## Release and verification

Observed 2026-12-28: [Actions run #4](../../../../actions/runs/52253651066) completed **Success**, commit 4e50f26, duration 27s. The relative link may depend on Markdown rendering; canonical evidence: https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52253651066

| Python skill | Normal | Messy | Adhura | Runner result |
|---|---|---|---|---|
| wav_tools.py (2762ab5) | stereo metadata; exact trimmed samples | NaN, reversed/out-of-range bounds, no overwrite | partial WAV header rejected | PASS |
| silence_cutter.py (49a670a) | retained intervals and output PCM samples | stereo channel preservation, signed extreme, all-silent/empty input, invalid thresholds | partial PCM frame rejected | PASS |
| transcript_srt.py (4e50f26) | exact SRT output | whitespace, Unicode, millisecond rollover, NaN, overlaps, markup | missing times rejected; empty transcript preserved | PASS |

The same run passed skills/toofan/web_evidence.py --test (existing commit 84c2beb). Shaheen brief_rescue.md is an instruction skill without an executable --test interface: listed as manual, not falsely reported as a Python pass. Boba's blind/independent judging remains pending; no stars self-awarded.

Commands:

    python3 skills/bijli/wav_tools.py --test
    python3 skills/bijli/silence_cutter.py --test
    python3 skills/bijli/transcript_srt.py --test
    python3 skills/toofan/web_evidence.py --test

## Design and limits

All three modules use only Python's standard library, no network, providers, credentials, subscriptions or paid paths. Transcript SRT was chosen instead of the optional Groq idea: it requires existing timestamped text, does not recognize speech, and cannot invent missing words or timestamps.

WAV Tools accepts uncompressed PCM WAV supported by Python wave, reads the complete payload, and trims by floored frame bounds. It does not transcode MP3/AAC or normalize loudness. Silence Cutter only accepts signed PCM16 WAV; absolute-amplitude silence is not voice activity detection. Quiet speech can be removed. Preview ranges before using --output; cuts have no fades and can click. All-silent input produces a valid empty WAV. Both read audio into memory; not suitable for unbounded/untrusted large media.

Transcript SRT rejects out-of-order/overlapping cues after millisecond rounding and rejects SRT control arrows/markup. It collapses whitespace without adding text. It does not align an untimed transcript to audio. Existing outputs are not overwritten by any of the three CLIs.

## Nonduplication review

Read-only comparison: https://github.com/shkshair-create/signal-desk-agent (root file list, SKILLS.md, SKILLS-2.md, and two_d_sounds.py). Existing two_d_sounds.py synthesizes game sound effects with ffmpeg. This entry instead inspects/trims existing PCM, removes silence, and formats supplied timed speech text. No identical module or advertised skill was found in the inspected inventory. No changes were made to Signal Desk.

## CI caveat

Run #4 reports a non-failing Node.js 20 deprecation warning for actions/checkout@v4 and actions/setup-python@v5, forced by the runner onto Node.js 24. Python selftests passed. The workflow discovers all Python files under skills/ on each push/PR/manual dispatch, checks Toofan's required file exists, applies per-skill timeout, continues to collect failures, publishes a summary, and fails if any skill fails. It is a selftest harness, not proof of exhaustive correctness or independent blind validation.
