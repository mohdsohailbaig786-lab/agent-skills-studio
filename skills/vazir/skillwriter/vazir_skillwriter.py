"""Vazir Skill Writer v1: offline Python skill ka dhaancha banao.

Misal: create('salam', 'Diye gaye matn ko wapas karo') -> Path.
Naam Python ka saada identifier aur kaam ghair-khali matn ho.
File maujooda directory mein banti hai; directory= se jagah badlo.
Purani file overwrite nahin hoti. Ghalat input par ValueError/TypeError,
aur file ki mushkil par OSError milta hai. Koi network darkar nahin.
Chalao: python vazir_skillwriter.py --test
"""

import argparse
import ast
import keyword
from pathlib import Path
import re
import tempfile

__version__ = "1.0.0"


def list_templates():
    """Dastiyab templates ke naam nayi list mein do."""
    return ["basic"]


def _render(naam, kaam):
    """Mehfooz literals se basic template ka matn banao."""
    doc = (f"{naam}: {kaam}\n\n"
           "Istemaal: kaam('matn') -> wahi matn.\n"
           "Yeh ibtidai dhaancha hai; asal kaam khud likho.\n"
           "Input aur output: koi bhi Python qeemat, baghair tabdeeli.\n"
           "Koi network nahin; ghalti ka rawayya asal kaam ke saath tay karo.\n"
           f"Jaanch: python {naam}.py --test")
    return (repr(doc) + '\n\n'
            'def kaam(value=None):\n'
            '    """Filhaal di hui qeemat wapas karo; asal kaam yahan likho."""\n'
            '    return value\n\n'
            'def selftest():\n'
            '    """Ibtidai jaanch; asal kaam ke tests yahan barhao."""\n'
            '    assert kaam("salam") == "salam"\n'
            '    assert kaam() is None\n'
            '    return True\n\n'
            'if __name__ == "__main__":\n'
            '    import argparse\n'
            '    parser = argparse.ArgumentParser(description=__doc__)\n'
            '    parser.add_argument("--test", action="store_true")\n'
            '    args = parser.parse_args()\n'
            '    if args.test:\n'
            '        selftest()\n'
            '        print("PASS")\n'
            '    else:\n'
            '        parser.print_help()\n')


def create(naam, kaam, *, directory="."):
    """Basic skill likho aur Path do; maujooda file ko kabhi na badlo.

    Naam ASCII identifier ho, keyword nahin. Kaam sirf docstring hai,
    code nahin. Directory pehle se maujood honi chahiye.
    """
    if not isinstance(naam, str) or not isinstance(kaam, str):
        raise TypeError("naam aur kaam matn hon")
    if (not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", naam)
            or keyword.iskeyword(naam)):
        raise ValueError("naam saada Python identifier ho")
    if not kaam.strip() or "\x00" in kaam:
        raise ValueError("kaam ghair-khali aur NUL ke baghair ho")
    source = _render(naam, kaam)
    ast.parse(source, filename=naam + ".py")
    path = Path(directory) / (naam + ".py")
    with path.open("x", encoding="utf-8", newline="\n") as out:
        out.write(source)
    return path


def validate(path):
    """UTF-8 file ka syntax AST se jaancho; kabhi code na chalao.

    Durust syntax par True, syntax/encoding ki ghalti par False.
    Ghair-maujood ya na-qabil-e-rasai file ka OSError caller ko milega.
    Yeh sirf syntax jaanch hai, hifazat ya kaam ki durusti ki guarantee nahin.
    """
    path = Path(path)
    try:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (SyntaxError, UnicodeError, ValueError):
        return False
    return True


def selftest():
    """Aam, kinare aur nakaam raste aarzi directory mein jaancho."""
    import subprocess
    import sys

    assert list_templates() == ["basic"]
    names = list_templates()
    names.clear()
    assert list_templates() == ["basic"]
    with tempfile.TemporaryDirectory() as tmp:
        task = 'Matn """ aur \\ nayi satr\nUrdu: salam; import os'
        path = create("salam", task, directory=tmp)
        assert path.name == "salam.py" and validate(path)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        assert task in ast.get_docstring(tree)
        assert {n.name for n in tree.body if isinstance(n, ast.FunctionDef)} == {"kaam", "selftest"}
        result = subprocess.run([sys.executable, str(path), "--test"],
                                capture_output=True, text=True, timeout=10)
        assert result.returncode == 0, result.stderr
        assert "PASS" in result.stdout
        before = path.read_bytes()
        try:
            create("salam", "Doosra kaam", directory=tmp)
        except FileExistsError:
            pass
        else:
            raise AssertionError("purani file badal gayi")
        assert path.read_bytes() == before
        for bad in ("", "../escape", "a/b", "a-b", "class", "1skill", "a.py"):
            try:
                create(bad, "kaam", directory=tmp)
            except ValueError:
                pass
            else:
                raise AssertionError(bad)
        for bad in ("", "  ", "a\x00b"):
            try:
                create("bad", bad, directory=tmp)
            except ValueError:
                pass
            else:
                raise AssertionError("ghalat kaam qabool hua")
        for naam, kaam in ((None, "kaam"), ("naam", 3)):
            try:
                create(naam, kaam, directory=tmp)
            except TypeError:
                pass
            else:
                raise AssertionError("ghalat qisam qabool hui")
        broken = Path(tmp) / "broken.py"
        broken.write_text("def nope(:\n", encoding="utf-8")
        assert validate(broken) is False
        broken.write_bytes(b"\xff")
        assert validate(broken) is False
        inert = Path(tmp) / "inert.py"
        inert.write_text("raise RuntimeError('mat chalao')\n", encoding="utf-8")
        assert validate(inert) is True
        try:
            validate(Path(tmp) / "missing.py")
        except FileNotFoundError:
            pass
        else:
            raise AssertionError("gumshuda file qabool hui")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        selftest()
        print("PASS: Vazir Skill Writer v1")
    else:
        parser.print_help()
