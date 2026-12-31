# Agent Skills Studio

![Vazir v1.0.0 release banner](assets/vazir-banner.svg)
## Vazir — AI agent ka maha-mantri

**Vazir** AI agent ka maha-mantri hai: studio ke **18 modules/hisson** ka ek nizaam — neeche 16 code modules ke saath docs aur community files ke do hisse shamil hain. Har hissa apni zimmedari sambhalta hai; planner ka plan ya dimaag ka mashwara apne aap kaam execute karne ki ijazat nahin hai.

### Modules aur zimmedariyan

| Module / hissa | Ek line mein kaam |
| --- | --- |
| language | Hindi, Urdu aur Hinglish matn ka tajziya aur zubaan ki pehchan; romanization tarjuma nahin. |
| knowledge | Local documents se mutaliqa maloomat aur source-line hawale nikalta hai. |
| memory | Local JSON mein yaadein save, recall aur forget karta hai. |
| planner | Maqsad ko tarteeb-war tasks aur wazahat ke sawalon mein badalta hai. |
| vision | Local tasveeron se OCR matn, layout aur confidence nikalta hai. |
| voice | Matn se local awaaz ya audio cues banane ke tools deta hai. |
| talash | Talash aur research report ko jama aur munazzam karta hai. |
| kaan | Local audio sunne, transcript aur voice se jorne ke tools deta hai. |
| haath | File kaamon ke declarative rules, preflight aur dry run sambhalta hai. |
| chor | Caller ki apni video clips ka tajziya aur measured edit style lagane ke tools deta hai. |
| dimaag | Offline mashware se munasib skill chunta hai; khud execute nahin karta. |
| connecter | Ikhtiyari bahari services aur owner GitHub deploy/Actions status se rabta deta hai. |
| core | Modules ki routing, loading aur configuration health ka markazi nizaam hai. |
| plugin | Plugins ko manage karne, shamil karne aur hatane ka hissa hai. |
| cli | Terminal se Vazir chalane aur command history sambhalne ka interface hai. |
| api | Vazir ki sahulaton ko programmatic interface se istemal karne ka hissa hai. |
| docs | [Install](docs/INSTALL.md), [Usage](docs/USAGE.md) aur [Examples](docs/EXAMPLES.md) tayyari aur istemal samjhate hain. |
| community files | [Team](TEAM.md), [Roadmap](ROADMAP.md), [Contributing](CONTRIBUTING.md) aur [Skill format](SKILL_FORMAT.md) mil kar kaam aur quality ke usool batate hain. |

### Release v1.0.0 — zubaan aur profiles

[LANGUAGE guide](skills/vazir/language/README.md): v3 ka sentiment ab maujooda **v27** mein shamil hai — Roman Urdu/Hindi/Urdu tajziya, heuristic intent/sentiment, lossy romanization, safe opt-in text helpers, sentence/token counts aur mixed-language cues. [PROFILES v3](skills/vazir/profiles/README.md): har naam ki alag local memory/settings, tags aur search, recursive diff/merge aur validated JSON import/export. Profiles plaintext hain, authentication ya encrypted vault nahin.

Asal chhay members ke latest components: Shaheen language v27; Toofan knowledge v27; Bijli voice v35; Sitara vision v18; Kohinoor memory v24; Parwaaz planner v22. Core v9, Dimaag v5, CLI v3, plugin v4 aur API v4 bhi maujood hain. [Tamam modules ka version register](TEAM.md#vazir-release-v100--version-register) aur [v1.0.0 changelog](CHANGELOG.md) mein baqi features aur hudood dekhein. Har naya module legacy router mein khud shamil nahin hota; supported entry point us ke source/guide se lein.

**BOSS ka gate:** push ke usi commit par [Skill selftests](.github/workflows/skill-selftests.yml) ka poora suite aur Vazir demo PASS hona lazmi hai. Purana green run, sirf do components ka PASS ya manual Markdown jaanch kaafi nahin. Yeh docs release/tag publish nahin karti.



### Quick start

Pehle [docs/INSTALL.md](docs/INSTALL.md) ke mutabiq tayyari karein, phir repository root se yeh ek command chalayein:

```sh
python3 skills/vazir/vazir.py planner '{"goal":"Draft; Review; Publish"}'
```

**Bunyadi nizaam aur selftests: sab kuch offline, Python stdlib-only; internet aur API keys optional hain.** Is ka matlab har optional engine ka stdlib ka hissa hona nahin: asli photo OCR ke liye Pillow/Tesseract, speech ke liye local Piper/eSpeak, transcription ke liye Vosk/model aur CHOR video kaam ke liye ffmpeg/ffprobe lag sakte hain. Pehli clone aur optional tools/models hasil karne ko internet chahiye; online connecter features ko un ki service ka rabta aur zaroorat par credentials chahiye. Local bunyadi quick start ko paid API ya key nahin chahiye.

Memory local JSON hai, encrypted vault nahin; private data Git mein na rakhein. Mazeed routes aur hudood ke liye [Vazir guide](skills/vazir/README.md) aur [entry point](skills/vazir/vazir.py) dekhein.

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
