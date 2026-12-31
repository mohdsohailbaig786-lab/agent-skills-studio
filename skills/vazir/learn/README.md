# Vazir LEARN v1 — auto-learn

Offline, Python stdlib-only, pattern-based yaad-dasht. Yeh AI/NER ya internet learner nahin. Sirf caller ka diya hua matn parhta hai; commands execute nahin karta. Doosre modules aur router ko nahin chhera gaya.

```python
from skills.vazir.learn.vazir_learn import note, recall
note("Mera naam: Ali Khan; jagah: Lahore; mulaqat 2027-01-05")
print(recall("naam"))
print(recall("Lahore"))
```

`note(text, path=None)` sirf naye facts ki list deta hai. Har fact `{"text": "Ali Khan", "tags": ["naam"]}` jaisa hai. Tags: `naam`, `jagah`, `tareekh`. `recall(topic="", path=None)` matching facts deta hai; khaali topic sab laata hai, na milay to `[]`. Case-insensitive substring matching, multiple words AND; name/place/city/date aliases bhi hain.

## Patterns aur hudood

- Labels: naam/name; jagah/place/city/shehar/location. Label ke baad `:`, `=`, `hai` ya `is`: `name is Sara`, `shehar: New Delhi`, `naam hai Ali aur jagah hai Lahore`.
- Values newline, comma, semicolon, sentence punctuation ya aglay labeled aur/and clause tak. Unlabeled naam/jagah ka andaza nahin lagaya jata.
- Tareekh: valid `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`; stored ISO date. Day-first hai, invalid calendar dates ignore hoti hain; natural-language dates nahin.
- Duplicate key tag + Unicode NFKC/casefold/normalized spaces hai. Same value doosre tag mein alag fact hai. Duplicate-only call file dobara nahin likhti.
- Contradictory facts overwrite nahin hote: yeh assertions hain, verified sach nahin. Full source text store nahin hota.

## JSON aur safety

Default `~/.vazir/learn.json`; optional explicit path se isolate karo. Versioned JSON mein tamam facts; missing store khaali hai, import par writes nahin. New writes atomic replacement se hoti hain. Kharab JSON/schema par error, overwrite nahin. Parent directories zaroorat par bante hain. Single-writer v1: simultaneous writers supported nahin; callers serialize karein. File plaintext hai, secrets na dein; apni private path rakhein. Runtime data Git mein commit na karein.

## CLI aur selftest

```sh
python skills/vazir/learn/vazir_learn.py --path /tmp/learn-demo.json note "name: Sara; city: Lahore; 2027-01-05"
python skills/vazir/learn/vazir_learn.py --path /tmp/learn-demo.json recall naam
python skills/vazir/learn/vazir_learn.py --test
python skills/vazir/learn/selftest.py --test
```

Dono test entry points saat offline tests chalate hain: extraction/recall, duplicate no-write, dates, empty/types, Unicode, corruption preservation aur cross-process CLI persistence. Temporary directories use hote hain; asal memory nahin badalti. Existing Actions har Python file ko `--test` ke saath discover karta hai; workflow edit ki zaroorat nahin.
