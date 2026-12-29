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
