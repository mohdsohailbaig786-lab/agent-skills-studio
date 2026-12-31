"""Vazir MOOD v2: offline andaaz aur JSON mein mustaqil yaad.

MOOD_FILE se rasta badlein; warna ~/.vazir/mood.json istemal hota hai.
Import par disk nahin badalti. Ek waqt mein aik writer rakhein.
style() sirf mashwara deta hai: khud jawab nahin likhta ya sleep nahin karta.
"""

from datetime import date, datetime, timedelta

import argparse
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


def set_mood(mood):
    """Mood atomically JSON mein save karo aur wahi naam wapas do.

    Disk ki kharabi caller tak pohanchti hai; purani file pehle nahin mitti.
    """
    mood = _validate(mood)
    with _LOCK:
        try:
            data = _read_state()
        except (ValueError, TypeError):
            data = {"version": 1, "mood": mood, "timeline": []}
        data["mood"] = mood
        data["timeline"].append({"at": datetime.now().isoformat(), "mood": mood})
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
    return {**data, "timeline": events}


def timeline(day=None):
    """Din ke tamam record local waqt ki tartib mein nayi list mein do.

    day ISO tareekh ya date hai; default aaj. Sirf set_mood ke record aate
    hain, andaazay ya din ki muddat nahin. v1 ke purane mood ki tareekh nahin.
    """
    chosen = _today(day)
    with _LOCK:
        events = _read_state()["timeline"]
        return [dict(e) for e in sorted(events, key=lambda e: datetime.fromisoformat(e["at"]))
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

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(MoodTests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def main():
    """CLI se mood set, current, style ya alag selftests chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--test", action="store_true")
    group.add_argument("--current", action="store_true")
    group.add_argument("--set", choices=tuple(_STYLES))
    args = parser.parse_args()
    if args.test:
        return 0 if selftest() else 1
    if args.set is not None:
        set_mood(args.set)
    print(json.dumps(current_mood() if args.current else style(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
