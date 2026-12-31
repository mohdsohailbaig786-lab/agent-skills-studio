# MOOD v3

MOOD offline mood aur jawab ka andaaz sambhalta hai. `khush`, `busy`, `thaka` teen mood hain. `style()` sirf tone, length, pace aur instruction ka mashwara deta hai; khud jawab nahin likhta aur sleep nahin karta. Commands repo ki root se chalao.

## v3 mein naya kya hai

- `set_mood(mood, tags=None)` aur CLI `--tags` se log entry ke saath tags joro. Tags trim hote hain aur duplicates nikalte hain; khali ya newline/tab walay tags qabool nahin. Purani entries baghair tags bhi parhi jati hain.
- `stats(day=None)` aur CLI `--stats` se diye din tak tamam entries ke `total`, `counts`, `average`, `most_common_mood`, `streak` lo. Average ka saada paimana `thaka=1`, `busy=2`, `khush=3` hai, koi tibbi tashkhees nahin. Streak diye din par khatam musalsal logging wale din hain, aik hi mood ki muddat nahin.
- `export_text(day=None)` aur CLI `--export` se har entry aik JSON satr mein lo: `at`, `mood`, `tags`. Baghair din tamam log, `--day` ke saath sirf wahi din export hota hai. Command stdout par likhti hai; file bachane ke liye redirect karo.

## Pehle ke features

`current_mood()` maujooda mood deta hai; `style()` us ka andaaz, `suggestions()` chhote offline mashware deta hai. `timeline(day=None)` aik din ki entries ki nayi list deta hai; default aaj hai. `weekly_summary(day=None)` diye din tak saat din, dono sarhadain samait, records ginta hai, waqt ki muddat nahin. Barabar ginti mein khush, busy, thaka ki tartib faisla karti hai. Khali log mein stats ka average/most_common_mood aur khali haftay ka dominant_mood `None` hain; streak zero hai.

## CLI misaalein

```sh
# Alag demo file rakho taa ke asal log na badle
export MOOD_FILE="./mood-demo.json"
# Mood aur tags save karo; style JSON milta hai
python3 skills/vazir/mood/vazir_mood.py --set busy --tags kaam release
# Maujooda mood parho
python3 skills/vazir/mood/vazir_mood.py --current
# Baghair option maujooda style lo
python3 skills/vazir/mood/vazir_mood.py
# Aaj tak ke stats aur kisi khaas din tak ke stats
python3 skills/vazir/mood/vazir_mood.py --stats
python3 skills/vazir/mood/vazir_mood.py --stats --day 2026-12-31
# Poora log ya sirf aik din JSON-satron ki file mein bachao
python3 skills/vazir/mood/vazir_mood.py --export > mood-log.jsonl
python3 skills/vazir/mood/vazir_mood.py --export --day 2026-12-31 > mood-day.jsonl
# Offline selftest
python3 skills/vazir/mood/vazir_mood.py --test
```

`--tags` sirf `--set` ke saath; `--day` sirf `--stats` ya `--export` ke saath do. CLI par timeline, suggestions aur weekly_summary ke alag flags nahin; ye Python functions hain.

## Yaad aur ehtiyat

`MOOD_FILE` se rasta badlo; warna `~/.vazir/mood.json` hai. Import disk nahin badalta. File na ho to mood `khush` hai. JSON storage ka `version: 1` rehna MOOD v3 release ke khilaf nahin; purani file parhi jati hai aur purane mood ki tareekh ghari nahin jati. Writes temporary file aur atomic replace se hoti hain; aik waqt mein aik writer rakho. Kharab state par read error deta hai; naya valid set kharab state ko naye log se badal sakta hai. Log aur exports mein zaati tags ho sakte hain, unhein public repo mein commit na karo.

## Release gate

Push ke baad GitHub Actions ka **Skill selftests** workflow poore Python skill suite aur Vazir demo ke saath PASS hona chahiye. Sirf MOOD ka local selftest is gate ka badal nahin.
