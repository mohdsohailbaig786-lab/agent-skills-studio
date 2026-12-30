# REPAIR v1 — note-only

`run_tests(module)` bharosemand local Python file ka `--test` subprocess mein chalata hai. Fail par isi repairs.md mein kya fail hua, mumkin wajah, aur kya badalna chahiye likhta hai. v1 khud target code nahin badalta.

```sh
python skills/vazir/repair/vazir_repair.py --test
python skills/vazir/repair/selftest.py --test
python skills/vazir/repair/vazir_repair.py skills/vazir/planner/vazir_planner.py
```

Module ka asal file path dein. API: `run_tests(module, notes_path=None, timeout=30)`; nateeja dict mein ok, returncode, stdout, stderr aur note_path milte hain. Pass par notes nahin badalte. CLI failure par exit 1 deta hai. Ghalat path ya notes likhne ki ghalti chupayi nahin jati. `--notes /path/repairs.md` se doosra note path diya ja sakta hai.

Subprocess shell=False aur current Python istemal karta hai; yeh sandbox nahin. Sirf bharosemand code chalayein: target code apne side effects kar sakta hai. Captured output mein secrets ho sakte hain; notes public push karne se pehle review karein. Wajah heuristic hai, yaqini root cause nahin. Single-writer notes rakhein.

Selftests temporary directory mein pass, fake failure, stdout/stderr, append, unchanged source, timeout aur invalid path jaanchte hain. Fake fail fixture runtime par banta aur mit jata hai; repo mein koi jaan-boojh kar failing Python file nahin. Existing Actions har Python file ko --test ke saath discover karta hai; workflow badalne ki zaroorat nahin. Planner v19/v20 ya koi sibling module nahin badla gaya.

## Repair notes

Abhi koi real failure record nahin. Neeche runtime failure notes append honge.
