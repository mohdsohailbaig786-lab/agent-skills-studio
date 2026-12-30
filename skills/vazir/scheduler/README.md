# Vazir SCHEDULER v1

Chhota offline, Python 3.10+ stdlib-only scheduler. Kisi paid API, package ya network ki zaroorat nahin. Sirf is naye folder mein files hain; purane Vazir routes nahin badle.

## Python API

```python
import vazir_scheduler as scheduler
scheduler.STORE = "/absolute/private/tasks.json"
ident = scheduler.add("2027-01-01T09:00:00+05:30", ["python3", "/absolute/job.py"])
print(scheduler.list())
print(scheduler.cancel(ident))
print(scheduler.run_due())
```

- `add(waqt, command)` integer ID deta hai. Waqt ISO-8601 string ya datetime ho; offset dena behtar hai. Baghair timezone ka waqt machine ka local waqt hai. Store mein UTC hota hai. Guzra hua waqt agle run_due par chalega.
- `list()` tamam pending, cancelled, running, done aur failed tasks ki detached list waqt/ID ki tarteeb se deta hai.
- `cancel(id)` pending task ko cancel karke True, warna False deta hai. IDs kabhi dobara istemal nahin hotin.
- `run_due()` call ke shuru ke waqt tak due pending tasks ko ek ek chalata aur un ke result records deta hai. Future/cancelled/completed tasks nahin chalte. Nonzero exit, missing executable aur 30-second timeout failed bante hain; baqi due tasks chalte rehte hain.

Command argv list dena behtar hai. String ko shlex.split se todte hain. shell=False hai: pipes, redirects aur semicolons shell syntax nahin bante. Output discard hota hai; returncode/error record mein milta hai. Relative paths process ke current working directory se hain: executable aur job ke absolute paths istemal karein.

## CLI aur khud polling

Repository root se:

```sh
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json add '2027-01-01T09:00:00+05:30' python3 /absolute/job.py
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json list
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json cancel 1
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json run-due
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json watch
```

watch har second run_due karta hai; Ctrl-C se band hota hai. Yeh OS service install nahin karta aur band/sleep machine ko nahin jagata. Watch ya kisi caller ka polling process chalna zaroori hai. Sequential commands ki wajah se agla task der se chal sakta hai. Watch ko system service se chalana ho to us ki configuration operator kare.

## JSON aur hudood

Default tasks.json isi module ke saath banti hai, pehle add par; --store ya module ka STORE badal kar repo se bahar private writable file rakhna behtar hai. Parent directory pehle mojood ho. JSON mein version, next_id aur tasks rehte hain; restart ke baad dobara parhe jate hain. Writes temporary file + fsync + atomic replace se hoti hain. Kharab JSON par error aata hai, purana data reset nahin hota.

**Sirf aik writer/process.** File locking ya concurrent calls supported nahin; watch ke saath doosra writer na chalayein. Commands sirf trusted operator se lein: yeh sandbox nahin. JSON encrypted nahin; secrets aur runtime JSON Git mein commit na karein. Stdlib datetime/time/json ke ilawa pathlib/os file persistence, shlex/subprocess command execution, argparse/sys CLI ke liye hain; koi third-party dependency nahin.

Execution se pehle status running save hota hai, phir done/failed. Crash mein running rehne wala task automatically replay nahin hota: duplicate side effects se bachne ke liye operator us ka asal outcome jaanch kar naya task add kare. Yeh exactly-once guarantee nahin; crash claim aur launch ke darmiyan task miss ho sakta hai. Failed/cancelled tasks automatic retry nahin hote.

## Selftests aur BOSS gate

```sh
python3 skills/vazir/scheduler/vazir_scheduler.py --test
python3 skills/vazir/scheduler/selftest.py --test
```

11 isolated offline tests: persistence/reload/fresh process, actual local execution, ordering/future/boundary/timezone, IDs/cancel, failure continuation, mocked timeout, validation/corrupt-store preservation, running-task recovery policy, no-shell behavior aur CLI. Sirf temporary directories istemal hoti hain. Existing Skill selftests Actions workflow dono Python files ko --test se automatically chalata hai; workflow badalne ki zaroorat nahin.
