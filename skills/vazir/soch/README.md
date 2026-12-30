# SOCH v1 — live kaam ke steps

`step(naam, detail)` caller ka diya hua peshraft waqia foran console par flush karta hai aur JSONL file mein append karta hai. Har waqia mein UTC `timestamp`, `naam`, aur `detail` hain. `history()` disk se purane waqiat tarteeb mein deta hai; naya process bhi yehi history parh sakta hai.

Yeh operational progress hai, model ki andarooni reasoning nahin. Password, private input, aur hassas detail na bhejein. Log plain text hai, encrypted nahin.

```python
from skills.vazir.soch.vazir_soch import step, history
step("tayyar", "Audio file mil gayi")
step("mukammal", "Output save ho gaya")
print(history())
```

```sh
python skills/vazir/soch/vazir_soch.py --test
python skills/vazir/soch/selftest.py --test
SOCH_LOG_FILE=/tmp/soch.jsonl python skills/vazir/soch/vazir_soch.py tayyar "Kaam shuru"
SOCH_LOG_FILE=/tmp/soch.jsonl python skills/vazir/soch/vazir_soch.py --history
```

Default rasta `~/.vazir/soch.jsonl`; `SOCH_LOG_FILE` se badlein. Import par koi file nahin banti. Kharab JSON line ya disk error chupaya nahin jata. Ek process ke threads lock se mehfooz hain; alag processes ke liye alag log rakhein. v1 mein rotation nahin: log ki safai caller ki zimmedari hai. Console JSON ek line per event hai, embedded newline escaped rehti hai.

Selftests arzi directory mein history, Unicode/newline round-trip, validation, flush, threading, corrupt log aur disk error check karte hain. Maujooda Actions workflow har Python file ko `--test` se chalata hai; workflow badla nahin gaya. Planner/language hooks opt-in caller par chhore gaye hain, taake unka JSON output aur doosre modules na badlein. Voice v33 aur polish demo ko nahin chhua gaya.
