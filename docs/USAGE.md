# Vazir — Roman Urdu usage guide

## Shuru karne se pehle

Repository root se Python 3.12 virtual environment mein commands chalayein; [Install](INSTALL.md) aur [Examples](EXAMPLES.md) bhi dekhein. Yeh guide CORE v9 aur tamam 33 component folders ko cover karti hai, khas taur par KHAZANA v4 aur DREAM v3. Component version aur release version alag hain.

Bunyadi tools aur selftests offline hain. Pehli clone, optional packages/models aur online commands ko internet chahiye. OCR ke liye Pillow/Tesseract aur language data, transcription ke liye Vosk/model, speech ke liye local Piper/eSpeak, video ke liye ffmpeg/ffprobe lag sakte hain. Mocked selftest live engine ki tayyari ka saboot nahin.

Shell examples POSIX shell ke liye hain. Apni input files pehle tayyar karein; /tmp ke naam sirf misaal hain, har dafa naya output naam dein. File badalne, server chalane ya command execute karne wali misaal ko samajh kar chalayein. Private runtime data Git mein commit na karein. Local Python plugins aur subprocess sandbox nahin hain. Python API ko terminal se bulane ke liye python3 -c ya heredoc diya gaya hai; yeh naye CLI flags nahin hain.

## core — routing aur sehat

CORE v9 skills/vazir/vazir.py hai, alag core folder nahin. Purane chhe ROUTES (language, knowledge, memory, planner, vision, voice) ke saath explicit COMMANDS allowlist bhi hai; har module ko andha-dhund callable na samjhein. Module + JSON object se JSON milta hai; version ek text line hai. Unknown/disabled module, ghalat input ya component failure par nonzero aur Roman Urdu error dekhein.

```sh
python3 skills/vazir/vazir.py version
python3 skills/vazir/vazir.py health
python3 skills/vazir/vazir.py stats
python3 skills/vazir/vazir.py language '{"text":"Salam dost"}'
python3 skills/vazir/vazir.py --test
```

health ka loaded/loadable hona OCR/model/server ready hone ka dawa nahin. stats isi process ke counts hain, mustaqil total nahin. VAZIR_CORE_DISABLED=name,name ya VAZIR_CORE_<NAME>_ENABLED=off se routing band hoti hai. VAZIR_CORE_LOG metadata JSONL ka path (default ~/.vazir/core.log), VAZIR_CORE_LOG_LINES retention (default 200, max 10000) hai. Args/results/secrets log nahin hote. Import khud engine, server ya plugin nahin chalata; koi automatic retry nahin.

## language — matn aur zubaan

Offline matn analysis aur romanization; romanization tarjuma nahin, sentiment/zubaan ka andaza yaqini faisla nahin. Matn input aur JSON output; ghalat arguments par nonzero.

```sh
python3 skills/vazir/vazir.py language '{"text":"Kal mausam kaisa hai?"}'
python3 skills/vazir/language/vazir_language.py sentences 'Salam! Kya haal hai?'
```

## knowledge — local hawale

Local UTF-8 .txt/.md/.rst se lexical passages aur source-line hawale. Koi jawab invent nahin hota; no match par khaali hits, ghalat root par error. Offline.

```sh
python3 skills/vazir/vazir.py knowledge '{"path":"docs","query":"Python","limit":3}'
python3 skills/vazir/knowledge/vazir_knowledge.py answer --text 'Refunds take 30 days.' --question 'Refunds?'
```

## memory — local yaad-dasht v24

JSON save/recall/forget; encrypted vault nahin. Trusted private path aur aik writer rakhein. Category/key yaad ki pehchan hain; invalid category, corrupt JSON ya I/O error ko handle karein. Save likhta hai, recall parhta hai, forget mitata hai.

```sh
python3 skills/vazir/vazir.py memory '{"path":"/tmp/vazir-memory.json","action":"save","category":"preferences","key":"language","value":"Roman Urdu"}'
python3 skills/vazir/vazir.py memory '{"path":"/tmp/vazir-memory.json","action":"recall","category":"preferences","key":"language"}'
python3 skills/vazir/vazir.py memory '{"path":"/tmp/vazir-memory.json","action":"forget","category":"preferences","key":"language"}'
```

Advanced Python API mein date-range between, edit, tags, importance, backup aur diary hain. backup complete plaintext snapshot hai; diary restorable backup nahin. v24 link((category,key), (category,key), rishta) ke rishtay <store>.graph.json mein hain; backup/export/import mein graph shamil nahin, dono files alag mehfooz rakhein.

## planner — qadam-war plan

Goal se ordered JSON plan; khud publish ya execute nahin karta. Adhura goal clarification de sakta hai; invalid dependencies error hain. Offline.

```sh
python3 skills/vazir/vazir.py planner '{"goal":"Draft; Review; Publish"}'
```

## vision — local OCR

PNG/JPEG/single-frame TIFF se text, layout aur confidence JSON. Pillow, Tesseract 5 aur selected traineddata chahiye; 20 MiB/16 MP had. Missing engine/bad image error; blur/handwriting ki accuracy guaranteed nahin.

```sh
python3 skills/vazir/vision/vazir_vision.py page.png --lang eng
python3 skills/vazir/vazir.py vision '{"path":"page.png","lang":"eng"}'
```

## voice — tokens aur awaaz

Local Piper, phir eSpeak NG, phir tones fallback. --tones boli hui speech nahin. Naya WAV path dein; existing output ya ghalat text error. Optional speech engine alag install hota hai.

```sh
python3 skills/vazir/voice/vazir_voice.py tokens 'Hello dost'
python3 skills/vazir/voice/vazir_voice.py wav 'Salam dost' /tmp/vazir-salam.wav --voice ur
python3 skills/vazir/voice/vazir_voice.py wav 'Hello' /tmp/vazir-cues.wav --tones
```

## talash — public web leads

Explicit fetch/search internet use karta hai. Public visible text/search leads tasdeeq-shuda final research nahin. Local/private URLs reject hote hain; JSON ok/error bhi dekhein, sirf exit status nahin. --test mocked offline hai.

```sh
python3 skills/vazir/talash/vazir_talash.py fetch https://example.org
python3 skills/vazir/talash/vazir_talash.py wikipedia-search 'water cycle' --language en
```

## kaan — local transcript

Local WAV, Vosk aur matching local model dein; mic recording ya remote fallback nahin. Mono signed PCM16, 8..48 kHz, 10 minute/64 MiB tak. JSON transcript; missing model/runtime ya bad WAV error.

```sh
python3 skills/vazir/kaan/vazir_kaan.py transcribe speech.wav --model /local/model-en --language en
```

## haath — file kaam

Trusted regular files par copy/rename/move aur archive helpers; overwrite/symlinks ki pabandiyan source ke mutabiq hain. Yeh offline Python API call nayi backup file likhegi; draft.txt pehle maujood ho. Concurrent filesystem changes ke khilaf sandbox nahin.

```sh
python3 -c 'from skills.vazir.haath.vazir_haath import copy; print(copy("draft.txt", "backup.txt"))'
python3 skills/vazir/haath/vazir_haath.py --test
```

## chor — apni video ka style

Sirf ijazat wali clips ka measured edit-pattern; footage/caption chori nahin. Local ffmpeg/ffprobe, 20 MiB/16 MP/600s tak. JSON report; bad input/missing tools error. Dry-run video nahin likhta, cuts estimates hain.

```sh
python3 skills/vazir/chor/vazir_chor.py analyze own.mp4
python3 skills/vazir/chor/vazir_chor.py report reference.mp4 > /tmp/vazir-style.json
python3 skills/vazir/chor/vazir_chor.py apply own.mp4 /tmp/vazir-style.json /tmp/vazir-edit.mp4 --dry-run
```

## dimaag — mashwara, execution nahin

Offline skill suggestion; default reply bhi offline, OpenRouter sirf opt-in hai. Mashwara owner ki ijazat ka badal nahin.

```sh
python3 skills/vazir/dimaag/vazir_dimaag.py --decide 'Kal ka plan bana do'
VAZIR_DIMAAG_ENABLED=0 python3 skills/vazir/dimaag/vazir_dimaag.py 'Photo check karo'
```

## connecter — ikhtiyari services

Platform adapters aur owner GitHub status. Default offline hai; live services ko explicit online mode, zaroorat par token aur action ki ijazat chahiye. Test mocked hai; offline connection result ko live authentication na samjhein.

```sh
python3 -c 'import json; from skills.vazir.connecter.vazir_connecter import Connector; print(json.dumps(Connector("github").test_connection()))'
python3 skills/vazir/connecter/vazir_connecter.py --test
```

## plugin — trusted local extensions

Install/list/run local Python code ko load karte hain; import par bhi plugin code chal sakta hai. Sirf apna trusted salam.py dein jis ka NAME salam aur run(text) ho. Sandbox nahin.

```sh
python3 skills/vazir/plugin/vazir_plugin.py install /path/to/salam.py
python3 skills/vazir/plugin/vazir_plugin.py list
python3 skills/vazir/plugin/vazir_plugin.py run salam 'Amina'
```

## cli — terminal interface

Explicit module/command aur JSON nateeja; khud action nahin chunta. Invalid command exit 2. History mein private matn dene se pehle retention/clear ki source rehnumai dekhein.

```sh
python3 skills/vazir/cli/vazir_cli.py language analyze kaise ho
python3 skills/vazir/cli/vazir_cli.py planner plan bana
```

## api — local HTTP

Pehla command ek terminal mein server chalata hai, curl doosre mein. Trusted local callers tak mehdood rakhein; public internet par expose na karein. /call module function se JSON deta hai; ghalat request/error response dekhein.

```sh
PORT=8000 python3 skills/vazir/api/vazir_api.py
curl -fsS http://127.0.0.1:8000/health
curl -fsS -H 'Content-Type: application/json' -d '{"module":"language","command":"analyze","args":{"text":"kaise ho?"}}' http://127.0.0.1:8000/call
```

## khazana — ZIP inventory v4

Offline files ke ZIP aur plaintext JSON index. 1..1000 explicit regular files; directories, symlinks, overwrite mana. Parent directory pehle ho. Index historical inventory hai, list/find live integrity nahin jaanchte. Private single-writer path rakhein. Neeche notes.txt apni file hai aur har destination naya ho.

```sh
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json archive /tmp/notes.zip notes.txt
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json list
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json find notes.txt
python3 skills/vazir/khazana/vazir_khazana.py restore /tmp/notes.zip notes.txt /tmp/recovered.txt
python3 skills/vazir/khazana/vazir_khazana.py integrity /tmp/notes.zip
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json missing
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json verify /tmp/notes.zip
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json duplicates
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json backup /tmp/notes.zip /tmp/notes-copy.zip
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json stats
```

archive JSON mein source/member/size/SHA-256 aate hain. restore ek basename member nayi file mein nikale, index na badle. integrity CRC/format hai, authenticity nahin. verify indexed member-set, size aur hash milata hai; mismatch par ok false aur exit 1. duplicates historical hash groups hain, live verification nahin. Purane be-hash records verify fail aur duplicates skip karte hain.

v4 backup verified indexed ZIP ki byte-for-byte nayi copy aur index record banata hai; failed index-write par nayi copy rollback hoti hai. stats indexed archives/files/uncompressed total_size, maujood ZIP disk archive_bytes aur missing_archives deta hai; backup copies dobara count hoti hain, deduplication nahin.

```sh
# Sirf jaanch aur apni manzoori ke BAAD baseline dobara banayein:
python3 skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json rebuild
```

rebuild ka alias index-rebuild hai. Yeh sirf indexed ZIPs parhta hai, disk par naye ZIP nahin dhoondhta. Tamam reads sahi hon to aik atomic index write; missing/corrupt ZIP par purana index salamat. Rebuild maujooda bytes ko naya baseline maanta hai: pehle verify dekhein, be-irada tampering evidence reset na karein. SHA-256 signed/authenticated manifest nahin; ZIP aur index dono badlein to authenticity guarantee nahin. JSON stdout, error stderr/nonzero. Untrusted ZIP ke liye resource sandbox nahin.

## dream — din ka khulasa v3

Offline memory snapshot sirf parhta, apna append-only plaintext dream log likhta hai. VAZIR_DREAM_MEMORY (default ~/.vazir/memory.json) aur VAZIR_DREAM_LOG se private paths dein. _saved timestamp ka UTC din use hota hai; valid snapshot pehle maujood ho. Aik writer rakhein.

```sh
VAZIR_DREAM_MEMORY=/tmp/vazir-memory.json VAZIR_DREAM_LOG=/tmp/dream_log.md python3 skills/vazir/dream/vazir_dream.py --date 2026-12-31
VAZIR_DREAM_MEMORY=/tmp/vazir-memory.json VAZIR_DREAM_LOG=/tmp/dream_log.md python3 skills/vazir/dream/vazir_dream.py --improve
```

Khulase mein zyada se zyada paanch records, importance/priority se pehle ranking, har record ke teen tak qadam aur truncated matn. Koi task execute nahin hota; improve_notes bhi asal memory nahin badalta. v3 tags/search/recurring Python APIs hain, naye CLI flags nahin. Terminal se:

```sh
VAZIR_DREAM_MEMORY=/tmp/vazir-memory.json VAZIR_DREAM_LOG=/tmp/dream_log.md python3 - <<'PY'
from skills.vazir.dream import vazir_dream as dream
print(dream.summarize_day("2026-12-31", tags=["Work", "release"]))
print(dream.recall_summary("2026-12-31"))
print(dream.search_dreams(keyword="plan", tag="work"))
print(dream.recurring_dreams(min_count=2))
PY
```

Tags saaf/casefold/deduplicate hote hain: har tag 1..80 harf, 20 tak alag tags; invalid par write se pehle ValueError. Search keyword substring aur exact normalized tag dono milata hai; har UTC din ka aakhri saved summary leta hai. Recurring normalized text ko alag dinon mein ginta hai, AI/semantic similarity nahin; truncation do alag matn mila sakti hai. Missing log par search/recurring [] aur recall empty string. Bina tags purana format aur v1/v2 compatibility barqarar.

## learn — labeled facts

Offline pattern-based naam/jagah/tareekh; NER ya internet learning nahin. Plaintext JSON, single writer; default ~/.vazir/learn.json. Duplicate facts dobara nahin likhte, contradictory assertions overwrite nahin hotin; corrupt store error hai.

```sh
python3 skills/vazir/learn/vazir_learn.py --path /tmp/learn-demo.json note 'name: Sara; city: Lahore; 2027-01-05'
python3 skills/vazir/learn/vazir_learn.py --path /tmp/learn-demo.json recall naam
```

## profiles — alag users v3

Har naam ki memory/settings aur tags, diff/merge/export/import. Local plaintext, login ya permission sandbox nahin; private VAZIR_PROFILES_DIR aur aik writer. v3 merge mein conflict par right jeetta hai; import ka overwrite explicit hai. Terminal se Python API (alag profile CLI commands ka dawa nahin):

```sh
VAZIR_PROFILES_DIR=/tmp/vazir-profiles-demo python3 - <<'PY'
from skills.vazir.profiles import vazir_profiles as profiles
profiles.switch_user("demo")
profiles.save_profile(memory={"language": "Roman Urdu"}, settings={})
print(profiles.current_user())
print(profiles.get_profile())
PY
python3 skills/vazir/profiles/vazir_profiles.py --test
```

## mood — jawab ka andaaz v3

Offline khush/busy/thaka ka style mashwara; khud jawab nahin likhta ya sleep nahin karta. MOOD_FILE ka plaintext JSON, aik writer; invalid mood/input error.

```sh
MOOD_FILE=/tmp/vazir-mood.json python3 skills/vazir/mood/vazir_mood.py --set busy --tags work
MOOD_FILE=/tmp/vazir-mood.json python3 skills/vazir/mood/vazir_mood.py --current
MOOD_FILE=/tmp/vazir-mood.json python3 skills/vazir/mood/vazir_mood.py --stats
MOOD_FILE=/tmp/vazir-mood.json python3 skills/vazir/mood/vazir_mood.py --export
```

## rang — palette aur gradient v4

Offline hex/RGB, harmony, presets aur CSS variables JSON. Presets sunset/ocean/forest/aurora; steps 2..4096. preset ke saath base/end na dein. Contrast simulation andazati hai, poora accessibility audit nahin. Invalid input exit 2.

```sh
python3 skills/vazir/rang/vazir_rang.py --data '{"base":"#369","scheme":"triadic"}'
python3 skills/vazir/rang/vazir_rang.py --data '{"preset":"ocean","steps":5,"export_css":true,"css_prefix":"brand"}'
```

## dhun — local music v4

Offline PCM16 WAV; A-G/sargam, chords, rests, sections, stereo aur fades. Sargam fixed C-major mapping hai, raag/asli instrument engine nahin. Tempo 30..300, 1..64 expanded notes, 120 second tak. Existing output reject; I/O failure par partial nayi file reh sakti hai.

```sh
python3 skills/vazir/dhun/vazir_dhun.py 'sa re ga ma pa dha ni sa5' /tmp/vazir-dhun.wav --tempo 120 --fade-in 0.1 --fade-out 0.2 --fade-scope song
```

## khabar — RSS/Atom v2

Online refresh se feed/cache, phir offline reading; headlines ko asal article ki tasdeeq na samjhein. Apna valid RSS/Atom URL lagayein: example.org/rss sirf placeholder hai. Missing offline cache kamyabi nahin.

```sh
python3 skills/vazir/khabar/vazir_khabar.py https://example.org/rss --cache-dir /tmp/khabar --refresh --limit 5
python3 skills/vazir/khabar/vazir_khabar.py https://example.org/rss --cache-dir /tmp/khabar --offline --keyword science --limit 5
```

## scheduler — waqt par trusted commands v2

Offline local queue; add ke baad run-due ya watch chalana zaroori hai, OS service khud nahin banti. Command asal subprocess hai, sandbox nahin. Failed/missing/timeout result dekhein. Python API mein daily/weekday repeat aur priority hain; CLI ko naye repeat flags na dein. Repeat fixed UTC offset hai, DST calendar nahin; missed backlog aik execution mein jama hota hai.

```sh
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json add '2027-01-01T09:00:00+05:30' python3 /absolute/job.py
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json list
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json next-due
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json run-due
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json cancel 1
```

/absolute/job.py ko apne trusted script se badlein. cancel pending series rokta hai; future task run-due mein foran nahin chalta. watch musalsal polling hai, Ctrl-C se rokein.

## watch — files ki tabdeeli v3

Local baseline, check, event history aur CSV export. Register karna background daemon nahin; check dobara chalayein. --on-change trusted program chala sakta hai, is liye ghair-zaroori hook na dein. Apna existing folder aur private state path dein.

```sh
python3 skills/vazir/watch/vazir_watch.py --state /tmp/vazir-watch.json watch docs --pattern '*.md'
python3 skills/vazir/watch/vazir_watch.py --state /tmp/vazir-watch.json check
python3 skills/vazir/watch/vazir_watch.py --state /tmp/vazir-watch.json history --limit 10
python3 skills/vazir/watch/vazir_watch.py --state /tmp/vazir-watch.json export
```

## remote — folder queue worker

Yeh local shared-folder queue hai, public remote login service nahin. Trusted root mein commands/<unique-id>.json ka argv/timeout job atomic rename se jama hota hai; --once/--watch usay asal subprocess mein chalata hai. Untrusted logon ko queue write access na dein. Results mein returncode/stdout/stderr/state dekhein. Crash ka running claim khud clear nahin hota; pehle side effects jaanchein, job andha-dhund repeat na karein.

```sh
python3 skills/vazir/remote/vazir_remote.py --root /tmp/vazir-queue --status
python3 skills/vazir/remote/vazir_remote.py --root /tmp/vazir-queue --once
```

## repair — note-only tashkhees

Trusted module ka --test subprocess chalata aur failure par mumkin wajah/next-step notes likhta hai; code khud repair nahin karta. Ghair-motabar test code sandbox nahin. Notes ko /tmp mein rakhein taake repo na badle; failure par nonzero aur captured output dekhein.

```sh
python3 skills/vazir/repair/vazir_repair.py skills/vazir/vazir.py --notes /tmp/vazir-repairs.md
```

## skillwriter — naya skill dhaancha

Offline basic template, asal feature khud likhna hai. Naam valid Python identifier, nonempty kaam, existing directory; purani file overwrite nahin. validate sirf AST syntax hai, safety/correctness proof nahin. Is misaal ka naya salam.py sirf /tmp mein banta hai:

```sh
python3 -c 'from skills.vazir.skillwriter.vazir_skillwriter import create, validate; p=create("salam", "Diya hua matn wapas karo", directory="/tmp"); print(p, validate(p))'
python3 skills/vazir/skillwriter/vazir_skillwriter.py --test
```

## undo — LIFO snapshots

Offline text/JSON backup; snapshot ka naam asal file path hai. undo sab se naya snapshot restore karke us snapshot ko hata deta hai. Aik writer aur trusted storage; yeh har file ki version-control service nahin. draft.txt pehle apni file banayein. Neeche snapshot storage ko repo se bahar rakha hai:

```sh
python3 - <<'PY'
from skills.vazir.undo import vazir_undo as undo
undo.SNAPSHOTS_DIR = "/tmp/vazir-snapshots"
print(undo.snapshot("draft.txt"))
print(undo.list_snapshots())
# Sirf jab asal file ko pichli halat mein lana ho:
# print(undo.undo())
PY
python3 skills/vazir/undo/vazir_undo.py --test
```

## vault — local secrets

VAULT ka Python API save(naam, secret, password), read(naam, password), list() hai; CLI jaan-boojh kar sirf --test deta hai taake password argv/history mein na aaye. VAZIR_VAULT_DIR default ~/.vazir/vault se private location chunta hai. Naam 1..64 ASCII letters/digits/underscore/dash; naam aur size hidden nahin. Audited password manager ka badal nahin; mazboot password, OS account aur backups ki hifazat zaroori. Secrets ko shell literals ya guide mein na daalein.

```sh
python3 skills/vazir/vault/vazir_vault.py --test
```

## soch — qadam ka log v2

Offline step/history ka explicit local log; yeh khud soch kar action execute nahin karta. Log mein private matn na daalein; SOCH_LOG_FILE se repo ke bahar path dein.

```sh
SOCH_LOG_FILE=/tmp/vazir-soch.jsonl python3 skills/vazir/soch/vazir_soch.py tayyar 'Kaam shuru'
SOCH_LOG_FILE=/tmp/vazir-soch.jsonl python3 skills/vazir/soch/vazir_soch.py --history
```

## speed — waqt aur benchmark

Offline timing/slow-call tools aur benchmark; aik machine ka waqt universal performance guarantee nahin. --benchmark local measurements deta hai, selftest ka badal nahin.

```sh
python3 skills/vazir/speed/vazir_speed.py --benchmark
python3 skills/vazir/speed/vazir_speed.py --test
```

## shatranj — local chess v3

Offline board par moves, SAN history aur suggestion. Legal move format follow karein; suggestion perfect chess/engine-strength ka dawa nahin. Baghair arguments interactive session, neeche explicit moves:

```sh
python3 skills/vazir/shatranj/vazir_shatranj.py 'e2 e4' 'e7 e5' 'san-history' 'suggest'
```

## Docs aur community ka istemal

[Install](INSTALL.md) environment, yeh Usage commands, aur [Examples](EXAMPLES.md) mukammal flows ke liye hain. [TEAM](../TEAM.md) zimmedari/version register, [ROADMAP](../ROADMAP.md) milestones, [CONTRIBUTING](../CONTRIBUTING.md) contribution aur [SKILL_FORMAT](../SKILL_FORMAT.md) quality usool deta hai. Yeh documentation hisse executable modules nahin; in ke liye farzi CLI nahin banaya gaya. Har component ki README/source docstring supported interface ki tafseel hai.

## Selftests aur BOSS ka release gate

Har component ka --test usi component ki offline jaanch hai; upar ki operational misaalein selftest ka hissa samajh kar na chalayein. Khas release checks:

```sh
python3 skills/vazir/khazana/vazir_khazana.py --test
python3 skills/vazir/dream/vazir_dream.py --test
python3 skills/vazir/vazir.py --test
```

Asal gate: push ke USI commit SHA par GitHub Actions ka [Skill selftests](../.github/workflows/skill-selftests.yml) poora workflow PASS ho. Har skills/**/*.py --test discover hota hai aur Vazir demo selftest bhi chalta hai. Sirf KHAZANA/DREAM ka green test, purana green run, ya manual Markdown review kaafi nahin. Actions mein branch main aur naya commit SHA milayein; offline-tests job, tamam per-file results aur demo ka nateeja dekhein. Pending/cancelled/failed ko PASS na likhein.

Failure ho to job ki failing file/step aur output report karein; sirf docs/USAGE.md ki ijazat ho to code ya workflow badal kar gate bypass na karein. Component tests mocked engines use kar sakte hain: PASS live OCR, speech, online credentials ya tamam hardware integration ki guarantee nahin. Guide ki shell misaalon ka manual source review, executable full-suite PASS se alag evidence hai.
