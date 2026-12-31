"""Audit Unicode-equivalent labels without rewriting or disclosing their text.

Original Shaheen companion, standard library only. Not slugging, translation,
visual-confusable detection, locale collation, or identifier authorization.
Python: audit(["caf\u00e9", "cafe\u0301"], form="NFC", casefold=False).
CLI stdin: {"labels": ["A", "a"], "casefold": true}; --test runs offline tests.
Exit 0: no distinct-label collisions; 1: collisions; 2: invalid request.
Only indexes/counts are emitted, never labels or normalized keys. No file writes.
"""
import argparse
import json
import subprocess
import sys
import unicodedata
import unittest

MAX_LABELS = 1024
MAX_CODEPOINTS = 100000
MAX_STDIN = 2000000
FORMS = ("NFC", "NFD", "NFKC", "NFKD")


def audit(labels, form="NFC", casefold=False):
    """Return stable index groups for distinct labels equal under chosen rules.

    Exact repeats alone are duplicates, not normalization collisions. When a
    collision exists, its group includes all repeats at their original indexes.
    Empty labels are valid. Whitespace/punctuation are never stripped. Offsets
    are list indexes, not byte/character offsets. Compatibility normalization
    and case folding are explicit opt-ins, never a claim of linguistic equality.
    """
    if not isinstance(labels, list) or len(labels) > MAX_LABELS:
        raise ValueError("labels must be a list of at most 1024 strings")
    if not isinstance(form, str) or form not in FORMS:
        raise ValueError("form must be NFC, NFD, NFKC or NFKD")
    if type(casefold) is not bool:
        raise ValueError("casefold must be boolean")
    total = 0
    for label in labels:
        if not isinstance(label, str):
            raise ValueError("each label must be a string")
        total += len(label)
        if total > MAX_CODEPOINTS:
            raise ValueError("total label length exceeds 100000 code points")
        if any(0xD800 <= ord(c) <= 0xDFFF for c in label):
            raise ValueError("surrogate code points are not accepted")
    groups, changed = {}, []
    for index, label in enumerate(labels):
        key = unicodedata.normalize(form, label)
        if casefold:
            key = unicodedata.normalize(form, key.casefold())
        if key != label:
            changed.append(index)
        groups.setdefault(key, []).append(index)
    collisions = []
    for indexes in groups.values():
        distinct = len({labels[i] for i in indexes})
        if distinct > 1:
            collisions.append({"indexes": indexes, "distinct_labels": distinct})
    return {"ok": not collisions, "form": form, "casefold": casefold,
            "unicode_version": unicodedata.unidata_version,
            "label_count": len(labels), "changed_indexes": changed,
            "collisions": collisions}


def run(payload):
    if not isinstance(payload, dict) or "labels" not in payload:
        raise ValueError("expected an object with labels")
    if set(payload) - {"labels", "form", "casefold"}:
        raise ValueError("unknown request field")
    return audit(payload["labels"], payload.get("form", "NFC"),
                 payload.get("casefold", False))


class Tests(unittest.TestCase):
    def test_canonical(self):
        result = audit(["caf\u00e9", "cafe\u0301", "caf\u00e9", "other"])
        self.assertEqual(result["collisions"],
                         [{"indexes": [0, 1, 2], "distinct_labels": 2}])
        self.assertEqual(result["changed_indexes"], [1])
        self.assertFalse(result["ok"])

    def test_exact_repeats(self):
        self.assertEqual(audit(["x", "x", ""]) ["collisions"], [])
        self.assertTrue(audit([])["ok"])
        self.assertEqual(audit([])["label_count"], 0)

    def test_compatibility_opt_in(self):
        labels = ["A", "\uff21", "fi", "\ufb01", "1", "\u2460"]
        self.assertTrue(audit(labels)["ok"])
        self.assertEqual([c["indexes"] for c in audit(labels, "NFKC")["collisions"]],
                         [[0, 1], [2, 3], [4, 5]])

    def test_casefold_opt_in(self):
        labels = ["Stra\u00dfe", "STRASSE", "strasse"]
        self.assertTrue(audit(labels)["ok"])
        result = audit(labels, casefold=True)
        self.assertEqual(result["collisions"][0]["indexes"], [0, 1, 2])
        self.assertEqual(result["changed_indexes"], [0, 1])

    def test_all_forms(self):
        for form in FORMS:
            with self.subTest(form=form):
                self.assertFalse(audit(["\u00c5", "A\u030a"], form)["ok"])
        self.assertEqual(audit(["\u00e9"], "NFD")["changed_indexes"], [0])

    def test_canonical_reordering_and_hangul(self):
        self.assertFalse(audit(["a\u0315\u0300", "a\u0300\u0315"])["ok"])
        self.assertFalse(audit(["\uac00", "\u1100\u1161"])["ok"])

    def test_no_visual_or_locale_claims(self):
        self.assertTrue(audit(["a", "\u0430", "a ", "a-", "\u200ba"])["ok"])
        self.assertTrue(audit(["i", "\u0131"], casefold=True)["ok"])
        self.assertTrue(audit(["\u0633\u0644\u0627\u0645", "\u0928\u092e\u0938\u094d\u0924\u0947", "\U0001f600"])["ok"])

    def test_stable_group_order(self):
        self.assertEqual([c["indexes"] for c in
                          audit(["B", "A", "a", "b"], casefold=True)["collisions"]],
                         [[0, 3], [1, 2]])

    def test_privacy_and_no_mutation(self):
        labels = ["PRIVATE_LABEL", "private_label"]
        before = labels[:]
        encoded = json.dumps(audit(labels, casefold=True))
        self.assertNotIn("PRIVATE_LABEL", encoded)
        self.assertNotIn("private_label", encoded)
        self.assertEqual(labels, before)
        self.assertEqual(audit(["\x00", "\x00"])["changed_indexes"], [])

    def test_validation(self):
        for labels in (None, "abc", {}, [1], [True], [None], ["\ud800"]):
            with self.subTest(labels_type=type(labels).__name__):
                with self.assertRaises(ValueError):
                    audit(labels)
        for form in (None, "nfc", "BAD", [], True):
            with self.assertRaises(ValueError):
                audit([], form)
        for flag in (0, 1, "yes", None, []):
            with self.assertRaises(ValueError):
                audit([], casefold=flag)
        for payload in ([], {}, {"labels": [], "extra": 1}):
            with self.assertRaises(ValueError):
                run(payload)

    def test_bounds(self):
        self.assertTrue(audit([""] * MAX_LABELS)["ok"])
        self.assertTrue(audit(["x" * MAX_CODEPOINTS])["ok"])
        for labels in ([""] * (MAX_LABELS + 1), ["x" * MAX_CODEPOINTS, "x"]):
            with self.assertRaises(ValueError):
                audit(labels)

    def test_cli(self):
        cases = [('{"labels":["A","a"],"casefold":true}', 1),
                 ('{"labels":["A","a"]}', 0),
                 ('{"labels":[]}', 0), ('{bad', 2),
                 ('{"labels":["PRIVATE"],"form":"PRIVATE"}', 2),
                 ('{"labels":[],"unknown":true}', 2)]
        for text, expected in cases:
            result = subprocess.run([sys.executable, __file__], input=text,
                                    text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, expected, result.stderr)
            if expected < 2:
                self.assertIsInstance(json.loads(result.stdout)["collisions"], list)
            else:
                self.assertEqual(result.stdout, "")
                self.assertNotIn("PRIVATE", result.stderr)
        result = subprocess.run([sys.executable, __file__],
                                input=" " * (MAX_STDIN + 1), text=True,
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 2)


def selftest():
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not result.wasSuccessful():
        raise AssertionError("Unicode collision selftests failed")
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args(argv)
    if args.test:
        selftest()
        print("PASS language_unicode_collisions")
        return 0
    try:
        text = sys.stdin.read(MAX_STDIN + 1)
        if len(text) > MAX_STDIN:
            raise ValueError("request exceeds input limit")
        result = run(json.loads(text))
    except (ValueError, TypeError, RecursionError, UnicodeError):
        print("Invalid request: expected bounded labels, form and boolean casefold",
              file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
