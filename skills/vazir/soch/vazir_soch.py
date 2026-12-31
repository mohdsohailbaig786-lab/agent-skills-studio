"""SOCH v2: kaam ki live peshraft; andarooni soch ya raaz record nahin karta.


SOCH_LOG_FILE se JSONL rasta chunein; warna ~/.vazir/soch.jsonl.
Sirf caller ke diye hue mukhtasar, ghair-hassas waqiat bhejein.
"""


import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import threading


VERSION = "2.0"
_LOCK = threading.RLock()




def _path():
    """Mahol se log ka rasta lein; import par koi file na banayein."""
    return Path(os.environ.get("SOCH_LOG_FILE", str(Path.home() / ".vazir" / "soch.jsonl"))).expanduser()




def step(naam, detail, *, group=None):
    """Diya gaya kaam ka waqia file aur foran console par JSON mein dein.


    Naam aur detail string hon; raaz aur andarooni reasoning na bhejein.
    File ki ghalati chupayi nahin jati. Ek process ke threads mehfooz hain;
    alag processes ke liye alag log raste istemal karein.
    """
    if not isinstance(naam, str) or not naam.strip():
        raise ValueError("naam ghair-khali string hona chahiye")
    if not isinstance(detail, str):
        raise TypeError("detail string honi chahiye")
    if group is not None and (not isinstance(group, str) or not group.strip()):
        raise ValueError("group ghair-khali string hona chahiye")
    with _LOCK:
        event = {"timestamp": datetime.now(timezone.utc).isoformat(),
                 "naam": naam, "detail": detail}
        event["waqt"] = datetime.fromisoformat(event["timestamp"]).strftime("%H:%M:%S UTC")
        if group is not None:
            event["group"] = group
        line = json.dumps(event, ensure_ascii=True)
        path = _path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as out:
            out.write(line + "\n")
            out.flush()
        print(line, flush=True)
        return dict(event)




def history():
    """Purane waqiat file se tarteeb mein nayi list mein dein.


    File na ho to khali list; tooti hui JSON line par wazeh ghalati dein.
    """
    with _LOCK:
        try:
            with _path().open(encoding="utf-8") as source:
                events = []
                for number, line in enumerate(source, 1):
                    if not line.strip():
                        continue
                    try:
                        event = json.loads(line)
                        if not isinstance(event, dict) or not {"timestamp", "naam", "detail"} <= set(event) or not set(event) <= {"timestamp", "naam", "detail", "waqt", "group"}:
                            raise ValueError("waqia ki banawat ghalat hai")
                        if not all(isinstance(value, str) for value in event.values()):
                            raise ValueError("waqia ke tamam hisse string hon")
                    except ValueError as exc:
                        raise ValueError("SOCH log line %d ghalat hai" % number) from exc
                    events.append(event)
                return events
        except FileNotFoundError:
            return []





def group(naam):
    """Ek kaam ke tamam steps tarteeb se dein; step(..., group=naam) se jorein."""
    if not isinstance(naam, str) or not naam.strip():
        raise ValueError("group ghair-khali string hona chahiye")
    return [event for event in history() if event.get("group") == naam]


def summary(day=None):
    """UTC din ka chhota khulasa dein; day YYYY-MM-DD ho, warna aaj.

    Sirf ginti aur kaamon ke naam dein; detail ya andarooni soch nahin.
    Purane v1 waqiat bhi unke timestamp ke din mein shamil hon.
    """
    if day is None:
        day = datetime.now(timezone.utc).date().isoformat()
    if not isinstance(day, str):
        raise ValueError("day YYYY-MM-DD hona chahiye")
    from datetime import date
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError("day YYYY-MM-DD hona chahiye")
    events = [event for event in history()
              if datetime.fromisoformat(event["timestamp"]).astimezone(timezone.utc).date().isoformat() == day]
    counts = {}
    for event in events:
        name = event.get("group", "baghair-group")
        counts[name] = counts.get(name, 0) + 1
    return {"day": day, "total": len(events), "groups": counts,
            "text": "%s: %d steps; %d kaam" % (day, len(events), len(counts))}


def selftest():
    """Arzi file mein offline imtehan chalayein; asal history na chhuyein."""
    from contextlib import redirect_stdout
    import io
    import tempfile
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "nested" / "steps.jsonl"
        with patch.dict(os.environ, {"SOCH_LOG_FILE": str(path)}):
            assert history() == []
            assert not path.exists()
            output = io.StringIO()
            with redirect_stdout(output):
                first = step("tayyar", "line 1\nline 2: موسم")
                second = step("mukammal", "")
            assert history() == [first, second]
            assert [json.loads(line) for line in output.getvalue().splitlines()] == history()
            assert datetime.fromisoformat(first["timestamp"]).utcoffset().total_seconds() == 0
            first["detail"] = "badla"
            assert history()[0]["detail"] != "badla"
            for naam, detail, error in [("", "x", ValueError), (None, "x", ValueError), ("x", {}, TypeError)]:
                try:
                    step(naam, detail)
                except error:
                    pass
                else:
                    raise AssertionError("ghalat input qabool hua")
            assert len(history()) == 2
            with patch("builtins.print") as printer:
                step("live", "foran")
                assert printer.call_args.kwargs["flush"] is True
            from concurrent.futures import ThreadPoolExecutor
            with redirect_stdout(io.StringIO()):
                with ThreadPoolExecutor(max_workers=4) as pool:
                    list(pool.map(lambda n: step("thread", str(n)), range(20)))
            assert len(history()) == 23
            with path.open("a", encoding="utf-8") as out:
                out.write("broken\n")
            try:
                history()
            except ValueError as exc:
                assert "line 24" in str(exc)
            else:
                raise AssertionError("tooti line chup gayi")
            path.unlink()
            path.mkdir()
            try:
                step("fail", "disk")
            except OSError:
                pass
            else:
                raise AssertionError("file ki ghalati chup gayi")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "v2.jsonl"
        with patch.dict(os.environ, {"SOCH_LOG_FILE": str(path)}):
            assert summary("2000-01-01")["total"] == 0
            legacy = {"timestamp": "2000-01-01T23:59:00+00:00", "naam": "purana", "detail": "v1"}
            path.write_text(json.dumps(legacy) + "\n", encoding="utf-8")
            assert history() == [legacy]
            assert summary("2000-01-01")["total"] == 1
            with redirect_stdout(io.StringIO()):
                one = step("shuru", "tayyar", group="audio")
                step("doosra", "alag", group="ilm")
                two = step("khatam", "save", group="audio")
            assert one["waqt"] == datetime.fromisoformat(one["timestamp"]).strftime("%H:%M:%S UTC")
            assert group("audio") == [one, two]
            assert group("missing") == []
            report = summary(one["timestamp"][:10])
            assert report["total"] == 3 and report["groups"] == {"audio": 2, "ilm": 1}
            assert "3 steps" in report["text"]
            assert summary("2000-01-01")["total"] == 1
            for bad in ["", None, 3]:
                try:
                    group(bad)
                except ValueError:
                    pass
                else:
                    raise AssertionError("ghalat group qabool hua")
    print("SOCH v2 selftest PASS")
    return True




def main():
    """--test se imtehan, --history se log, warna naam detail dein."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--history", action="store_true")
    parser.add_argument("naam", nargs="?")
    parser.add_argument("detail", nargs="?")
    args = parser.parse_args()
    if args.test:
        selftest()
    elif args.history:
        print(json.dumps(history(), ensure_ascii=True))
    elif args.naam is not None and args.detail is not None:
        step(args.naam, args.detail)
    else:
        parser.error("naam aur detail dein, ya --test / --history")




if __name__ == "__main__":
    main()
    
