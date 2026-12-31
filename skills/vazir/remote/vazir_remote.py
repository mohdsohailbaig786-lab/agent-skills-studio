"""REMOTE v1: bharosemand synced folder se local commands chalao.

Sirf stdlib; module koi network call nahin karta. Command khud sandbox nahin:
us ko worker ke tamam ikhtiyarat milte hain. Sirf apne trusted folder par chalao.
Ek machine par ek worker rakho; synced folder distributed lock nahin hai.
commands/<unique-id>.json mein {"argv": ["program", "arg"], "timeout": 30}
pehle .tmp likho, phir atomic rename karo. IDs dobara istemal na karo.
results/<unique-id>.json mein exit code, stdout, stderr aur halat milti hai.
Crash ke baad running claim khud nahin mitaya jata: pehle side effects dekho.
CLI: --root PATH --once | --watch | --status | --test
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import time
import uuid


class Remote:
    """Folder queue ka ek local worker sambhalo."""

    def __init__(self, root):
        """Commands, results aur local claims ke folders tayyar karo."""
        self.root = Path(root).resolve()
        self.commands = self.root / "commands"
        self.results = self.root / "results"
        self.claims = self.root / ".remote-claims"
        for folder in (self.commands, self.results, self.claims):
            if folder.is_symlink():
                raise ValueError("queue folder symlink nahin ho sakta")
            folder.mkdir(parents=True, exist_ok=True)

    def status(self):
        """Pending, running aur complete IDs batao; failed bhi complete hain."""
        state = {"pending": [], "running": [], "complete": []}
        for path in sorted(self.commands.glob("*.json")):
            if path.is_symlink() or not path.is_file():
                continue
            key = ("complete" if (self.results / path.name).is_file() else
                   "running" if (self.claims / path.name).exists() else "pending")
            state[key].append(path.stem)
        return state

    def run_once(self):
        """Maujooda pending files chalao aur har nateeja atomic taur par likho."""
        done = []
        for name in self.status()["pending"]:
            path = self.commands / (name + ".json")
            claim = self.claims / path.name
            try:
                claim.mkdir()
            except FileExistsError:
                continue
            result = {"id": name, "state": "error", "returncode": None,
                      "stdout": "", "stderr": "", "started": time.time()}
            try:
                if path.is_symlink() or not path.is_file():
                    raise ValueError("sirf regular command file qabool hai")
                if path.stat().st_size > 65536:
                    raise ValueError("command file bohat bari hai")
                spec = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(spec, dict) or set(spec) - {"argv", "timeout"}:
                    raise ValueError("sirf argv aur timeout qabool hain")
                argv = spec.get("argv")
                timeout = spec.get("timeout", 30)
                if (not isinstance(argv, list) or not argv or
                        not all(isinstance(a, str) and "\0" not in a for a in argv)
                        or not argv[0]):
                    raise ValueError("argv ghair-khali strings ki list ho")
                if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
                        or not math.isfinite(timeout) or not 0 < timeout <= 300):
                    raise ValueError("timeout 0 se bara aur 300 tak ho")
                with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
                    try:
                        proc = subprocess.run(argv, shell=False, cwd=self.root,
                                              stdin=subprocess.DEVNULL, stdout=out,
                                              stderr=err, timeout=timeout, check=False)
                        result.update(state="complete", returncode=proc.returncode)
                    except subprocess.TimeoutExpired:
                        result["state"] = "timeout"
                    for field, stream in (("stdout", out), ("stderr", err)):
                        stream.seek(0)
                        data = stream.read(65537)
                        result[field] = data[:65536].decode("utf-8", errors="replace")
                        result[field + "_truncated"] = len(data) > 65536
            except (OSError, ValueError, TypeError) as exc:
                result["stderr"] = str(exc)
            result["finished"] = time.time()
            temporary = self.results / ("." + uuid.uuid4().hex + ".tmp")
            try:
                temporary.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
                os.replace(temporary, self.results / path.name)
            finally:
                temporary.unlink(missing_ok=True)
            claim.rmdir()
            done.append(result)
        return done

    def watch(self, interval=1.0):
        """Har waqfe ke baad naye commands dekho; Ctrl-C se ruk jao."""
        if not math.isfinite(interval) or interval <= 0:
            raise ValueError("interval musbat ho")
        while True:
            self.run_once()
            time.sleep(interval)


def status(root):
    """Diye hue folder ka queue status wapas do."""
    return Remote(root).status()


def main():
    """CLI se ek dafa, musalsal, status ya offline tests chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="remote-data")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--once", action="store_true")
    group.add_argument("--watch", action="store_true")
    group.add_argument("--status", action="store_true")
    group.add_argument("--test", action="store_true")
    parser.add_argument("--interval", type=float, default=1.0)
    args = parser.parse_args()
    if args.test:
        from selftest import run_tests
        return run_tests()
    worker = Remote(args.root)
    if args.watch:
        try:
            worker.watch(args.interval)
        except KeyboardInterrupt:
            pass
    else:
        print(json.dumps(worker.status() if args.status else worker.run_once(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
