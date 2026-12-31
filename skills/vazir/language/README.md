# Vazir LANGUAGE — v3 se v27 tak

Roman Urdu rehnumai, release v1.0.0 ki tayyari. `main` par maujooda language implementation **v27** hai; **v3** ka sentiment milestone is mein shamil hai. Release ka v1.0.0 aur module ke v-numbers alag cheezen hain.

## Naye versions aur features

- **v1–v2:** Hindi, Urdu aur Hinglish ka offline tajziya, Unicode/script counts, mahdood language hints, Roman spelling normalization, Urdu romanization aur heuristic intent (`sawal`, `command`, `statement`).
- **v3:** `detect_sentiment(text)`, `analyze(text)["sentiment"]` aur `sentiment` CLI; `positive`, `negative`, `neutral` labels. Whole-word Hinglish/Urdu votes istemal hote hain; yeh jazbaat ki yaqini pehchan nahin.
- **v4–v7:** Bounded negation, behtar opt-in romanization, confidence ke saath language hint aur weighted `sentiment_score(text)`; score -1 se 1 tak heuristic hai, probability nahin.
- **v8–v11:** `clean_text`, `redact`, `tone_check`, aur `fill_template`; cleaning lossy hai aur redaction mukammal anonymization ki guarantee nahin. Template ke missing naam par `KeyError`; ghalat fields par `ValueError`.
- **v12–v16:** Mahdood allowlists se typo correction, simplification, shortening, expansion aur extractive title. Yeh generative rewriting ya tarjuma nahin.
- **v17–v22:** `sentences`, `word_frequency`, `stem`, `ngrams`, `readability`, `tokenize`. N-grams ka n 1..5; stemming dictionary lemma nahin aur readability sirf satahi andaza hai.
- **v23–v27:** `normalize_spelling`, `formality`, `is_question`, `dedupe_sentences`, `detect_mixed_language`. Mili-juli zubaan ki pehchan chhoti Roman Urdu/English lexicon par mabni hai, aam language detector nahin.

## Chala kar dekhein

Repository root se:

```sh
python3 skills/vazir/language/vazir_language.py sentiment "achha!"
python3 skills/vazir/language/vazir_language.py is-question "Kya haal hai?"
python3 skills/vazir/language/vazir_language.py detect-mixed-language "aap hello"
python3 skills/vazir/vazir.py language '{"text":"Kal موسم kaisa hai?"}'
python3 skills/vazir/language/vazir_language.py --test
```

Direct Python API ke liye [source](vazir_language.py) ke function docstrings dekhein. `analyze` aur purani routing ki compatibility bachti hai; naye opt-in helpers har legacy output par khud nahin lagte. Empty input ka nateeja helper ke mutabiq khaali collection/string, neutral ya false ho sakta hai; ghalat types reject hote hain.

## Hudood aur release gate

Bunyadi module offline Python stdlib-only hai; network, paid API ya key nahin chahiye. Romanization lossy hai, tarjuma nahin. Intent, sentiment, lehja aur language cues lexical andazay hain. Caller ka private matn Git mein na rakhein.

Release gate: push ke usi commit par [poora Skill selftests suite](../../../../.github/workflows/skill-selftests.yml) aur Vazir demo PASS hon. Sirf is module ka PASS ya Markdown ki manual jaanch release gate nahin.
