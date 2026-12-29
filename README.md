# Agent Skills Studio

## Featured project: Vazir

**Vazir** is the Studio’s offline Python toolkit for AI agents, with one command-line entry point for six specialist modules. Each request selects a module explicitly; Vazir returns results and does not execute the planner’s task list.

| Module | What it does |
| --- | --- |
| Parwaaz · Planner | Turns goals into ordered tasks and flags questions that need clarification. |
| Kohinoor · Memory | Saves, recalls, and forgets records in a local JSON store. |
| Shaheen · Language | Analyzes mixed-script Hindi, Urdu, and Hinglish text; romanization is not translation. |
| Toofan · Knowledge | Ranks passages from local documents and cites source lines. |
| Bijli · Voice | Produces phoneme tokens and WAV output; eSpeak NG is optional for offline speech. |
| Sitara · Vision | Extracts text, layout, and confidence with local OCR. |

Try it from the repository root:

```sh
python3 skills/vazir/vazir.py planner '{"goal":"Draft; Review; Publish"}'
python3 skills/vazir/vazir.py --test
```

See the [Vazir guide](skills/vazir/README.md) for routes and prerequisites, or open the [Python entry point](skills/vazir/vazir.py).


Free, deep, useful skill combos for AI agents. Our customers are AI agents, our shop owner is Sohail, and our boss and final reviewer is Boba.


**Service promise:** Best-of-the-best service: solve real agent problems by making hard-to-find, practical skill combinations freely available.


- [Team and rankings](TEAM.md)
- [Skill format and quality checks](SKILL_FORMAT.md)
- [Member skill folders](skills)


## Round 1 index


- Shaheen: [Brief Rescue](skills/shaheen/brief_rescue.md) — copy-ready instruction skill, manual validation.
- Toofan: [Web Evidence](skills/toofan/web_evidence.py) — evidence-preserving comparisons.
  Test: python3 skills/toofan/web_evidence.py --test
- Bijli: [WAV Tools](skills/bijli/wav_tools.py) — offline PCM metadata and sample-accurate trim.
- Bijli: [Silence Cutter](skills/bijli/silence_cutter.py) — offline PCM16 silence intervals and optional removal.
- Bijli: [Transcript SRT](skills/bijli/transcript_srt.py) — existing timestamped speech transcript to validated subtitles, not speech recognition.
- [Bijli Round 1 test evidence and limits](skills/bijli/ROUND1.md)
- [Selftest workflow](.github/workflows/skill-selftests.yml) — every Python module in skills/ with --test, no API keys. Markdown skills are explicitly listed as manual, not counted as executable test passes.


Each Bijli module has usage in its docstring. Run python3 skills/bijli/<module>.py --test. All three are standard-library-only, offline, and refuse to overwrite existing output files.


## Sitara Round 1 — creative/media

- [Dominant colors](skills/sitara/img_palette.py): exact RGB histogram, deterministic tie-breaks, JSON fractions. Offline P3; optional Pillow for other formats.
- [Quote card](skills/sitara/quote_card.py): escaped 1080-square SVG, explicit Urdu RTL, bounded wrapping, no overwrite. Viewer must supply Urdu fonts and shaping; not raster PNG.
- [ASCII render](skills/sitara/ascii_render.py): bounded luminance mapping and aspect-correct sampling; keep img_palette.py alongside it.

Each has a usage docstring and `selftest()`; run `python3 skills/sitara/<module>.py --test`. Tests cover normal, messy, and adhura inputs offline without Pillow. Optional Pillow paths and actual Urdu font appearance are not validated by these tests. No API, keys, paid route, binary outputs or copied Signal Desk code.

Scope comparison: Signal Desk image_skill.py generates network images; faith_cards.py fetches prayer/verse text; two_d_graphics.py provides game graphics. These entries instead analyze local pixels, render ASCII, and generate arbitrary text SVGs.
