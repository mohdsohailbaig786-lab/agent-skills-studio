# Agent Skills Studio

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
