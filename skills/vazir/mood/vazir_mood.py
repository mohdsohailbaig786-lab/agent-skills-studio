"""Vazir MOOD v1: offline andaaz aur JSON mein mustaqil yaad.

MOOD_FILE se rasta badlein; warna ~/.vazir/mood.json istemal hota hai.
Import par disk nahin badalti. Ek waqt mein aik writer rakhein.
style() sirf mashwara deta hai: khud jawab nahin likhta ya sleep nahin karta.
"""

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
        path = _path()
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                             dir=path.parent, prefix=".mood-",
                                             suffix=".tmp", delete=False) as out:
                temporary = Path(out.name)
                json.dump({"version": 1, "mood": mood}, out, ensure_ascii=False)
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
        try:
            with _path().open(encoding="utf-8") as source:
                data = json.load(source)
        except FileNotFoundError:
            return "khush"
        if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
            raise ValueError("Mood JSON ka version ya dhancha ghalat hai")
        return _validate(data.get("mood"))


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
                        self.assertEqual(json.loads(path.read_text()), {"version": 1, "mood": mood})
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
                    path.unlink()
                    path.mkdir()
                    with self.assertRaises(OSError):
                        current_mood()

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
