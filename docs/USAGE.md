# Vazir DOCS v2 — Usage

## Pehle yeh samjhein
Sab commands repository root aur activated Python 3.12 venv se hain; [Install](INSTALL.md) pehle dekhein. Input/output, ghalti aur network ki had har hisse mein hai. Examples shell commands hain; python3 -c wali misaal Python API bulati hai, naya CLI subcommand nahin banati. Apni files ke paths lagayein; outputs Git mein na daalein.

vazir.py ke ROUTES mein abhi sirf language, knowledge, memory, planner, vision, voice hain. Talash, Kaan, Haath, CHOR ko un ke apne path se chalayein. Dimaag, connecter, plugin, CLI aur API ke apne entry points neeche hain. Source badle to --help/docstring dobara dekhein.

## language
Text analyze/romanize karta hai; translation ya yaqini language/sentiment judgement nahin. JSON stdout; ghalat arguments nonzero. Offline, stdlib.

```sh
python3 skills/vazir/vazir.py language '{"text":"Kal موسم kaisa hai?"}'
python3 skills/vazir/language/vazir_language.py romanize 'کھانا'
python3 skills/vazir/language/vazir_language.py sentences 'Salam! Kya haal hai?'
```

## knowledge
Local UTF-8 .txt/.md/.rst se lexical passages/jawab aur line citations nikalta hai; nayi maloomat invent nahin karta. Bad root error, no match par khaali hits. Offline, stdlib.

```sh
python3 skills/vazir/vazir.py knowledge '{"path":"docs","query":"Python","limit":3}'
python3 skills/vazir/knowledge/vazir_knowledge.py answer --text 'Refunds take 30 days.' --question 'Refunds?'
python3 skills/vazir/knowledge/vazir_knowledge.py folder docs search --query 'Python'
```

## memory
Local JSON save/recall/forget; encrypted nahin, ek writer rakhein. Path/category/key dein; save mein value bhi. JSON output; invalid category/data/I/O error ko check karein. Offline, stdlib. Neeche save jaan-boojh kar /tmp mein file likhta hai, dobarah run value badal sakta hai.

```sh
python3 skills/vazir/vazir.py memory '{"path":"/tmp/vazir-docs-memory.json","action":"save","category":"preferences","key":"language","value":"Roman Urdu"}'
python3 skills/vazir/vazir.py memory '{"path":"/tmp/vazir-docs-memory.json","action":"recall","category":"preferences","key":"language"}'
python3 skills/vazir/vazir.py memory '{"path":"/tmp/vazir-docs-memory.json","action":"forget","category":"preferences","key":"language"}'
```

## planner
Goal/structured tasks se ordered JSON plan banta hai; kuch execute nahin hota. Ek adhura goal clarification de sakta hai; invalid dependency graph ValueError/nonzero. Offline, stdlib.

```sh
python3 skills/vazir/vazir.py planner '{"goal":"Draft; Review; Publish"}'
python3 skills/vazir/vazir.py planner '{"goal":"Release","tasks":[{"id":"qa","title":"Test"},{"id":"ship","title":"Publish","depends_on":["qa"]}]}'
```

## vision
Local PNG/JPEG/single-frame TIFF OCR: JSON text, lines, boxes aur word confidence. Pillow, Tesseract 5, selected traineddata chahiye. 20 MiB/16 MP had; missing runtime/bad image par error, khaali OCR possible. Offline; handwriting/blur/layout heuristics hain.

```sh
python3 skills/vazir/vision/vazir_vision.py page.png --lang eng
python3 skills/vazir/vision/vazir_vision.py page.png --lang urd --no-cleanup
python3 skills/vazir/vazir.py vision '{"path":"page.png","lang":"eng"}'
```

## voice
Tokens ya nayi WAV file. Local Piper, phir eSpeak NG, phir tone fallback; --tones speech nahin. Input text aur naya output path dein; existing output/invalid text error. Offline, optional speech engines alag install hote hain. Integration voice ka path field aur standalone wav ka positional filename alag hain.

```sh
python3 skills/vazir/voice/vazir_voice.py tokens 'Hello dost'
python3 skills/vazir/voice/vazir_voice.py wav 'Salam dost' /tmp/vazir-salam.wav --voice ur
python3 skills/vazir/voice/vazir_voice.py wav 'Hello' /tmp/vazir-cues.wav --tones
```

## talash
Public HTTP(S) visible text ya Wikipedia search leads nikalta hai, automatic research judgement nahin. Explicit commands internet use karte hain; credentials/cookies nahin bhejte. fetch JSON mein ok/error dekhein, sirf process exit par bharosa na karein. --test offline mocked hai; local/private URL reject hote hain.

```sh
python3 skills/vazir/talash/vazir_talash.py fetch https://example.org
python3 skills/vazir/talash/vazir_talash.py wikipedia-search 'water cycle' --language en
python3 skills/vazir/talash/vazir_talash.py --test
```

## kaan
Local WAV se transcript JSON; mic recording nahin. Vosk aur matching local language model pehle rakhein. Mono signed-16-bit PCM, 8..48kHz, <=10 minute/64 MiB. Missing model/runtime aur malformed WAV par error; koi remote fallback nahin. Offline; accuracy model par hai.

```sh
python3 skills/vazir/kaan/vazir_kaan.py transcribe speech.wav --model /local/model-en --language en
python3 skills/vazir/kaan/vazir_kaan.py transcribe urdu.wav --model /local/model-ur --language ur
python3 skills/vazir/kaan/vazir_kaan.py --test
```

## haath
Trusted local regular files copy/rename/move; directories/symlinks/overwrite reject. Yeh Python API examples hain; pehle apni draft.txt banayein. Copy nayi file likhega, rename naam badlega. Output operation/source/destination dict; ValueError/OSError mumkin. Stdlib, offline; concurrent changes ke khilaf sandbox nahin.

```sh
python3 -c 'from skills.vazir.haath.vazir_haath import copy; print(copy("draft.txt", "backup.txt"))'
python3 -c 'from skills.vazir.haath.vazir_haath import rename; print(rename("draft.txt", "final.txt"))'
python3 skills/vazir/haath/vazir_haath.py --test
```

## chor
Apni ijazat wali video ka edit-pattern analyze/report; footage ya caption words copy karna nahin. ffmpeg/ffprobe local chahiye, <=20 MiB/16 MP/600s. JSON report; missing tool/bad input par stderr JSON aur exit 2. Dry run output video nahin likhta. Offline; cuts 5fps estimates hain.

```sh
python3 skills/vazir/chor/vazir_chor.py analyze own.mp4
python3 skills/vazir/chor/vazir_chor.py report reference.mp4 > /tmp/vazir-style.json
python3 skills/vazir/chor/vazir_chor.py apply own.mp4 /tmp/vazir-style.json /tmp/vazir-edit.mp4 --dry-run
```

## dimaag
Dimaag (v1–v5) sawal se skill suggest karta hai, chalata nahin. --decide offline hai; aam reply bhi default mein offline hai. OpenRouter sirf opt-in par use hota hai.

```sh
python3 skills/vazir/dimaag/vazir_dimaag.py --decide 'Kal ka plan bana do'
VAZIR_DIMAAG_ENABLED=0 python3 skills/vazir/dimaag/vazir_dimaag.py 'Photo check karo'
python3 skills/vazir/dimaag/vazir_dimaag.py --test
```

## connecter
Connecter (v1–v10) platform adapters deta hai. Neeche connection check default offline status deta hai; live check ke liye alag se ijazat, online mode aur platform token chahiye. --test mock use karta hai.

```sh
python3 skills/vazir/connecter/vazir_connecter.py
python3 -c 'import json; from skills.vazir.connecter.vazir_connecter import Connector; print(json.dumps(Connector("github").test_connection()))'
python3 skills/vazir/connecter/vazir_connecter.py --test
```

## core
Alag core folder/CLI nahin; yahan core se murad existing vazir.py dispatcher hai, koi background worker nahin. Module + JSON object input, JSON stdout, bad/unknown request nonzero. Chhe routes hi use karein. Offline, OCR prerequisites upar hain.

```sh
python3 skills/vazir/vazir.py --help
python3 skills/vazir/vazir.py --test
python3 skills/vazir/vazir.py language '{"text":"Salam"}'
```

## plugin
Plugin (v1–v4) local Python plugin install, list aur run karta hai. Pehli misaal mein apni trusted file ka path dein; us ka NAME `salam` aur `run(text)` hona chahiye. Plugin load hote hi Python code chal sakta hai; yeh sandbox nahin hai.

```sh
python3 skills/vazir/plugin/vazir_plugin.py install /path/to/salam.py
python3 skills/vazir/plugin/vazir_plugin.py list
python3 skills/vazir/plugin/vazir_plugin.py run salam 'Amina'
```

## cli
CLI (v1–v3) module aur command seedha leta hai aur JSON deta hai. Yeh offline hai aur khud se koi action nahin chunta. Ghalat command par exit 2 milta hai.

```sh
python3 skills/vazir/cli/vazir_cli.py language analyze kaise ho
python3 skills/vazir/cli/vazir_cli.py planner plan bana
python3 skills/vazir/cli/vazir_cli.py --test
```

## api
API (v1–v4) local HTTP server hai. Pehla command ek terminal mein chalayein, phir baqi doosre mein. /health se `ok` milta hai; /call installed module ka public function bulata hai aur JSON deta hai. Server trusted local callers ke liye hai.

```sh
PORT=8000 python3 skills/vazir/api/vazir_api.py
curl -fsS http://127.0.0.1:8000/health
curl -fsS -H 'Content-Type: application/json' -d '{"module":"language","command":"analyze","args":{"text":"kaise ho?"}}' http://127.0.0.1:8000/call
```

## Jaanch aur had
[SKILL_FORMAT](../SKILL_FORMAT.md) ki tarah purpose, input/output, failure aur network saaf rakhe gaye hain. Yeh manual usage guide hai; examples ko browser mein Python chala kar verify nahin kiya gaya. CI --test mocked engines ke saath hai, live OCR/speech/network proof nahin. [Examples](EXAMPLES.md) mein input/output wale flows hain. Source of truth: [integration](../skills/vazir/vazir.py) aur har upar diye module ka docstring/--help.
