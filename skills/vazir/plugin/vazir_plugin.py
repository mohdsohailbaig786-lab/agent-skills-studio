"""Vazir PLUGIN v3: install and load trusted local Python plugins.

Usage: python3 vazir_plugin.py install /path/plugin.py
       python3 vazir_plugin.py list
       python3 vazir_plugin.py run salam '  Amina  '
       python3 vazir_plugin.py --test
Inputs: local .py file, plugin NAME and string input; optional --plugins-dir.
Outputs: JSON status or string result. Errors exit 2 with JSON error.
Contract: NAME (nonblank single line), DESCRIPTION (one line), run(text)->str.
Failure: invalid/missing files or metadata, duplicate files/names, and plugin
exceptions are reported, never silently overwritten. Only trusted code may
be installed: loading executes Python; this is NOT a sandbox or signature check.
Offline, stdlib only. Imports do not create folders or load plugins.
"""

import argparse
import inspect
import json
from pathlib import Path
import tempfile
import types

DEFAULT_DIR = Path(__file__).resolve().parent / "plugins"


def _module(data, path):
    module = types.ModuleType("vazir_local_plugin")
    module.__file__ = str(path)
    exec(compile(data, str(path), "exec"), module.__dict__)
    for key in ("NAME", "DESCRIPTION"):
        value = getattr(module, key, None)
        if not isinstance(value, str) or not value.strip() or len(value.splitlines()) != 1:
            raise ValueError(key + " must be a nonblank single line")
        if value != value.strip():
            raise ValueError(key + " must not have outer whitespace")
    if not callable(getattr(module, "run", None)):
        raise ValueError("plugin requires run(text)")
    try:
        inspect.signature(module.run).bind("")
    except (TypeError, ValueError) as exc:
        raise ValueError("plugin requires run(text)") from exc
    return module


def load_plugin(path):
    path = Path(path)
    if path.suffix != ".py" or path.is_symlink() or not path.is_file():
        raise ValueError("plugin must be a regular, non-symlink .py file")
    return _module(path.read_bytes(), path)


def load_plugins(directory=DEFAULT_DIR):
    directory = Path(directory)
    if not directory.exists():
        return {}
    if not directory.is_dir() or directory.is_symlink():
        raise ValueError("plugins directory must be a regular directory")
    loaded = {}
    for path in sorted(directory.glob("*.py")):
        plugin = load_plugin(path)
        if plugin.NAME in loaded:
            raise ValueError("duplicate plugin name: " + plugin.NAME)
        loaded[plugin.NAME] = plugin
    return loaded


def install_plugin(source, directory=DEFAULT_DIR):
    source, directory = Path(source), Path(directory)
    if source.suffix != ".py" or source.is_symlink() or not source.is_file():
        raise ValueError("source must be a regular, non-symlink .py file")
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        raise ValueError("plugins directory must be a regular directory")
    target = directory / source.name
    if target.exists() or target.is_symlink():
        return {"status": "already_installed", "file": source.name}
    data = source.read_bytes()
    plugin = _module(data, source)
    if plugin.NAME in load_plugins(directory):
        return {"status": "already_installed", "name": plugin.NAME}
    directory.mkdir(parents=True, exist_ok=True)
    try:
        output = target.open("xb")
    except FileExistsError:
        return {"status": "already_installed", "file": source.name}
    try:
        with output:
            output.write(data)
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    return {"status": "installed", "name": plugin.NAME, "file": target.name}


def list_plugins(directory=DEFAULT_DIR):
    """Return deterministic name/description rows for currently loaded plugins."""
    plugins = load_plugins(directory)
    return [{"name": name, "description": plugins[name].DESCRIPTION}
            for name in sorted(plugins)]


def run_plugin(name, text, directory=DEFAULT_DIR):
    if not isinstance(text, str):
        raise TypeError("input must be a string")
    plugins = load_plugins(directory)
    if name not in plugins:
        raise ValueError("plugin not found: " + str(name))
    result = plugins[name].run(text)
    if not isinstance(result, str):
        raise ValueError("plugin output must be a string")
    return result


def selftest():
    def fails(operation):
        try:
            operation()
        except Exception:
            return
        raise AssertionError("expected failure")

    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        destination = root / "plugins"
        source = root / "demo.py"
        good = 'NAME = "demo"\nDESCRIPTION = "Echo a string."\ndef run(text):\n    return text\n'
        source.write_text(good, encoding="utf-8")
        assert load_plugins(destination) == {}
        assert list_plugins(destination) == []
        assert not destination.exists()
        assert install_plugin(source, destination)["status"] == "installed"
        assert run_plugin("demo", "  Salam\nعلی  ", destination) == "  Salam\nعلی  "
        assert run_plugin("demo", "", destination) == ""
        assert list_plugins(destination) == [{"name": "demo", "description": "Echo a string."}]
        second = root / "z.py"
        second.write_text('NAME="alpha"\nDESCRIPTION="Another echo."\ndef run(text): return text', encoding="utf-8")
        install_plugin(second, destination)
        assert [row["name"] for row in list_plugins(destination)] == ["alpha", "demo"]
        (destination / "z.py").unlink()
        original = (destination / "demo.py").read_bytes()
        source.write_text("broken (", encoding="utf-8")
        assert install_plugin(source, destination)["status"] == "already_installed"
        assert (destination / "demo.py").read_bytes() == original
        fails(lambda: load_plugin(source))
        source.write_text(good, encoding="utf-8")
        twin = root / "twin.py"
        twin.write_text(good, encoding="utf-8")
        assert install_plugin(twin, destination)["status"] == "already_installed"
        assert not (destination / "twin.py").exists()
        fails(lambda: install_plugin(root / "missing.py", destination))
        fails(lambda: run_plugin("missing", "x", destination))
        fails(lambda: run_plugin("demo", None, destination))
        for bad in ['NAME="x"', 'NAME=""\nDESCRIPTION="d"\ndef run(x): return x',
                    'NAME="x"\nDESCRIPTION="a\\nb"\ndef run(x): return x',
                    'NAME="x"\nDESCRIPTION="d"\nrun=7',
                    'NAME="x"\nDESCRIPTION="d"\ndef run(): return "x"',
                    'raise RuntimeError("broken plugin")']:
            twin.write_text(bad, encoding="utf-8")
            fails(lambda: install_plugin(twin, destination))
            assert not (destination / "twin.py").exists()
        twin.write_text('NAME="number"\nDESCRIPTION="Wrong output."\ndef run(text): return 2', encoding="utf-8")
        assert install_plugin(twin, destination)["status"] == "installed"
        fails(lambda: run_plugin("number", "x", destination))
        (destination / "twin.py").unlink()
        (destination / "duplicate.py").write_text(good, encoding="utf-8")
        fails(lambda: load_plugins(destination))
        (destination / "duplicate.py").unlink()
        symlink = root / "linked.py"
        symlink.symlink_to(source)
        fails(lambda: install_plugin(symlink, destination))
        blocker = root / "file"
        blocker.write_text("not a directory", encoding="utf-8")
        fails(lambda: install_plugin(source, blocker))
    print("vazir_plugin v3 selftest PASS")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--plugins-dir", type=Path, default=DEFAULT_DIR)
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("list", help="List loaded names and one-line descriptions")
    install = commands.add_parser("install", help="Copy and load a trusted plugin")
    install.add_argument("source")
    run = commands.add_parser("run", help="Run a loaded plugin")
    run.add_argument("name")
    run.add_argument("text")
    args = parser.parse_args(argv)
    if args.test:
        selftest()
        return 0
    try:
        if args.command == "install":
            result = install_plugin(args.source, args.plugins_dir)
        elif args.command == "list":
            result = list_plugins(args.plugins_dir)
        elif args.command == "run":
            result = run_plugin(args.name, args.text, args.plugins_dir)
        else:
            raise ValueError("choose a command; see --help")
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
