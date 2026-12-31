# Planner v22 — qadam aur taraqqi

Yeh offline, Python stdlib-only planner hai. Naqsha banana kaam chalane ki ijazat nahin.

## Naya kya hai

- `plan_steps(goal, tasks=None)` har qadam ko `high`, `medium` ya `low` priority, `depends_on` aur `estimated_minutes` deta hai. Pehle tayyar qadam chunte hain; barabar priority par asal tarteeb rehti hai. Waqt na dein to `estimate()` ka mashwarati andaza milta hai.
- v22 mein `tags`, `pending`/`done`, `mark_step()`, `step_progress()`, `export_json()` aur `load_json()` hain. Tracking execution ya dependencies ko khud nahin badalti.
- `mark_step()` naya plan deta hai; nateeja dobara variable mein rakhein. `step_progress()` done, pending, total aur percent deta hai; khaali plan ka percent 0 hai. JSON export matn deta hai, file nahin likhta. Kharab JSON, duplicate keys, ghalat graph ya status qabool nahin.
- Purane `plan()` aur `PlannerQueue` ke numeric priority aur handoff interfaces alag aur barqarar hain. Queue mein assign/complete, deadlines, workload, progress aur overdue mashware hain. `run(worker)` opt-in parallel kaam chala sakta hai; default planning khud execution nahin karti.

## Terminal se misalein

Repository root se chalayein. Seedha module CLI sirf selftest ke liye hai; naye API ko Python se bulayein:

```sh
python3 skills/vazir/planner/vazir_planner.py --test
python3 - <<'PY'
from skills.vazir.planner.vazir_planner import plan_steps, mark_step, step_progress, export_json, load_json
p = plan_steps("Release", [
    {"id": "docs", "title": "Guide likho", "priority": "high", "tags": ["release"], "estimated_minutes": 10},
    {"id": "qa", "title": "Jaanch karo", "depends_on": ["docs"]},
])
p = mark_step(p, "docs", "done")
print(step_progress(p))
matn = export_json(p)
assert load_json(matn) == p
print(matn)
PY
```

Waqt deadline ka wada nahin. Status badalna test pass hone ka saboot nahin; ghalat IDs aur cycles par `ValueError` ko sambhalein.

## Release gate

Push ke baad GitHub Actions ka **Skill selftests** workflow poore suite ke saath PASS hona lazmi hai: har `skills/**/*.py --test` aur Vazir demo selftest. Sirf planner ka local test release gate nahin.
