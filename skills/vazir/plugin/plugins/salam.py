"""Salam demo plugin (PLUGIN v1).

Purpose: greet one supplied name. Example: python3 salam.py '  Amina  '
Input: a nonempty string name; output: one greeting string on stdout.
Failure: ValueError/TypeError in run(); CLI exits 2 with a clear message.
Offline, Python standard library only; imports have no side effects.
Plugin contract: NAME, DESCRIPTION (one line), run(text) -> str.
Run deterministic normal, messy, incomplete and failure tests with --test.
Only install trusted Python plugins: loading a plugin executes its code.
"""

NAME = "salam"
DESCRIPTION = "Greet a person by name with Salam."


def run(text):
    if not isinstance(text, str):
        raise TypeError("name must be a string")
    name = " ".join(text.split())
    if not name:
        raise ValueError("name is required")
    return "Salam, " + name + "!"


def selftest():
    assert run("Amina") == "Salam, Amina!"
    assert run("  Ali\n  Khan\t") == "Salam, Ali Khan!"
    assert run("عائشہ") == "Salam, عائشہ!"
    for value, error in [("", ValueError), (" \n", ValueError), (None, TypeError), (23, TypeError)]:
        try:
            run(value)
        except error:
            pass
        else:
            raise AssertionError("invalid name accepted")
    print("salam selftest PASS")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument("text", nargs="?")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        try:
            print(run(args.text))
        except (ValueError, TypeError) as exc:
            parser.exit(2, "error: " + str(exc) + "\n")
