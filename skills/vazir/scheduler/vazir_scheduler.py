"""Waqt par local commands chalane wala single-writer scheduler v2."""
import datetime
import time
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path


STORE = Path(__file__).with_name("tasks.json")




def _waqt(value):
    """ISO waqt ko UTC banao; baghair zone ke waqt ko local samjho."""
    if isinstance(value, str):
        value = datetime.datetime.fromisoformat(value)
    if not isinstance(value, datetime.datetime):
        raise ValueError("waqt ISO string ya datetime hona chahiye")
    return value.astimezone(datetime.timezone.utc)




def _command(value):
    """Command ko shell ke baghair argv mein badlo."""
    if isinstance(value, str):
        value = shlex.split(value)
    if not isinstance(value, (tuple, type([]))) or not value:
        raise ValueError("command khaali nahin ho sakti")
    if any(not isinstance(arg, str) or not arg or "\0" in arg for arg in value):
        raise ValueError("command ke tamam hisse saaf strings hon")
    return [arg for arg in value]




def _load():
    """JSON parho; kharab file ko chupke se reset na karo."""
    try:
        with open(STORE, encoding="utf-8") as stream:
            data = json.load(stream)
    except FileNotFoundError:
        return {"version": 1, "next_id": 1, "tasks": []}
    if (not isinstance(data, dict) or data.get("version") != 1
            or type(data.get("next_id")) is not int or data["next_id"] < 1
            or not isinstance(data.get("tasks"), type([]))):
        raise ValueError("scheduler JSON ka format ghalat hai")
    ids = set()
    for task in data["tasks"]:
        if (not isinstance(task, dict) or type(task.get("id")) is not int
                or not 0 < task["id"] < data["next_id"] or task["id"] in ids
                or task.get("status") not in ("pending", "running", "done", "failed", "cancelled")):
            raise ValueError("scheduler task ghalat hai")
        ids.add(task["id"])
        _waqt(task["waqt"])
        _command(task["command"])
        _repeat(task.get("repeat"))
        _priority(task.get("priority", 0))
        offset = task.get("repeat_offset", 0)
        if type(offset) is not int or not -86400 < offset < 86400:
            raise ValueError("repeat offset ghalat hai")
    return data




def _save(data):
    """Pehle temporary JSON likho phir asal file atomically badlo."""
    path = Path(STORE)
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)




def add(waqt, command, repeat=None, priority=0):
    """Waqt aur command mehfooz karo aur nayi integer ID do."""
    repeat, priority = _repeat(repeat), _priority(priority)
    source = datetime.datetime.fromisoformat(waqt) if isinstance(waqt, str) else waqt
    when, argv = _waqt(waqt).isoformat(), _command(command)
    data = _load()
    ident = data["next_id"]
    data["next_id"] += 1
    data["tasks"].append({"id": ident, "waqt": when, "command": argv, "status": "pending"})
    task = data["tasks"][-1]
    if repeat is not None:
        task["repeat"] = repeat
        task["repeat_offset"] = int(source.astimezone().utcoffset().total_seconds()) if source.tzinfo is None else int(source.utcoffset().total_seconds())
    if priority:
        task["priority"] = priority
    _save(data)
    return ident




def list():
    """Tamam tasks waqt aur ID ki tarteeb mein wapas do."""
    return sorted(_load()["tasks"], key=lambda task: (_waqt(task["waqt"]), task["id"]))




def cancel(id):
    """Sirf pending task roko; tabdeeli hui ho to True do."""
    data = _load()
    for task in data["tasks"]:
        if type(id) is int and task["id"] == id and task["status"] == "pending":
            task["status"] = "cancelled"
            _save(data)
            return True
    return False





def _repeat(value):
    """Roz ya Monday=0 se Sunday=6 ke din qabool karo."""
    if value is None or value == "daily":
        return value
    if (not isinstance(value, (tuple, type([]))) or not value
            or any(type(day) is not int or not 0 <= day <= 6 for day in value)):
        raise ValueError("repeat daily ya 0..6 dinon ki list ho")
    return sorted(set(value))


def _priority(value):
    """Sirf integer priority qabool karo; bara number pehle chale."""
    if type(value) is not int:
        raise ValueError("priority integer honi chahiye")
    return value


def _order(task):
    """Due tasks mein priority, phir waqt aur ID ka faisla karo."""
    return (-task.get("priority", 0), _waqt(task["waqt"]), task["id"])


def _advance(task, now):
    """Miss hue daur ek baar chala kar agla mustaqbil ka waqt nikalo."""
    zone = datetime.timezone(datetime.timedelta(seconds=task.get("repeat_offset", 0)))
    old = _waqt(task["waqt"]).astimezone(zone)
    local_now = now.astimezone(zone)
    candidate = old + datetime.timedelta(days=max(1, (local_now.date() - old.date()).days))
    while candidate <= local_now or (task["repeat"] != "daily"
                                    and candidate.weekday() not in task["repeat"]):
        candidate += datetime.timedelta(days=1)
    return candidate.astimezone(datetime.timezone.utc).isoformat()


def next_due():
    """Agla pending task us ke waqt samait do; khaali store par None do."""
    pending = [task for task in _load()["tasks"] if task["status"] == "pending"]
    now = datetime.datetime.now(datetime.timezone.utc)
    due = [task for task in pending if _waqt(task["waqt"]) <= now]
    if due:
        return min(due, key=_order)
    return min(pending, key=lambda task: (_waqt(task["waqt"]), _order(task)), default=None)


def run_due():
    """Ab tak ke due tasks ek ek chalao; nakaami par bhi agla chalao."""
    now = datetime.datetime.now(datetime.timezone.utc)
    data = _load()
    results = []
    for task in sorted(data["tasks"], key=_order):
        if task["status"] != "pending" or _waqt(task["waqt"]) > now:
            continue
        task["status"] = "running"
        _save(data)
        try:
            result = subprocess.run(task["command"], shell=False, check=False,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, timeout=30)
            task["returncode"] = result.returncode
            task["status"] = "done" if result.returncode == 0 else "failed"
        except (OSError, subprocess.SubprocessError) as exc:
            task["status"] = "failed"
            task["error"] = str(exc)
        results.append(dict(task))
        if task.get("repeat") is not None:
            task["last_run"] = now.isoformat()
            task["last_status"] = task["status"]
            task["waqt"] = _advance(task, now)
            task["status"] = "pending"
            task.pop("error", None)
            task.pop("returncode", None)
        _save(data)
    return results




def main():
    """CLI se add, list, cancel, run-due ya watch chalao."""
    global STORE
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=STORE)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("action", nargs="?", choices=("add", "list", "cancel", "run-due", "watch", "next-due"))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    options = parser.parse_args()
    if options.test:
        from selftest import run_tests
        return run_tests()
    STORE = options.store
    try:
        if options.action == "add" and len(options.args) >= 2:
            result = add(options.args[0], options.args[1:])
        elif options.action == "next-due" and not options.args:
            result = next_due()
        elif options.action == "list" and not options.args:
            result = list()
        elif options.action == "cancel" and len(options.args) == 1:
            result = cancel(int(options.args[0]))
        elif options.action == "run-due" and not options.args:
            result = run_due()
        elif options.action == "watch" and not options.args:
            while True:
                run_due()
                time.sleep(1)
        else:
            parser.error("action aur us ke arguments durust dein")
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except KeyboardInterrupt:
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1




if __name__ == "__main__":
    sys.exit(main())
