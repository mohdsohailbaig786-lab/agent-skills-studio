"""Waqt par local commands chalane wala single-writer scheduler v1."""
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


def add(waqt, command):
    """Waqt aur command mehfooz karo aur nayi integer ID do."""
    when, argv = _waqt(waqt).isoformat(), _command(command)
    data = _load()
    ident = data["next_id"]
    data["next_id"] += 1
    data["tasks"].append({"id": ident, "waqt": when, "command": argv, "status": "pending"})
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


def run_due():
    """Ab tak ke due tasks ek ek chalao; nakaami par bhi agla chalao."""
    now = datetime.datetime.now(datetime.timezone.utc)
    data = _load()
    results = []
    for task in sorted(data["tasks"], key=lambda task: (_waqt(task["waqt"]), task["id"])):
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
        _save(data)
        results.append(dict(task))
    return results


def main():
    """CLI se add, list, cancel, run-due ya watch chalao."""
    global STORE
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=STORE)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("action", nargs="?", choices=("add", "list", "cancel", "run-due", "watch"))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    options = parser.parse_args()
    if options.test:
        from selftest import run_tests
        return run_tests()
    STORE = options.store
    try:
        if options.action == "add" and len(options.args) >= 2:
            result = add(options.args[0], options.args[1:])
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
