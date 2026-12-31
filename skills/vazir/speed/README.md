# SPEED v1 (1.0.0) — raftaar

Python stdlib-only, offline timing aur profiling. Import par benchmark khud nahin chalta.

## Features aur hudood

- `time_it(kaam)` bina daleel synchronous callable ek baar chalata hai; `result` aur wall-clock `seconds` ka dict deta hai. Daleel ke liye lambda ya partial dein. Kaam ki exception dobara uthti hai, magar profile bachti hai.
- `slow(limit=10)` aakhri call ke hisson ko `self_seconds` ke mutabiq sust se tez deta hai. Pehli timing se pehle khaali list; limit musbat integer ho. `self_seconds` exclusive aur `cumulative_seconds` bachon samet hain.
- `benchmark(modules=None, root=None, timeout=45)` local Python modules ko alag process mein `--test` deta hai. Default root repository ka skills folder hai. Symlinks aur root ke bahar files mana hain.
- Waqt machine aur profiling overhead ke saath badalta hai; yeh performance guarantee nahin. Aakhri profile process-local hai, concurrent calls ke liye nahin. Sirf bharosemand functions/tests dein: yeh sandbox nahin aur unka I/O nahin rokta.

## Terminal se misalein

Repository root se:

```sh
python3 skills/vazir/speed/vazir_speed.py --test
python3 skills/vazir/speed/selftest_speed.py --test
python3 skills/vazir/speed/vazir_speed.py --benchmark
python3 - <<'PY'
from skills.vazir.speed.vazir_speed import time_it, slow
print(time_it(lambda: sum(range(1000))))
print(slow(5))
PY
```

Benchmark local skills chalata hai, is liye pehle un par bharosa karein. Timing ko correctness ka badal na banayein.

## Release gate

Push ke baad Actions ka **Skill selftests** workflow poore suite mein PASS hona chahiye: har `skills/**/*.py --test` aur Vazir demo. SPEED ka benchmark ya us ka apna selftest akela BOSS gate nahin.
