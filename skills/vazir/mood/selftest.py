"""MOOD v1 ke offline selftests; python selftest.py --test se chalao."""

import argparse

try:
    from .vazir_mood import selftest
except ImportError:
    from vazir_mood import selftest


def main():
    """Alag entry point se wahi arzi aur mehfooz jaanch chalao."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.parse_args()
    return 0 if selftest() else 1


if __name__ == "__main__":
    raise SystemExit(main())
