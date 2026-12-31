# DREAM v3 — din ke qadam aur agli dafa ki yaad

DREAM offline, stdlib-only aur snapshot ko sirf parhne wala module hai.
V1 ka summarize_day(tareekh), improve_notes(), CLI, UTC date filtering,
expiry/pinning, five-record limit aur append-only dream_log.md salamat hain.

## Naya input

Memory snapshot ke kisi bucket (misal modules) mein record is tarah ho sakta hai:

```json
{"module": "planner", "priority": "high", "steps": [{"action": "plan banao", "status": "done"}, "tests chalao"]}
```

Record ka _saved timestamp v1 ki tarah zaroori hai. Sirf maange gaye UTC din
ke records liye jate hain. Qadam usi record ke hain; alag module logs scan,
network calls ya task execution nahin hoti. Steps list mein strings ya objects
ho sakte hain; object ka summary, phir action, phir name liya jata hai.
Zyada se zyada teen qadam, total qadam count aur 160-character matn dikhte hain.
Baqi fields aur poora snapshot asal source mein salamat rehte hain.

## Aham pehle

importance ko priority par tarjeeh hai. Finite numeric value ya critical/urgent
(4), high (3), medium (2), low (1) liye jate hain. Ghair-maaruf value 0 hai.
Darja barabar ho to naya timestamp, phir category/key ki v1 tarteeb hai.
Ranking five-record limit se pehle hoti hai. Bina naye fields ke output v1 jaisa hai.

## Save aur recall

summarize_day("2026-12-31") apna section dream_log.md mein append karta hai.
recall_summary("2026-12-31") us din ka aakhri saved summary wapas deta hai,
chahe process dobara shuru hui ho; koi entry na ho to empty string milti hai.
Yeh read-only hai aur improve_notes ke sections ko summary nahin samajhta.
VAZIR_DREAM_MEMORY aur VAZIR_DREAM_LOG ke v1 environment overrides wahi hain.
Log plaintext hai; trusted private directory aur single writer rakhein.

## Selftests

```sh
python skills/vazir/dream/selftest.py --test
python skills/vazir/dream/vazir_dream.py --test
```

V2 ke khulasa, importance-before-truncation, fresh-process save/recall aur exact
purana-output cases ke saath tamam v1 tests bhi chalte hain. Import koi log nahin likhta.

## V3: tags, talash aur recurring khwab

`summarize_day("2026-12-31", tags=["Work", "اردو"])` tags ko isi append-only
section ki JSON line mein mehfooz karta hai. Tags optional hain; bina tags
return aur log ka purana format bilkul wahi hai. Tag string ya strings ki
list/tuple dein: whitespace saaf, casefold aur duplicates khatam hote hain.
Har tag 1–80 harf aur zyada se zyada 20 alag tags; ghalat input likhne se pehle
ValueError deta hai.

`search_dreams(keyword="plan", tag="WORK")` date, tags aur summary wale dicts
ki list deta hai. Keyword case-baghair substring hai (poore saved summary
mein); tag case-baghair poora tag hai. Dono dein to dono shartein milti hain.
Khaali query sab khulase deti hai. Har UTC din ka aakhri khulasa, tareekh
ke mutabiq, liya jata hai; sabaq nahin. Purane tag-less logs bhi parhe jate hain.

`recurring_dreams(min_count=2)` dream, dates aur count wale dicts deta hai.
Saved record ke dikhaye hue matn mein case, whitespace aur punctuation ka
farq nazarandaz hota hai; category/key alag ho sakte hain. Aik din ki baar
baar save ko aik occurrence samjha jata hai. Yeh exact normalized matching
hai, semantic/AI similarity nahin. Sirf saved five-record aur truncated matn
par kaam hota hai; asal mukhtalif lamba matn aik jaisa truncated ho sakta hai.
Search aur recurring read-only hain, missing log par empty list milti hai.

V3 selftests mein tags validation/case, keyword/tag search, mukhtalif din
recurring detection aur byte-barabar purana behavior shamil hain. Tamam
v1/v2 tests bhi salamat hain. Naye APIs Python se istemal hote hain; purani CLI
bagair tabdeeli chalti hai.


## v4: review calendar (read-only)

API: review_calendar(start, end, tag=None).
CLI: python skills/vazir/dream/vazir_dream.py --review-start 2024-02-28 --review-end 2024-03-01 --review-tag work

Inclusive ISO UTC dates, kam az kam 1 aur zyada se zyada 366 din. Latest saved
summary per day reuse hoti hai; tags existing casefold/exact normalization se
milte hain. Har din ka status saved, missing (koi saved summary nahin), ya
filtered (summary hai magar required tags nahin) hai. Counts alag hain;
filtered/missing summary field empty hota hai. Bina tag tamam saved days aate hain.
Missing log par sab din missing aur koi nayi file nahin banti.

Yeh search ya recurring ka duplicate nahin: bounded calendar mein ghair-hazir
din bhi explicit hain. Missing summary ka matlab failed task ya no activity
nahin. Sirf saved, pehle se truncated summaries ka view hai; raw memory,
tasks ya module logs scan nahin hote. Memory aur dream log kabhi nahin badalte.
CLI review ko --date/--improve ke saath mix karna error hai; dono range ends
zaroori hain. Purani saving CLI aur v1-v3 APIs salamat hain.

Naye selftests leap day, inclusive bounds, latest same-day summary, missing vs
filtered, normalized tags, invalid dates/ranges/tags, no-write aur CLI jaanchte hain.
Dono Python entry points --test se tamam purane aur naye tests chalate hain.

## v5: unsaved-date gap review (read-only)

`review_gaps(start, end, tag=None)` reports contiguous UTC date ranges with no
saved summary. It reuses `review_calendar` (inclusive 1..366-day range, latest
summary per day, normalized tags) and the existing Kohinoor `sequence_gaps`
helper; no second date-gap algorithm was added.

```sh
python skills/vazir/dream/vazir_dream.py --review-start 2024-02-27 --review-end 2024-03-03 --review-tag work --review-gaps
```

JSON contains chronological `gaps` with inclusive `start`, `end` and `days`,
`longest_gap` (zero if none), plus `saved_days`, `filtered_days`, `missing_days`
and normalized `tags`. A saved but tag-filtered day breaks a missing range;
it is not mislabeled as unsaved. Missing summaries do not establish inactivity,
failed tasks or incomplete work. Source data is the saved summary log only.

The CLI requires both range ends and rejects mixing review with saving
`--date`/`--improve`. Missing logs yield a full-range gap but are not created.
No log/memory writes, network calls or task execution occur. This API depends
on the repository helper at `skills/kohinoor/sequence_gaps.py`; keep that helper
when copying DREAM. Existing APIs and ordinary calendar output stay unchanged.

Both `--test` entry points cover leap days, boundary and multi-day gaps,
filtered-day separation, all-saved and absent logs, 366-day bound, invalid
ranges, CLI JSON and no-write behavior.
