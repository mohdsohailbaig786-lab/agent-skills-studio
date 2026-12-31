"""RANG v1 ki alag offline jaanch: python3 skills/vazir/rang/selftest.py --test.

API regression ke saath asal CLI ko arzi working directory se jaanchta hai.
Koi network, keys ya third-party package nahin; nakaami par exit 1 hota hai.
"""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

try:
    from . import vazir_rang as rang
except ImportError:
    import vazir_rang as rang


def selftest():
    """API aur subprocess CLI ke normal, messy aur adhure cases jaancho."""
    if not rang.selftest():
        return False
    script = str(Path(rang.__file__).resolve())
    with tempfile.TemporaryDirectory() as cwd:
        def run(*args):
            """Repo se bahar CLI chalao taa ke import path ki ghalati pakri jaye."""
            return subprocess.run([sys.executable, script, *args], cwd=cwd,
                                  capture_output=True, text=True, timeout=20)

        result = run("--data", '{"base":" #aBc ","scheme":"triadic"}')
        assert result.returncode == 0, result.stderr
        data = json.loads(result.stdout)
        assert data["base"] == "#aabbcc"
        assert len(data["colors"]) == 3
        for item in data["colors"]:
            assert rang.rgb_to_hex(item["rgb"]) == item["hex"]
            assert item["text"]["AA_normal"]
        for payload in ('{}', '[]', 'null', '{', '{"base":"red"}',
                        '{"base":"#fff","extra":1}',
                        '{"base":[true,0,0]}', '{"base":[0,0,NaN]}',
                        '{"base":"#fff","scheme":"unknown"}'):
            result = run("--data", payload)
            assert result.returncode == 2, (payload, result.stderr)
            assert not result.stdout
        for args in ((), ("--test", "--data", '{}')):
            assert run(*args).returncode == 2
        result = run("--test")
        assert result.returncode == 0, result.stderr
    print("PASS RANG v1: API, conversion, palette, contrast aur CLI")
    return True


def main():
    """Alag --test entry se puri deterministic jaanch chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", required=True)
    parser.parse_args()
    return 0 if selftest() else 1


if __name__ == "__main__":
    raise SystemExit(main())
