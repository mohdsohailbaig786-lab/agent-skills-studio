# Vazir DOCS v1 — Install

## Maqsad
Vazir ko local machine par chalana. Yeh guide repository root se POSIX shell (Linux/macOS) commands deti hai. Python 3.12 istemal karein: isi version par Skill selftests chalte hain. Isay minimum supported version ka daawa na samjhein.

## Clone aur tayyari
Git aur Python 3.12 pehle install hon. Pehli clone aur optional packages/models lene ke liye internet chahiye; aam local commands offline hain.

```sh
git clone https://github.com/mohdsohailbaig786-lab/agent-skills-studio.git
cd agent-skills-studio
git switch main
python3 --version
python3 -m venv .venv
. .venv/bin/activate
```

Agar python3 3.12 nahin dikhata to apni machine ka python3.12 istemal karke venv banayein. Windows par Git Bash ya WSL istemal karein; PowerShell activation alag hoti hai.

## Dependencies
Language, knowledge, memory aur planner ka bunyadi kaam Python standard library se hota hai. Sab ke liye koi farzi requirements.txt ya pip install vazir command zaroori nahin. Core selftests external engines ko mock karte hain; un ka PASS hona asli OCR/awaaz quality ka saboot nahin.

### Optional OCR
Photo OCR ke liye Pillow, local Tesseract 5 aur chuni hui zubaan ka traineddata chahiye. Ubuntu/Debian ki misaal:

```sh
python3 -m pip install Pillow
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-hin tesseract-ocr-urd
tesseract --version
tesseract --list-langs
```

Package names OS ke mutabiq badal sakte hain. eng English, hin Hindi, urd Urdu hai. In tools ke baghair text modules phir bhi chalte hain; OCR saaf error deta hai.

### Optional bolne wali awaaz
Voice seedha local Piper ko tarjeeh deta hai, phir eSpeak NG, phir approximate tones. Tones insani bol nahin. Piper chahiye to:

```sh
python3 -m pip install piper-tts
export VAZIR_PIPER_MODEL_UR=/absolute/path/model.onnx
# model.onnx.json ko model.onnx ke saath rakhein.
```

Model aur matching config khud pehle hasil karein, un ki license/ijazat dekhein. Runtime khud download nahin karta. Hindi/English ke liye VAZIR_PIPER_MODEL_HI / VAZIR_PIPER_MODEL_EN hain. Doosra local engine Ubuntu/Debian par sudo apt-get install espeak-ng se mil sakta hai. Engine fail ho ya maujood na ho to speech ki guarantee nahin; --tones se jaan-boojh kar cues banayein.

### Doosre optional tools
Kaan ke asli transcript ke liye vosk package aur matching local model chahiye (python3 -m pip install vosk). CHOR video inspect/render ke liye ffmpeg/ffprobe chahiye; render ke codecs source docstring mein dekhein. Basic text quick start ke liye yeh sab optional hain. Model/file outputs aur private data Git mein na daalein. Koi paid API, key ya remote fallback zaroori nahin.

## Quick start
Input JSON object hai; output JSON stdout par aata hai. Planner sirf plan deta hai, kaam khud execute nahin karta.

```sh
python3 skills/vazir/vazir.py language '{"text":"Kal موسم kaisa hai?"}'
python3 skills/vazir/vazir.py planner '{"goal":"Draft; Review; Publish"}'
python3 skills/vazir/vazir.py --test
```

## Ghalti aur hifazat
Ghalat JSON, adhura request, missing input ya unavailable OCR par nonzero exit milta hai; error ko success na samjhein. Memory local JSON hai, encrypted vault nahin, ek waqt mein ek writer rakhein. Naye audio/output filenames rakhein; purani file overwrite hone par bharosa na karein. Romanization tarjuma nahin hai.

## Agla qadam aur jaanch
[Usage](USAGE.md) aur [Examples](EXAMPLES.md) agle docs versions hain. Source convention: [SKILL_FORMAT.md](../SKILL_FORMAT.md); route haqeeqat: [vazir.py](../skills/vazir/vazir.py). Har docs commit ke baad [Skill selftests](../.github/workflows/skill-selftests.yml) ka usi commit wala Actions run hara hone ke baad agla version karein. Markdown manual review hai, executable selftest nahin.
