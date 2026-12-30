"""SOCH ka alag offline selftest; --test se chalayein."""

from vazir_soch import selftest


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.parse_args()
    selftest()
    
