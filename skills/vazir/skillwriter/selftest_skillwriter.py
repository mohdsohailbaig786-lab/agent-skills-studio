"""Skill Writer v1 ki alag offline jaanch.

Chalao: python skills/vazir/skillwriter/selftest_skillwriter.py --test
Input nahin; kamyabi par PASS, nakaami par exception aur ghair-sifr exit.
Koi network nahin; tamam bani files aarzi jagah par rehti hain.
"""

import argparse
import importlib.util
from pathlib import Path


def selftest():
    """Saath wale module ki tamam aam aur nakaam jaanchein chalao."""
    path = Path(__file__).with_name("vazir_skillwriter.py")
    spec = importlib.util.spec_from_file_location("vazir_skillwriter_v1_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.__version__ == "1.0.0"
    assert module.selftest() is True
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        selftest()
        print("PASS: skillwriter standalone selftest")
    else:
        parser.print_help()
