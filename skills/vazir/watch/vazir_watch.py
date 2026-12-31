"""WATCH v2: local file/folder ki polling se nigrani karo.

watch(path, on_change=["program", "arg"]) se baseline aur command save hoti hai.
check() har root ke liye added/deleted/modified aur command ka natija deta hai.
Koi background thread nahin: caller check() ko apne waqfay par bulaye.
VAZIR_WATCH_FILE ya Watcher(state_file) se JSON ki jagah chuno.
Sirf apni bharosemand argv command do; shell kabhi istemal nahin hota.
Yeh single-writer module hai; mtime_ns + size se jaanch hai, content hash nahin.
"""

import argparse
import copy
import fnmatch
import json
import os
from pathlib import Path
import runpy
import stat
import subprocess
import tempfile


class Watcher:
    """Ek JSON file mein watch list aur pichla snapshot sambhalo."""

    def __init__(self, state_file=None):
        """State chuno; import ya banane par koi file na likho."""
        self.state_file = Path(state_file or os.environ.get(
            "VAZIR_WATCH_FILE", str(Path.home() / ".vazir" / "watch.json")
        )).expanduser().absolute()

    def _load(self):
        """Ghair maujood state ko khaali samjho, kharab JSON ko na mitao."""
        try:
            with self.state_file.open(encoding="utf-8") as handle:
                data = json.load(handle)
        except FileNotFoundError:
            return {"version": 1, "watches": {}}
        if (not isinstance(data, dict) or data.get("version") != 1
                or not isinstance(data.get("watches"), dict)):
            raise ValueError("WATCH state ka format ghalat hai")
        for root, item in data["watches"].items():
            if (not isinstance(root, str) or not isinstance(item, dict)
                    or not isinstance(item.get("snapshot"), dict)):
                raise ValueError("WATCH entry ka format ghalat hai")
            self._command(item.get("on_change"))
        if not isinstance(data.get("history", []), list):
            raise ValueError("WATCH history ka format ghalat hai")
        for item in data["watches"].values():
            self._patterns(item.get("patterns"))
        return data

    def _save(self, data):
        """Pehle temporary JSON likho phir atomic replace karo."""
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(prefix=".vazir-watch-", suffix=".tmp",
                                    dir=str(self.state_file.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(name, self.state_file)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    @staticmethod
    def _command(command):
        """Command ko argv list rakho; shell string qabool na karo."""
        if command is not None and (not isinstance(command, list) or not command
                or any(not isinstance(arg, str) or not arg or "\0" in arg
                       for arg in command)):
            raise ValueError("on_change ko non-empty argv list hona chahiye")
        return command

    @staticmethod
    def _patterns(patterns):
        """Glob ya glob ki list lo; None se tamam files chuno."""
        if patterns is None:
            return None
        if isinstance(patterns, str):
            patterns = [patterns]
        if (not isinstance(patterns, list) or not patterns
                or any(not isinstance(p, str) or not p or "\0" in p for p in patterns)):
            raise ValueError("patterns ko non-empty glob ya list hona chahiye")
        return list(patterns)

    def _snapshot(self, root, patterns=None):
        """os.scandir se files parho; symlink aur apni state ko chhor do."""
        result = {}

        def visit(path):
            if path == str(self.state_file):
                return
            if (os.path.dirname(path) == str(self.state_file.parent)
                    and os.path.basename(path).startswith(".vazir-watch-")
                    and path.endswith(".tmp")):
                return
            try:
                info = os.stat(path, follow_symlinks=False)
                if stat.S_ISREG(info.st_mode):
                    relative = os.path.relpath(path, root).replace(os.sep, "/")
                    if (patterns is None or any(
                            fnmatch.fnmatchcase(os.path.basename(path), p)
                            or fnmatch.fnmatchcase(relative, p) for p in patterns)):
                        result[path] = [info.st_mtime_ns, info.st_size]
                elif stat.S_ISDIR(info.st_mode):
                    with os.scandir(path) as entries:
                        for entry in entries:
                            visit(entry.path)
            except FileNotFoundError:
                pass
        visit(root)
        return result

    def watch(self, path, on_change=None, patterns=None):
        """File ya folder register karo; dobara call baseline ko reset karta hai."""
        patterns = self._patterns(patterns)
        command = self._command(on_change)
        root = os.path.abspath(os.path.expanduser(os.fspath(path)))
        if root == str(self.state_file):
            raise ValueError("State file ko watch nahin kar sakte")
        if os.path.islink(root) or not os.path.exists(root):
            raise ValueError("Maujood asli file ya folder chahiye, symlink nahin")
        if not (os.path.isfile(root) or os.path.isdir(root)):
            raise ValueError("Sirf file ya folder qabool hai")
        data = self._load()
        data["watches"][root] = {"snapshot": self._snapshot(root, patterns), "on_change": command,
                                  "patterns": patterns}
        self._save(data)
        return {"path": root, "files": len(data["watches"][root]["snapshot"]),
                "on_change": command}

    def on_change(self, path, command):
        """Registered path ki command badlo; None se command band karo."""
        command = self._command(command)
        root = os.path.abspath(os.path.expanduser(os.fspath(path)))
        data = self._load()
        if root not in data["watches"]:
            raise KeyError("Pehle watch(path) bulao")
        data["watches"][root]["on_change"] = command
        self._save(data)

    def check(self):
        """Badlav nikalo, baseline save karo, phir har badle root ki command chalao.

        Command ek check mein ek root par ek baar chalti hai, har file par nahin.
        Save ke baad command fail ho to usi event ka automatic retry nahin hota.
        Crash ke darmiyan delivery ki guarantee nahin; timeout 10 second hai.
        """
        data = self._load()
        changes = []
        for root, item in sorted(data["watches"].items()):
            before = item["snapshot"]
            after = self._snapshot(root, item.get("patterns"))
            added = sorted(set(after) - set(before))
            deleted = sorted(set(before) - set(after))
            modified = sorted(p for p in set(before) & set(after) if before[p] != after[p])
            if added or deleted or modified:
                changes.append({"path": root, "added": added, "deleted": deleted,
                                "modified": modified, "command": None,
                                "events": [{"type": kind, "path": p}
                                           for kind, paths in (("add", added), ("change", modified),
                                                               ("delete", deleted)) for p in paths]})
            item["snapshot"] = after
        if changes:
            data.setdefault("history", []).extend(copy.deepcopy(changes))
            self._save(data)
        for change in changes:
            command = data["watches"][change["path"]].get("on_change")
            if command is None:
                continue
            env = os.environ.copy()
            env["VAZIR_WATCH_PATH"] = change["path"]
            env["VAZIR_WATCH_EVENT"] = json.dumps(change, ensure_ascii=False)
            try:
                completed = subprocess.run(command, shell=False, check=False,
                                           timeout=10, env=env,
                                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                change["command"] = {"returncode": completed.returncode}
            except (OSError, subprocess.TimeoutExpired) as error:
                change["command"] = {"error": type(error).__name__}
        if changes:
            data["history"][-len(changes):] = copy.deepcopy(changes)
            self._save(data)
        return changes

    def history(self, limit=None):
        """Pichle root events purane se naye do; limit aakhri natije chunta hai."""
        if limit is not None and (type(limit) is not int or limit < 0):
            raise ValueError("limit ghair manfi integer hona chahiye")
        events = self._load().get("history", [])
        return copy.deepcopy(events if limit is None else events[-limit:] if limit else [])


def watch(path, on_change=None, patterns=None):
    """Default JSON mein file ya folder ka baseline save karo."""
    return Watcher().watch(path, on_change, patterns)


def check():
    """Default JSON ki watch list ka badlav batao aur commands chalao."""
    return Watcher().check()


def history(limit=None):
    """Default JSON ke pichle events dikhao; koi command na chalao."""
    return Watcher().history(limit)


def on_change(path, command):
    """Default watch par argv command lagao ya None se hatao."""
    return Watcher().on_change(path, command)


def main():
    """CLI se register/check karo ya offline selftests chalao."""
    parser = argparse.ArgumentParser(description="Vazir WATCH v2")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--state")
    parser.add_argument("action", nargs="?", choices=["watch", "check", "history"])
    parser.add_argument("path", nargs="?")
    parser.add_argument("--pattern", action="append", dest="patterns")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--on-change", nargs=argparse.REMAINDER,
                        help="Bharosemand program aur us ke arguments, aakhir mein")
    args = parser.parse_args()
    if args.test:
        runpy.run_path(str(Path(__file__).with_name("selftest.py")), run_name="__main__")
        return
    engine = Watcher(args.state)
    if args.action == "watch" and args.path:
        result = engine.watch(args.path, args.on_change, args.patterns)
    elif args.action == "check" and not args.path and args.on_change is None:
        result = engine.check()
    elif args.action == "history" and not args.path and args.on_change is None:
        result = engine.history(args.limit)
    else:
        parser.error("watch PATH, check ya history do")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
