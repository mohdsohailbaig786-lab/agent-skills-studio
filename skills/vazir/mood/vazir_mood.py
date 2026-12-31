"""Vazir MOOD v3: offline andaaz aur JSON mein mustaqil yaad.

MOOD_FILE se rasta badlein; warna ~/.vazir/mood.json istemal hota hai.
Import par disk nahin badalti. Ek waqt mein aik writer rakhein.
style() sirf mashwara deta hai: khud jawab nahin likhta ya sleep nahin karta.
"""

from datetime import date, datetime, timedelta

import argparse
import copy
import json
import os
from pathlib import Path
import tempfile
import threading

_LOCK = threading.RLock()
_STYLES = {
    "khush": {"tone": "khush", "length": "short", "pace": "normal",
              "instruction": "Khushi se chhote jawab do."},
    "busy": {"tone": "direct", "length": "concise", "pace": "brisk",
             "instruction": "Seedha kaam ki baat karo; fazool tamheed nahin."},
    "thaka": {"tone": "gentle", "length": "brief", "pace": "slow",
              "instruction": "Aahista aur narmi se, dheeme jawab do."},
}


def _path():
    """Har call par maujooda file ka rasta do."""
    return Path(os.environ.get("MOOD_FILE", str(Path.home() / ".vazir" / "mood.json")))


def _validate(mood):
    """Sirf teen maloom mood qabool karo; ghalat input na badlo."""
    if not isinstance(mood, str):
        raise TypeError("Mood string hona chahiye")
    if mood not in _STYLES:
        raise ValueError("Mood khush, busy ya thaka hona chahiye")
    return mood


def set_mood(mood, tags=None):
    """Mood atomically JSON mein save karo aur wahi naam wapas do.

    Disk ki kharabi caller tak pohanchti hai; purani file pehle nahin mitti.
    """
    mood = _validate(mood)
    clean_tags = _tags(tags) if tags is not None else None
    with _LOCK:
        try:
            data = _read_state()
        except (ValueError, TypeError):
            data = {"version": 1, "mood": mood, "timeline": []}
        data["mood"] = mood
        data["timeline"].append({"at": datetime.now().isoformat(), "mood": mood})
        if clean_tags is not None:
            data["timeline"][-1]["tags"] = clean_tags
        path = _path()
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                             dir=path.parent, prefix=".mood-",
                                             suffix=".tmp", delete=False) as out:
                temporary = Path(out.name)
                json.dump(data, out, ensure_ascii=False)
                out.write("\n")
                out.flush()
                os.fsync(out.fileno())
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return mood


def current_mood():
    """Disk se mood do; file na ho to khush, kharab ho to wazeh error do."""
    with _LOCK:
        return _read_state()["mood"]


def _today(day=None):
    """ISO tareekh ya date lo; warna is machine ka aaj lo."""
    if day is None:
        return datetime.now().date()
    if isinstance(day, datetime):
        return day.date()
    if isinstance(day, date):
        return day
    return date.fromisoformat(day)


def _read_state():
    """v1 file bhi parho; purani file ke liye tareekh khud na gharo."""
    try:
        with _path().open(encoding="utf-8") as source:
            data = json.load(source)
    except FileNotFoundError:
        return {"version": 1, "mood": "khush", "timeline": []}
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("Mood JSON ka version ya dhancha ghalat hai")
    _validate(data.get("mood"))
    events = data.get("timeline", [])
    if not isinstance(events, list):
        raise ValueError("Mood timeline list honi chahiye")
    for event in events:
        if not isinstance(event, dict) or not isinstance(event.get("at"), str):
            raise ValueError("Mood timeline ka dhancha ghalat hai")
        stamp = datetime.fromisoformat(event["at"])
        if stamp.tzinfo is not None:
            raise ValueError("Timeline machine ke local waqt mein honi chahiye")
        _validate(event.get("mood"))
        if "tags" in event:
            _tags(event["tags"])
    return {**data, "timeline": events}


def timeline(day=None):
    """Din ke tamam record local waqt ki tartib mein nayi list mein do.

    day ISO tareekh ya date hai; default aaj. Sirf set_mood ke record aate
    hain, andaazay ya din ki muddat nahin. v1 ke purane mood ki tareekh nahin.
    """
    chosen = _today(day)
    with _LOCK:
        events = _read_state()["timeline"]
        return [copy.deepcopy(e) for e in sorted(events, key=lambda e: datetime.fromisoformat(e["at"]))
                if datetime.fromisoformat(e["at"]).date() == chosen]


def suggestions(mood=None):
    """Diye gaye ya maujooda mood ke chhote offline mashware nayi list mein do."""
    mood = current_mood() if mood is None else _validate(mood)
    return list({
        "khush": ("Aaj ki aik achhi baat likho.", "Chhoti jeet kisi se baanto."),
        "busy": ("Sab se zaroori aik kaam chuno.", "Do minute ka waqfa lo."),
        "thaka": ("Paani piyo aur thora araam karo.", "Agla kaam chhote qadam mein baanto."),
    }[mood])


def weekly_summary(day=None):
    """Diye din tak saat din ka khulasa do; ginti records ki hai, muddat ki nahin.

    day default aaj hai. Dono sarhadain shamil; khali haftay ka dominant_mood
    None hai. Barabar ginti mein khush, busy, thaka ki tartib faisla karti hai.
    """
    end = _today(day)
    start = end - timedelta(days=6)
    with _LOCK:
        events = [e for e in _read_state()["timeline"]
                  if start <= datetime.fromisoformat(e["at"]).date() <= end]
    counts = {m: sum(e["mood"] == m for e in events) for m in _STYLES}
    return {"start": start.isoformat(), "end": end.isoformat(),
            "total": len(events), "counts": counts,
            "days_recorded": len({datetime.fromisoformat(e["at"]).date() for e in events}),
            "dominant_mood": max(counts, key=counts.get) if events else None}


def _tags(tags):
    """Tags ki list saaf karo; khali ya ghair matni tag qabool nahin."""
    if not isinstance(tags, (list, tuple)):
        raise TypeError("Tags list ya tuple honi chahiye")
    result = []
    for tag in tags:
        if not isinstance(tag, str):
            raise TypeError("Har tag string hona chahiye")
        tag = tag.strip()
        if not tag or any(c in tag for c in "\r\n\t"):
            raise ValueError("Tag khali ya kai satron ka nahin ho sakta")
        if tag not in result:
            result.append(tag)
    return result


def stats(day=None):
    """Diye din tak tamam entries ke adad aur logging streak do.

    Average sirf aik wazeh paimana hai: thaka=1, busy=2, khush=3.
    Barabar ginti mein khush, busy, thaka ki tartib faisla karti hai.
    Streak diye din par khatam musalsal record wale din hain; mood nahin.
    Khali log ka average aur most_common_mood None, streak zero hai.
    """
    end = _today(day)
    with _LOCK:
        events = [e for e in _read_state()["timeline"]
                  if datetime.fromisoformat(e["at"]).date() <= end]
    scores = {"thaka": 1, "busy": 2, "khush": 3}
    counts = {m: sum(e["mood"] == m for e in events) for m in _STYLES}
    days = {datetime.fromisoformat(e["at"]).date() for e in events}
    streak = 0
    cursor = end
    while cursor in days:
        streak += 1
        if cursor == date.min:
            break
        cursor -= timedelta(days=1)
    return {"total": len(events), "counts": counts,
            "average": sum(scores[e["mood"]] for e in events) / len(events) if events else None,
            "most_common_mood": max(counts, key=counts.get) if events else None,
            "streak": streak}


def export_text(day=None):
    """Tamam log ka matni export do; day ho to sirf wahi din do.

    Har satr JSON hai taa ke tags ke commas aur Unicode mehfooz rahen.
    Koi file nahin likhti; CLI --export ko redirect karke save kar sakte hain.
    Purani entries ke liye tags khali list dikhte hain.
    """
    chosen = _today(day) if day is not None else None
    with _LOCK:
        events = _read_state()["timeline"]
        rows = [{"at": e["at"], "mood": e["mood"], "tags": list(e.get("tags", []))}
                for e in sorted(events, key=lambda e: datetime.fromisoformat(e["at"]))
                if chosen is None or datetime.fromisoformat(e["at"]).date() == chosen]
    return "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in rows)


def style():
    """Maujooda mood ka alag andaaz nayi dictionary mein do."""
    mood = current_mood()
    return {"mood": mood, **_STYLES[mood]}


def selftest():
    """Arzi files mein API, restart, validation aur disk errors azmao."""
    import subprocess
    import sys
    import unittest
    from unittest.mock import patch

    class MoodTests(unittest.TestCase):
        """Asal user ki mood file ko chhuye baghair jaanch karo."""

        def test_roundtrip(self):
            """Teenon mood aur naye process ki yaad jaancho."""
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "nested" / "mood.json"
                with patch.dict(os.environ, {"MOOD_FILE": str(path)}):
                    self.assertEqual(current_mood(), "khush")
                    self.assertFalse(path.exists())
                    styles = []
                    for mood in _STYLES:
                        self.assertEqual(set_mood(mood), mood)
                        self.assertEqual(current_mood(), mood)
                        self.assertEqual(json.loads(path.read_text())["mood"], mood)
                        self.assertEqual(json.loads(path.read_text())["version"], 1)
                        styles.append(style())
                        child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--current"],
                                               capture_output=True, text=True, check=True, timeout=10)
                        self.assertEqual(json.loads(child.stdout), mood)
                    self.assertEqual(len({s["instruction"] for s in styles}), 3)
                    self.assertEqual(styles[0]["length"], "short")
                    self.assertEqual(styles[1]["tone"], "direct")
                    self.assertEqual(styles[2]["pace"], "slow")
                    result = style()
                    result["pace"] = "changed"
                    self.assertEqual(style()["pace"], "slow")

        def test_validation_and_errors(self):
            """Ghalat input, kharab JSON aur nakaam write chupne na do."""
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "mood.json"
                with patch.dict(os.environ, {"MOOD_FILE": str(path)}):
                    set_mood("busy")
                    before = path.read_bytes()
                    for value in (None, 1, [], {}, "", "angry", "KHUSH"):
                        with self.assertRaises((TypeError, ValueError)):
                            set_mood(value)
                        self.assertEqual(path.read_bytes(), before)
                    with patch.object(os, "replace", side_effect=OSError("disk")):
                        with self.assertRaises(OSError):
                            set_mood("thaka")
                    self.assertEqual(path.read_bytes(), before)
                    self.assertEqual(list(Path(folder).glob(".mood-*.tmp")), [])
                    for bad in ('{', '[]', '{"version":true,"mood":"khush"}',
                                '{"version":2,"mood":"khush"}', '{"version":1,"mood":"bad"}'):
                        path.write_text(bad)
                        with self.assertRaises((TypeError, ValueError)):
                            current_mood()
                    self.assertEqual(set_mood("khush"), "khush")
                    self.assertEqual(current_mood(), "khush")
                    path.unlink()
                    path.mkdir()
                    with self.assertRaises(OSError):
                        current_mood()

        def test_timeline(self):
            """Din ki sarhad, tartib, dohray record aur nayi copy jaancho."""
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "mood.json"
                with patch.dict(os.environ, {"MOOD_FILE": str(path)}):
                    self.assertEqual(timeline("2026-12-31"), [])
                    self.assertFalse(path.exists())
                    real_datetime = datetime
                    for stamp, mood in (("2026-12-30T23:59:59", "thaka"),
                                        ("2026-12-31T20:00:00", "busy"),
                                        ("2026-12-31T08:00:00", "khush"),
                                        ("2026-12-31T20:00:00", "busy")):
                        with patch(__name__ + ".datetime") as clock:
                            clock.now.return_value = real_datetime.fromisoformat(stamp)
                            clock.fromisoformat.side_effect = real_datetime.fromisoformat
                            set_mood(mood)
                    rows = timeline("2026-12-31")
                    self.assertEqual([e["mood"] for e in rows], ["khush", "busy", "busy"])
                    rows[0]["mood"] = "thaka"
                    self.assertEqual(timeline("2026-12-31")[0]["mood"], "khush")
                    self.assertEqual(timeline("2027-01-01"), [])
                    self.assertEqual(current_mood(), "busy")

        def test_suggestions(self):
            """Har mood ka chhota alag mashwara aur purana style jaancho."""
            with tempfile.TemporaryDirectory() as folder:
                with patch.dict(os.environ, {"MOOD_FILE": str(Path(folder) / "mood.json")}):
                    results = []
                    for mood in _STYLES:
                        set_mood(mood)
                        tips = suggestions()
                        self.assertEqual(tips, suggestions(mood))
                        self.assertTrue(all(isinstance(t, str) and 0 < len(t) < 100 for t in tips))
                        results.append(tuple(tips))
                        tips.clear()
                        self.assertTrue(suggestions())
                        self.assertEqual(style(), {"mood": mood, **_STYLES[mood]})
                    self.assertEqual(len(set(results)), 3)
                    with self.assertRaises(ValueError):
                        suggestions("angry")

        def test_weekly_summary(self):
            """Saat din ki dono sarhadain, khali hafta aur v1 migration jaancho."""
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "mood.json"
                with patch.dict(os.environ, {"MOOD_FILE": str(path)}):
                    self.assertIsNone(weekly_summary("2026-12-31")["dominant_mood"])
                    path.write_text(json.dumps({"version": 1, "mood": "thaka"}))
                    self.assertEqual(current_mood(), "thaka")
                    self.assertEqual(timeline(), [])
                    self.assertEqual(style()["pace"], "slow")
                    set_mood("busy")
                    self.assertEqual(len(timeline()), 1)
                    events = [{"at": d + "T12:00:00", "mood": m} for d, m in
                              (("2026-12-24", "thaka"), ("2026-12-25", "khush"),
                               ("2026-12-31", "busy"), ("2027-01-01", "thaka"))]
                    path.write_text(json.dumps({"version": 1, "mood": "busy", "timeline": events}))
                    before = path.read_bytes()
                    summary = weekly_summary("2026-12-31")
                    self.assertEqual(summary, {"start": "2026-12-25", "end": "2026-12-31",
                                     "total": 2, "counts": {"khush": 1, "busy": 1, "thaka": 0},
                                     "days_recorded": 2, "dominant_mood": "khush"})
                    self.assertEqual(path.read_bytes(), before)
                    with self.assertRaises(ValueError):
                        timeline("not-a-date")

        def test_stats(self):
            """Average, barabari, din ki sarhad aur streak ka waqfa jaancho."""
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "mood.json"
                with patch.dict(os.environ, {"MOOD_FILE": str(path)}):
                    self.assertEqual(stats("2026-12-31"), {"total": 0,
                                     "counts": {"khush": 0, "busy": 0, "thaka": 0},
                                     "average": None, "most_common_mood": None, "streak": 0})
                    self.assertFalse(path.exists())
                    events = [{"at": d + "T12:00:00", "mood": m} for d, m in
                              (("2026-12-27", "thaka"), ("2026-12-29", "khush"),
                               ("2026-12-30", "busy"), ("2026-12-31", "khush"),
                               ("2026-12-31", "busy"), ("2027-01-01", "thaka"))]
                    path.write_text(json.dumps({"version": 1, "mood": "busy", "timeline": events}))
                    before = path.read_bytes()
                    result = stats("2026-12-31")
                    self.assertEqual(result["average"], 11 / 5)
                    self.assertEqual(result["most_common_mood"], "khush")
                    self.assertEqual(result["streak"], 3)
                    self.assertEqual(stats("2027-01-02")["streak"], 0)
                    self.assertEqual(path.read_bytes(), before)

        def test_tags(self):
            """Tags ki safai, nayi copy aur ghalat input ki hifazat jaancho."""
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "mood.json"
                with patch.dict(os.environ, {"MOOD_FILE": str(path)}):
                    tags = [" kaam ", "kaam", "chai"]
                    set_mood("busy", tags=tags)
                    tags.clear()
                    self.assertEqual(timeline()[0]["tags"], ["kaam", "chai"])
                    rows = timeline()
                    rows[0]["tags"].clear()
                    self.assertEqual(timeline()[0]["tags"], ["kaam", "chai"])
                    before = path.read_bytes()
                    for bad in ("kaam", [1], [" "], ["a\nb"], {}):
                        with self.assertRaises((ValueError, TypeError)):
                            set_mood("khush", tags=bad)
                        self.assertEqual(path.read_bytes(), before)
                    set_mood("thaka")
                    self.assertNotIn("tags", timeline()[-1])
                    self.assertEqual(current_mood(), "thaka")

        def test_export(self):
            """Purane aur naye tags ke matni export aur CLI ko jaancho."""
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "mood.json"
                with patch.dict(os.environ, {"MOOD_FILE": str(path)}):
                    self.assertEqual(export_text(), "")
                    set_mood("khush")
                    set_mood("busy", tags=["chai, kaam", "sukoon"])
                    before = path.read_bytes()
                    output = export_text()
                    rows = [json.loads(line) for line in output.splitlines()]
                    self.assertEqual([r["mood"] for r in rows], ["khush", "busy"])
                    self.assertEqual(rows[0]["tags"], [])
                    self.assertEqual(rows[1]["tags"], ["chai, kaam", "sukoon"])
                    self.assertEqual(export_text("2000-01-01"), "")
                    child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--export"],
                                           capture_output=True, text=True, check=True, timeout=10)
                    self.assertEqual(child.stdout, output)
                    self.assertEqual(path.read_bytes(), before)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(MoodTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def main():
    """CLI se mood set, current, style ya alag selftests chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--test", action="store_true")
    group.add_argument("--current", action="store_true")
    group.add_argument("--set", choices=tuple(_STYLES))
    group.add_argument("--stats", action="store_true")
    group.add_argument("--export", action="store_true", dest="export_log")
    parser.add_argument("--tags", nargs="*", default=None)
    parser.add_argument("--day", help="Stats ya export ke liye ISO tareekh")
    args = parser.parse_args()
    if args.tags is not None and args.set is None:
        parser.error("--tags ke saath --set zaroori hai")
    if args.day is not None and not (args.stats or args.export_log):
        parser.error("--day sirf --stats ya --export ke saath hai")
    if args.test:
        return 0 if selftest() else 1
    if args.set is not None:
        set_mood(args.set, tags=args.tags)
    if args.stats:
        print(json.dumps(stats(args.day), ensure_ascii=False))
        return 0
    if args.export_log:
        print(export_text(args.day), end="")
        return 0
    print(json.dumps(current_mood() if args.current else style(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
