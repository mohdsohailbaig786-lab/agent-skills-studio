# Vazir SCHEDULER v2

## Naya istemal

~~~python
import vazir_scheduler as scheduler
scheduler.STORE = "/absolute/private/tasks.json"
scheduler.add("2027-01-01T09:00:00+05:30", ["python3", "/absolute/job.py"], repeat="daily", priority=10)
scheduler.add("2027-01-04T09:00:00+05:30", ["python3", "/absolute/job.py"], repeat=[0, 2, 4])
print(scheduler.next_due())
~~~

- repeat=None purana one-shot hai; "daily" roz aur dinon ki list Monday=0 se Sunday=6 hai. Pehla waqt caller ka diya hua hi hai; dinon ki pabandi agle daur par lagti hai.
- Repeat pehle waqt ka fixed UTC offset rakhta hai; IANA timezone/DST calendar nahin hai. Baghair zone waqt add karte waqt local offset leta hai.
- Computer band ho to pending overdue task agle run_due/watch par chalta hai. Har repeat ka missed backlog ek execution mein jama hota hai; phir agla matching waqt ab se aage hota hai. Har missed din alag replay nahin hota.
- priority integer hai, default 0; due mein bara pehle, barabar par waqt aur ID. Future high priority abhi nahin chalti. list() ki purani waqt/ID tarteeb nahin badli.
- next_due() agla pending task dict deta hai jis mein id, command aur waqt hain; koi pending na ho to None. Overdue mein run_due wali priority, warna sab se qareeb waqt; cancelled/running/done/failed bahar hain.
- Repeat ke result mein is execution ka done/failed milta hai. Saved task pending aur agle waqt par hota hai; last_run aur last_status pichla nateeja hain. Failed repeat bhi agle scheduled daur par chalta hai, foran retry nahin. cancel(id) poori pending series rokta hai.
- JSON version 1 hi hai; purani files aur do-argument add bilkul qabool hain. Koi migration ya doosre module ki tabdeeli nahin.
- CLI ke purane commands waise hi hain; naya next-due JSON task ya null deta hai. Repeat/priority add ke Python keyword arguments hain; purane CLI command argv ki parsing nahin badli.

## Purana istemal aur hudood

Chhota offline, Python 3.10+ stdlib-only scheduler. Kisi paid API, package ya network ki zaroorat nahin. Sirf is naye folder mein files hain; purane Vazir routes nahin badle.

Python API
import vazir_scheduler as scheduler
scheduler.STORE = "/absolute/private/tasks.json"
ident = scheduler.add("2027-01-01T09:00:00+05:30", ["python3", "/absolute/job.py"])
print(scheduler.list())
print(scheduler.cancel(ident))
print(scheduler.run_due())
add(waqt, command) integer ID deta hai. Waqt ISO-8601 string ya datetime ho; offset dena behtar hai. Baghair timezone ka waqt machine ka local waqt hai. Store mein UTC hota hai. Guzra hua waqt agle run_due par chalega.
list() tamam pending, cancelled, running, done aur failed tasks ki detached list waqt/ID ki tarteeb se deta hai.
cancel(id) pending task ko cancel karke True, warna False deta hai. IDs kabhi dobara istemal nahin hotin.
run_due() call ke shuru ke waqt tak due pending tasks ko ek ek chalata aur un ke result records deta hai. Future/cancelled/completed tasks nahin chalte. Nonzero exit, missing executable aur 30-second timeout failed bante hain; baqi due tasks chalte rehte hain.

Command argv list dena behtar hai. String ko shlex.split se todte hain. shell=False hai: pipes, redirects aur semicolons shell syntax nahin bante. Output discard hota hai; returncode/error record mein milta hai. Relative paths process ke current working directory se hain: executable aur job ke absolute paths istemal karein.

CLI aur khud polling

Repository root se:

python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json add '2027-01-01T09:00:00+05:30' python3 /absolute/job.py
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json list
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json cancel 1
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json run-due
python3 skills/vazir/scheduler/vazir_scheduler.py --store /tmp/vazir-tasks.json watch

watch har second run_due karta hai; Ctrl-C se band hota hai. Yeh OS service install nahin karta aur band/sleep machine ko nahin jagata. Watch ya kisi caller ka polling process chalna zaroori hai. Sequential commands ki wajah se agla task der se chal sakta hai. Watch ko system service se chalana ho to us ki configuration operator kare.

JSON aur hudood

Default tasks.json isi module ke saath banti hai, pehle add par; --store ya module ka STORE badal kar repo se bahar private writable file rakhna behtar hai. Parent directory pehle mojood ho. JSON mein version, next_id aur tasks rehte hain; restart ke baad dobara parhe jate hain. Writes temporary file + fsync + atomic replace se hoti hain. Kharab JSON par error aata hai, purana data reset nahin hota.

Sirf aik writer/process. File locking ya concurrent calls supported nahin; watch ke saath doosra writer na chalayein. Commands sirf trusted operator se lein: yeh sandbox nahin. JSON encrypted nahin; secrets aur runtime JSON Git mein commit na karein. Stdlib datetime/time/json ke ilawa pathlib/os file persistence, shlex/subprocess command execution, argparse/sys CLI ke liye hain; koi third-party dependency nahin.

Execution se pehle status running save hota hai, phir done/failed. Crash mein running rehne wala task automatically replay nahin hota: duplicate side effects se bachne ke liye operator us ka asal outcome jaanch kar naya task add kare. Yeh exactly-once guarantee nahin; crash claim aur launch ke darmiyan task miss ho sakta hai. Failed/cancelled tasks automatic retry nahin hote.

Selftests aur BOSS gate
python3 skills/vazir/scheduler/vazir_scheduler.py --test
python3 skills/vazir/scheduler/selftest.py --test

15 isolated offline tests: persistence/reload/fresh process, actual local execution, ordering/future/boundary/timezone, IDs/cancel, failure continuation, mocked timeout, validation/corrupt-store preservation, running-task recovery policy, no-shell behavior aur CLI. Sirf temporary directories istemal hoti hain. Existing Skill selftests Actions workflow dono Python files ko --test se automatically chalata hai; workflow badalne ki zaroorat nahin.

Naye tests repeat/weekday/offset, reload ke baad catch-up, priority/ties/next_due aur invalid rules/failed repeat cover karte hain. Purane 11 tests barqarar hain.
