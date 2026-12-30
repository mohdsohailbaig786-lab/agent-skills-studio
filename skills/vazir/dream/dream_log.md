# DREAM v1 — raat ka khulasa

Yahan summarize_day(tareekh) aur improve_notes() ke nateeje append honge.
Abhi koi asal yaad ya kaam ka khulasa generate nahin kiya gaya.

## Istemal

Offline Python stdlib-only; network, LLM, scheduler hook ya task execution nahin.

    VAZIR_DREAM_MEMORY=/path/to/memory.json python skills/vazir/dream/vazir_dream.py --date 2026-12-30 --improve
    python skills/vazir/dream/vazir_dream.py --test
    python skills/vazir/dream/selftest.py --test

Python API: summarize_day("2026-12-30") aur improve_notes(); dono likha hua
section string wapas dete hain. Roman Urdu docstrings code mein hain.

Memory source default ~/.vazir/memory.json; VAZIR_DREAM_MEMORY se explicit
Memory JSON snapshot dein. Tasks bhi isi snapshot ke tasks bucket se parhe
jate hain: planner ki in-memory queue ko guess ya execute nahin kiya jata.
_saved Unix timestamps ke UTC din istemal hote hain, local din nahin.
Timestamp ke baghair legacy records aur archives shamil nahin. Expired aur
unpinned yaadein exclude hoti hain; source bytes kabhi badalte nahin.
Missing source par wazeh empty khulasa milta hai; corrupt JSON/disk errors
chupaye nahin jate. Summary mein 5 records tak aur chhota matn hota hai.

improve_notes aaj UTC ke explicit error/failed/failure/mistake/ghalti/galti/nakam
markers dekhta hai. Zyada se zyada 3 misaale; kami par labeled ehtiyati misaale
likhta hai, ghalti invent nahin karta. Yeh rule-based mashwara hai, gehri
semantic analysis ya automatic repair nahin.

Default output isi folder ka dream_log.md; VAZIR_DREAM_LOG se alag rasta dein.
Har call append hoti hai: dobara chalane par dobara section aata hai. Import aur
selftests asal log nahin likhte. Source aur log same path ho to mana hai.
Nayi log file mode 0600 hai; pehle se mojood file ke permissions nahin badalte.
Log plaintext hai, encryption/redaction nahin; trusted private directory aur
single writer rakhein. Concurrent processes/rotation v1 mein supported nahin.
Memory v23/v24 graph, ROADMAP, v1.0.0 aur SCHEDULER badle nahin gaye.

## Raat ke nateeje
