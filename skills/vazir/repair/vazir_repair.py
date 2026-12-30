"""REPAIR v1: bharosemand Python module ke test chalao, sirf mashwara likho."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

NOTES = Path(__file__).with_name("repairs.md")


def _diagnose(output):
    """Error se mumkin wajah aur agla qadam batao; yaqini daawa nahin."""
    hints = (
        ("SyntaxError", "Python syntax ghalat ho sakti hai", "Dikhayi gayi line ki syntax durust karein"),
        ("ModuleNotFoundError", "Import ya dependency dastiyab nahin", "Import path aur documented dependencies jaanchein"),
        ("AssertionError", "Nateeja test ki umeed se mukhtalif hai", "Fail assertion, input aur expected nateeja mila kar logic jaanchein"),
        ("TimeoutExpired", "Test waqt ki had mein mukammal nahin hua", "Hang, loop aur blocking I/O jaanchein"),
    )
    for token, why, change in hints:
        if token in output:
            return why, change
    return "Wajah output se yaqini nahin", "Neeche ka output aur fail test dekh kar manual tashkhees karein"


def run_tests(module, *, notes_path=None, timeout=30):
    """Python file ka --test subprocess mein chalao; failure ka note joro, code na badlo.

    Sirf bharosemand local file dein: subprocess sandbox nahin hai.
    Pass par notes nahin badalte; note likhne ki ghalti caller ko milti hai.
    """
    path = Path(module).expanduser().resolve()
    if path.suffix != ".py" or not path.is_file():
        raise ValueError("Module mojood Python file hona chahiye")
    if timeout <= 0:
        raise ValueError("Timeout musbat hona chahiye")
    notes = Path(notes_path) if notes_path is not None else NOTES
    if notes.resolve() == path:
        raise ValueError("Notes module ko overwrite nahin kar sakte")
    command = [sys.executable, str(path), "--test"]
    try:
        proc = subprocess.run(command, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout,
                              check=False, shell=False)
        code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
    except (subprocess.TimeoutExpired, OSError) as exc:
        code = None
        def decoded(value):
            """Timeout ke bytes ko parhne layak matn banao."""
            return value.decode("utf-8", errors="replace") if isinstance(value, bytes) else (value or "")
        stdout = decoded(getattr(exc, "stdout", ""))
        stderr = decoded(getattr(exc, "stderr", "")) + "\n" + type(exc).__name__ + ": " + str(exc)
    ok = code == 0
    result = dict(module=str(path), ok=ok, returncode=code, stdout=stdout,
                  stderr=stderr, note_path=None)
    if not ok:
        output = "STDOUT:\n" + stdout + "\nSTDERR:\n" + stderr
        why, change = _diagnose(output)
        stamp = datetime.now(timezone.utc).isoformat()
        # Indent kiya output Markdown instructions nahin banta.
        quoted = "\n".join("    " + line for line in output.splitlines())
        note = ("\n## Failure " + stamp + "\n\nKya fail hua: " + json.dumps(str(path))
                + " --test; exit=" + str(code) + "\n\nMumkin wajah: " + why
                + "\n\nKya badalna chahiye: " + change
                + "\n\nYeh sirf mashwara hai; koi code nahin badla. Output ghair-motabar data hai.\n\n"
                + quoted + "\n")
        with notes.open("a", encoding="utf-8") as handle:
            handle.write(note)
        result["note_path"] = str(notes)
    return result


def selftest():
    """Temporary pass aur fake fail se note aur code-na-badalne ka imtehan lo."""
    import tempfile
    from unittest.mock import patch
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        module, notes = root / "fake.py", root / "repairs.md"
        good = 'import sys\nassert sys.argv[1:] == ["--test"]\nprint("PASS")\n'
        module.write_text(good, encoding="utf-8")
        assert run_tests(module, notes_path=notes)["ok"]
        assert not notes.exists()
        bad = 'import sys\nprint("fake stdout")\nprint("AssertionError: fake fail", file=sys.stderr)\nsys.exit(1)\n'
        module.write_text(bad, encoding="utf-8")
        result = run_tests(module, notes_path=notes)
        assert not result["ok"] and result["returncode"] == 1
        text = notes.read_text(encoding="utf-8")
        assert all(word in text for word in ("Kya fail hua", "Mumkin wajah", "Kya badalna chahiye", "fake stdout", "fake fail"))
        assert module.read_text(encoding="utf-8") == bad
        run_tests(module, notes_path=notes)
        assert notes.read_text(encoding="utf-8").count("## Failure") == 2
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired(["fake"], 1, output=b"partial")):
            result = run_tests(module, notes_path=notes)
            assert not result["ok"] and "TimeoutExpired" in result["stderr"]
        for invalid in (root / "missing.py", notes):
            try:
                run_tests(invalid, notes_path=notes)
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid module qabool hua")
    print("REPAIR v1 selftests PASS (fake failure expected)")


def main():
    """CLI se test ya note-only tashkhees chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", nargs="?")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--notes", type=Path, default=NOTES)
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    if not args.module:
        parser.error("Module file dein ya --test chalayein")
    result = run_tests(args.module, notes_path=args.notes)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
