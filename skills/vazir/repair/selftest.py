"""REPAIR ke alag selftest entry point ko chalao."""
import sys
from vazir_repair import selftest

if __name__ == "__main__":
    if sys.argv[1:] != ["--test"]:
        raise SystemExit("Sirf --test istemal karein")
    selftest()
