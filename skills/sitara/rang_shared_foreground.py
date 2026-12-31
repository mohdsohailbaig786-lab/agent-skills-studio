"""RANG companion: aik foreground ko tamam supplied surfaces par rank karo.

Usage: python3 skills/sitara/rang_shared_foreground.py --data '{"candidates":["#000","#fff"],"backgrounds":["#fff","#eee"]}'
Tests: python3 skills/sitara/rang_shared_foreground.py --test
Optional background_levels: one AA/AAA normal/large level per surface, in order.
Example: add "background_levels":["AA_large","AA_normal"] to --data.
Mixed display/body surfaces use different requirements; legacy output unchanged
when omitted. Ranking still uses raw worst ratio, not normalized headroom.
Inputs: 1..64 candidates, 1..64 backgrounds; level AA_normal (default),
AA_large, AAA_normal, AAA_large. RANG ke hex/RGB/alpha inputs reuse hote hain.
Output: worst-surface contrast ranking, selected input index, per-surface
failures aur feasible flag. Barabari par pehla candidate; infeasible par bhi
best effort wazeh false hota hai. Yeh palette generation ya pair matrix nahin.
Alpha RANG ki tarah white canvas par composite hota hai. Supplied surfaces
only: gradient interiors, visual appearance ya full accessibility audit nahin.
No network, dependencies, file writes or import-time I/O. RANG source sirf
compute/selftest call par load hota hai. Invalid input -> ValueError / CLI exit 2.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import unittest

_RANG = None
_LEVELS = ("AA_normal", "AA_large", "AAA_normal", "AAA_large")


def _rang():
    global _RANG
    if _RANG is None:
        path = Path(__file__).resolve().parents[1] / "vazir" / "rang" / "vazir_rang.py"
        spec = importlib.util.spec_from_file_location("_sitara_shared_rang", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _RANG = module
    return _RANG


def compute(candidates, backgrounds, level="AA_normal", background_levels=None):
    if not isinstance(level, str) or level not in _LEVELS:
        raise ValueError("unknown WCAG level")
    for values in (candidates, backgrounds):
        if not isinstance(values, list) or not 1 <= len(values) <= 64:
            raise ValueError("each color list needs 1..64 values")
    if background_levels is not None:
        if (not isinstance(background_levels, list) or len(background_levels) != len(backgrounds)
                or any(not isinstance(x, str) or x not in _LEVELS for x in background_levels)):
            raise ValueError("background_levels must match surfaces with valid WCAG levels")
    levels = list(background_levels) if background_levels is not None else [level] * len(backgrounds)
    rang = _rang()
    candidates = [rang.normalize_color(c) for c in candidates]
    backgrounds = [rang.normalize_color(c) for c in backgrounds]
    ranking = []
    for index, color in enumerate(candidates):
        reports = [rang.contrast_check(color, bg) for bg in backgrounds]
        worst = min(range(len(reports)), key=lambda i: reports[i]["ratio"])
        failed = [i for i, report in enumerate(reports) if not report[levels[i]]]
        ranking.append({"candidate_index": index, "foreground": color,
                        "worst_ratio": reports[worst]["ratio"],
                        "worst_background_index": worst,
                        "failed_background_indices": failed,
                        "feasible": not failed})
    ranking.sort(key=lambda row: (not row["feasible"], -row["worst_ratio"], row["candidate_index"]))
    result = {"level": level, "backgrounds": backgrounds,
            "selected": dict(ranking[0]), "ranking": ranking,
            "ratio_precision": 6, "tie_break": "input order after rounded worst ratio"}

    if background_levels is not None:
        result["background_levels"] = levels
    return result


def selftest():
    class Cases(unittest.TestCase):
        def test_normal(self):
            result = compute(["#fff", "#000"], ["#fff", "#eee"])
            self.assertEqual(result["selected"]["candidate_index"], 1)
            self.assertTrue(result["selected"]["feasible"])
            self.assertEqual(result["selected"]["failed_background_indices"], [])
            self.assertEqual(result["selected"]["worst_background_index"], 1)

        def test_messy(self):
            result = compute([" #FFF ", [0, 0, 0]], ["#000", "#fff"], "AAA_normal")
            self.assertFalse(result["selected"]["feasible"])
            self.assertEqual(result["selected"]["candidate_index"], 0)
            self.assertEqual(result["selected"]["failed_background_indices"], [1])
            self.assertEqual(compute(["#ffffff00"], ["#000"])["selected"]["worst_ratio"], 1)
            for level in _LEVELS:
                self.assertTrue(compute(["#000"], ["#fff"], level)["selected"]["feasible"])
            source = ["#fff", "#000"]
            compute(source, ["#fff"])
            self.assertEqual(source, ["#fff", "#000"])

        def test_surface_levels(self):
            import copy
            colors, surfaces = ["#777"], ["#fff", "#fff"]
            levels = ["AA_large", "AA_normal"]
            before = copy.deepcopy((colors, surfaces, levels))
            result = compute(colors, surfaces, background_levels=levels)
            self.assertEqual(result["selected"]["failed_background_indices"], [1])
            self.assertFalse(result["selected"]["feasible"])
            self.assertEqual(result["background_levels"], levels)
            self.assertEqual((colors, surfaces, levels), before)
            result["background_levels"][0] = "changed"
            self.assertEqual(levels[0], "AA_large")
            self.assertNotIn("background_levels", compute(colors, surfaces))
            for bad in ([], ["AA_large"], ["AA_large", "bad"], "AA_large", [True, None]):
                with self.assertRaises(ValueError):
                    compute(colors, surfaces, background_levels=bad)
            uniform = compute(colors, surfaces, background_levels=["AA_normal"] * 2)
            legacy = compute(colors, surfaces)
            uniform.pop("background_levels")
            self.assertEqual(uniform, legacy)

        def test_adhura(self):
            for args in (([], ["#fff"]), (["#000"], []), ("#000", ["#fff"]),
                         ([True], ["#fff"]), (["bad"], ["#fff"]),
                         (["#000"] * 65, ["#fff"]), (["#000"], ["#fff"], "bad")):
                with self.assertRaises(ValueError):
                    compute(*args)
            self.assertEqual(len(compute(["#000"] * 64, ["#fff"])["ranking"]), 64)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Cases))
    if not result.wasSuccessful():
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--data")
    args = parser.parse_args()
    if args.test:
        selftest()
        return
    try:
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        print(json.dumps(compute(**data), allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
