# Shaheen text/language skills

See [BATCHES.md](BATCHES.md) for batches 1–7 and the Open Source Collection.

## Open Source Collection

- [find_hashtags](find_hashtags.py): Extract Unicode hashtag words, excluding URL anchors; not social metadata generation.
- [a10n](a10n.py): Build numeronym abbreviations such as internationalization -> i18n; not transliteration.
- [strip_ansi](strip_ansi.py): Remove complete ANSI escape sequences; not a terminal emulator or general sanitizer.
- [unwrap_text](unwrap_text.py): Join hard-wrapped lines while retaining paragraph breaks; not sentence segmentation.
- [human_readable_list](human_readable_list.py): Render a sequence using an Oxford comma and conjunction; not grammatical parallelism repair.
- [ellipsize](ellipsize.py): Bound preview text length with an ellipsis; not summarization.

Source: [boltons at d31d821d56c8f7756af9c30a864077f2e5855321](https://github.com/mahmoud/boltons/tree/d31d821d56c8f7756af9c30a864077f2e5855321), BSD-3-Clause. Full license credit and upstream commit appear in each module.

Run each module with: python3 skills/shaheen/NAME.py --test

Standard library only; offline deterministic tests. See BATCHES.md for novelty review and limitations.

### Round 2

- [humanize](humanize.py) — Render underscore-delimited field labels, removing a trailing _id; not prose simplification.
- [dasherize](dasherize.py) — Replace literal underscores with hyphens, preserving all other text; not URL slug generation.
- [levenshtein_distance](levenshtein_distance.py) — Count minimum character insertions, deletions and substitutions between two short strings.
- [hamming_distance](hamming_distance.py) — Count positional character mismatches plus unmatched trailing characters; not edit alignment.
- [soundex](soundex.py) — Build a four-character Soundex phonetic key; English-oriented and not transliteration.
- [match_rating_codex](match_rating_codex.py) — Build an alphabetic Match Rating phonetic code; distinct from Soundex and not semantic matching.

New sources: [inflection](https://github.com/jpvanhal/inflection) and [jellyfish](https://github.com/jamesturk/jellyfish), both MIT. Full notices and pinned upstream commits appear in every module; see [round 2 notes](BATCHES.md#round-2--2026-12-29) for novelty, tests and limitations. Each supports offline `--test`.
