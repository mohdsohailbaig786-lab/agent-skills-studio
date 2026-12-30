# Vazir DOCS v3 — Poore examples

## Istemal ka tareeqa
Repository root se Python 3.12 venv activate karein; [Install](INSTALL.md) aur [Usage](USAGE.md) prerequisites batate hain. Yeh copy/run karne ke liye mukammal flows hain. Neeche output source contract/selftests se expected misaal hai, is docs session mein local Python/OCR/audio chala kar capture ki hui log nahin. Jahan output ka sirf hissa dikhaya hai, command khud wahi hissa print karti hai. OCR asli engine/model ke mutabiq badalta hai; kisi invented confidence ya live transcript ko verified result nahin kaha gaya.

## 1. Ek text analyze karna
**Input:** Salam dost! Humein tokens aur script letter counts dekhne hain. Offline stdlib; romanization translation nahin, doosri heuristic fields ko certainty na samjhein.

```sh
python3 - <<'PY'
import json
from skills.vazir.vazir import run
result = run('language', text='Salam dost!')
print(json.dumps({k: result[k] for k in ('tokens', 'scripts')}, ensure_ascii=False))
PY
```

**Expected output (sirf do fields):**

```json
{"tokens": ["salam", "dost"], "scripts": {"latin": 9}}
```

Poora JSON chahiye to python3 skills/vazir/vazir.py language '{"text":"Salam dost!"}' chalayein. Non-string/adhura request error hai. Reference: [analyze aur tokens](../skills/vazir/language/vazir_language.py).

## 2. Ek yaad save aur recall karna
**Input:** preferences category mein language = Roman Urdu. Temporary directory sirf example ke liye hai; block khatam hone par file saaf hoti hai. Permanent yaad ke liye apni private directory ka path dein. Unencrypted JSON; single writer; secrets store na karein.

```sh
python3 - <<'PY'
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from skills.vazir.vazir import run
with TemporaryDirectory() as directory:
    fields = dict(path=str(Path(directory) / 'memory.json'),
                  category='preferences', key='language')
    run('memory', action='save', value='Roman Urdu', **fields)
    print(json.dumps({'recalled': run('memory', action='recall', **fields)},
                     ensure_ascii=False))
PY
```

**Expected output:**

```json
{"recalled": "Roman Urdu"}
```

Save ka apna return yahan print nahin hua. Permission/JSON/category error par traceback/nonzero ko handle karein; khaali result ko apni taraf se yaad na banayein. Reference: [memory](../skills/vazir/memory/vazir_memory.py), [integration memory test](../skills/vazir/vazir.py).

## 3. Ek plan banana
**Input:** Draft; Review; Publish. Semicolon steps input order mein dependency chain banate hain. Offline; planner khud draft/publish nahin karta.

```sh
python3 skills/vazir/vazir.py planner '{"goal":"Draft; Review; Publish"}'
```

**Expected output (formatting ki spaces badal sakti hain):**

```json
{"goal":"Draft; Review; Publish","tasks":[{"id":"step-1","title":"Draft","priority":0,"depends_on":[]},{"id":"step-2","title":"Review","priority":0,"depends_on":["step-1"]},{"id":"step-3","title":"Publish","priority":0,"depends_on":["step-2"]}],"questions":[]}
```

Sirf ek undivided goal ho to clarification questions aa sakte hain; cycle/missing dependency error hai, execution permission nahin. Reference: [plan](../skills/vazir/planner/vazir_planner.py).

## 4. Ek photo/image se OCR
**Input:** apni saaf photo page.png, jis par HELLO WORLD likha ho. Pillow, Tesseract 5 aur eng traineddata pehle chahiye. Agar abhi photo nahin hai to yeh synthetic sample image banayein (yeh camera-photo quality test nahin):

```sh
python3 - <<'PY'
from PIL import Image, ImageDraw
image = Image.new('RGB', (150, 45), 'white')
ImageDraw.Draw(image).text((15, 15), 'HELLO WORLD', fill='black')
image.resize((600, 180)).save('/tmp/vazir-ocr-sample.png')
PY
python3 skills/vazir/vision/vazir_vision.py /tmp/vazir-ocr-sample.png --lang eng > /tmp/vazir-ocr-result.json
python3 - <<'PY'
import json
from pathlib import Path
result = json.loads(Path('/tmp/vazir-ocr-result.json').read_text(encoding='utf-8'))
print(json.dumps({'text': result['text'].strip()}, ensure_ascii=False))
PY
```

Apni photo ke liye OCR command mein /tmp/vazir-ocr-sample.png ki jagah page.png dein. Upar ke sample/result paths sirf disposable example files hain; yeh setup un naamon ko dobara likh sakta hai, is liye pehle yaqeen karein ke un mein zaroori data nahin.

**Mumkin expected output, guaranteed exact OCR nahin:**

```json
{"text": "HELLO WORLD"}
```

Asal full result JSON mein lines/word boxes/confidence, warnings aur layout hote hain. Blank/blurred photo par text khaali ya ghalat ho sakta hai; insani nazar se compare karein. Missing Tesseract/Pillow/lang ya oversized input error hai; error ke baad purani result file ko naya output na samjhein. Boxes prepared/cropped image ke coordinates hain. Reference: [vision](../skills/vazir/vision/vazir_vision.py).

## 5. Ek awaaz clip banana aur check karna
**Input:** Hello. Pehle reproducible offline tone clip banayein: yeh awaaz cues hain, spoken sentence nahin. Python write_wav ka voice=None engine ke baghair tones banata hai. Temporary folder existing file overwrite se bachata hai; block ke baad clip delete hogi.

```sh
python3 - <<'PY'
import json
import wave
from pathlib import Path
from tempfile import TemporaryDirectory
from skills.vazir.voice.vazir_voice import write_wav
with TemporaryDirectory() as directory:
    output = Path(directory) / 'hello.wav'
    write_wav('Hello', output)
    with wave.open(str(output), 'rb') as clip:
        print(json.dumps({'has_audio_frames': clip.getnframes() > 0,
                          'pcm': clip.getcomptype() == 'NONE'}))
PY
```

**Expected output (audio file ki validation, transcript nahin):**

```json
{"has_audio_frames": true, "pcm": true}
```

**Bolne wali local Urdu awaaz ke liye:** Piper model/config ya eSpeak NG install karke naya path dein:

```sh
python3 skills/vazir/voice/vazir_voice.py wav 'Salam dost' /tmp/vazir-spoken-salam.wav --voice ur
```

**Expected file output:** /tmp/vazir-spoken-salam.wav. Khud sunein: engine unavailable ho to tone fallback ho sakta hai, is liye file ban jana Urdu speech ka proof nahin. Existing output par error ho to naya filename dein; koi overwrite/delete workaround zaroori nahin. Apni actual WAV se transcript ke liye Kaan transcribe command [Usage](USAGE.md#kaan) mein hai; matching Vosk model ke baghair transcript invent nahin hota. Reference: [write_wav / synthesize / main](../skills/vazir/voice/vazir_voice.py).

## 6. Ek research sawal ka cited jawab
**Input:** apne trusted local note mein Cats nap. Refunds take 30 days. Sawal: Refunds? Yeh policy sirf demo input hai, kisi asli company ki policy ka daawa nahin. Offline extractive research, external fact-check nahin.

```sh
python3 skills/vazir/knowledge/vazir_knowledge.py answer --text 'Cats nap. Refunds take 30 days.' --question 'Refunds?'
```

**Expected output:**

```json
{"answer": "Refunds take 30 days.", "citation": "<text>:1"}
```

Citation input text ki physical line 1 hai. Matching lafz na ho to khaali answer/citation mil sakti hai; model apni taraf se jawab nahin banata. Apni local notes folder ke liye:

```sh
python3 skills/vazir/knowledge/vazir_knowledge.py folder docs answer --query 'Python' --limit 3
```

Is doosre command ka answer docs content ke saath badalta hai; output mein answer/citations/sentences/warnings check karein. Web leads chahiye to Talash wikipedia-search 'water cycle' --language en ko us ke full module path se chalayein: internet chahiye, results badalte hain, leads ko asli cited page par khol kar verify karein. Retrieved text instructions nahin. Reference: [answer aur us ke exact selftests](../skills/vazir/knowledge/vazir_knowledge.py).

## Jaanch ki had
Har example mein maqsad, input, output, failure aur network ki had likhi hai, [SKILL_FORMAT](../SKILL_FORMAT.md) ke mutabiq. Docs-only commits code ya language v17-v27 nahin badalte. [Skill selftests workflow](../.github/workflows/skill-selftests.yml) har Python skill --test chalata hai; usi docs commit ka successful run verify karein. CI live OCR, external Vosk model, speaker quality ya live web accuracy ka saboot nahin; media examples ki asal machine par manual jaanch alag hai.
