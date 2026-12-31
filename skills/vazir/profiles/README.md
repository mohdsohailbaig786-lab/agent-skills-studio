# Vazir PROFILES v3

Har user ke naam ki apni local memory aur settings. Release v1.0.0 mein PROFILES **v3** hai; JSON file ka schema `version: 1` rehna module version se mukhtalif baat hai.

## Features

- `switch_user(naam)` naya profile banata ya purana kholta hai; `current_user()` intikhab se pehle `None` deta hai. `get_profile()` taza, alag deep copy deta hai.
- `save_profile(memory=..., settings=...)` dictionaries bachata hai; jo hissa na diya ho woh pehle jaisa rehta hai. Pehle user select karna lazmi hai.
- `update(naam, field, value)` izafi fields badalta hai; `name` aur `version` ki pehchan mehfooz rehti hai. `memory` aur `settings` dictionaries honi chahiye.
- `list()`, `add_tag(naam, tag)`, `find_by_tag(tag)` aur `search(query)` se profiles/tag/pasand dhoondein. Search case-insensitive hai; khaali query sab naam deti hai.
- **v3 ka muqabla aur jor:** `diff(left, right)` andar tak dictionary farq, path/kind/before/after deta hai; lists ko poora field samajhta hai. `merge(left, right, target)` mein takraar par right jeetta hai, dictionaries jurti hain aur top-level tags ka saaf majmua banta hai. Sources aur active user nahin badalte.
- **JSON aana jana:** `export_json(naam)` mukammal JSON matn deta hai. `import_json(text, naam=None, overwrite=False)` validated profile banata hai; naya naam diya ja sakta hai. Maujood destination ko badalne ke liye `overwrite=True` khud dena lazmi hai. Izafi fields bachti hain, tags saaf hote hain; NaN/Infinity aur ghalat schema reject hote hain.

## Istemaal

Repository root se Python mein:

```python
import os
os.environ["VAZIR_PROFILES_DIR"] = "/tmp/vazir-profiles-demo"
from skills.vazir.profiles import vazir_profiles as profiles

profiles.switch_user("demo-a")
profiles.save_profile(memory={"note": "salam"}, settings={"language": "roman-urdu"})
profiles.add_tag("demo-a", "demo")
text = profiles.export_json("demo-a")
profiles.import_json(text, naam="demo-b")
print(profiles.diff("demo-a", "demo-b"))
profiles.merge("demo-a", "demo-b", "demo-merged")
print(profiles.search("demo"))
```

Module ki CLI `--test` chalati hai; upar ke kaam Python API hain, in ke liye ghair-maujood CLI subcommands ka daawa nahin.

```sh
python3 skills/vazir/profiles/vazir_profiles.py --test
```

## Storage aur hudood

`VAZIR_PROFILES_DIR` se jagah chunein; default module ke andar `data/` hai. Private profiles Git mein commit na karein. Naam trim hota hai aur zyada se zyada 100 UTF-8 bytes; mustaqil file naming path traversal ko naam se folder banane nahin deti. JSON **plaintext** hai: encryption, login/authentication ya user-permission sandbox nahin. Trusted local folder aur aik writer rakhein.

Writes aarzi file se replace hote hain; kharab JSON ko khamoshi se reset nahin kiya jata. Invalid types/schema/name par exception aur existing import/merge target par `FileExistsError` mil sakta hai. Module offline stdlib-only hai; import khud profile nahin banata.

## BOSS ka gate

Push ke usi commit par [Skill selftests](../../../../.github/workflows/skill-selftests.yml) ka **poora** suite aur Vazir demo PASS hon. Component selftest akela release approval nahin. [Source](vazir_profiles.py) aur [tests](selftest_profiles.py) supported rawayye ki asal sanad hain.
