# DREAM v2 — din ke qadam aur agli dafa ki yaad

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
