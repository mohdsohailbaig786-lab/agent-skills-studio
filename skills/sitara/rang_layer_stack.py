"""RANG companion: flatten a bottom-to-top color layer stack.
Usage: python3 skills/sitara/rang_layer_stack.py --data '{"layers":["#f00800", "#0000ff80"]}'
Tests: python3 skills/sitara/rang_layer_stack.py --test
Input: 0..64 RANG colors (#RGB/#RRGGBB/#RRGGBBAA or RGB byte lists).
Optional canvas defaults to transparent black. Output: final RGBA hex/bytes
and cumulative RGBA hex after each layer. Source-over compositing in encoded
sRGB, with no intermediate byte rounding; final bytes use round-half-up.
This is ordered compositing, not gradient interpolation or artistic blend
modes. No images, ICC management, contrast certification or linear light.
RANG parsing is reused lazily. Stdlib only; no network or state writes.
Optional opacities: one finite number 0..1 per layer, multiplying stored alpha
without byte quantization. None means all 1; canvas is unaffected. Zero hides
a layer but still validates its color. No group opacity or blend modes.
Imports do no I/O. Invalid data raises ValueError; CLI exits 2.
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import unittest

_RANG = None


def _rang():
    global _RANG
    if _RANG is None:
        path = Path(__file__).resolve().parents[1] / "vazir" / "rang" / "vazir_rang.py"
        spec = importlib.util.spec_from_file_location("_sitara_layer_rang", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _RANG = module
    return _RANG


def compute(layers, canvas="#00000000", opacities=None):
    if not isinstance(layers, list) or len(layers) > 64:
        raise ValueError("layers must be a list of 0..64 colors")
    if opacities is None:
        opacities = [1] * len(layers)
    if (not isinstance(opacities, list) or len(opacities) != len(layers)
            or any(type(n) not in (int, float) or not 0 <= n <= 1
                   or not math.isfinite(n) for n in opacities)):
        raise ValueError("opacities must match layers with finite numbers 0..1")
    rang = _rang()
    colors = [rang.hex_to_rgba(rang.normalize_color(c)) for c in layers]
    base = rang.hex_to_rgba(rang.normalize_color(canvas))
    alpha = base[3] / 255
    premul = [c / 255 * alpha for c in base[:3]]

    def snapshot():
        rgb = [min(255, max(0, int(c / alpha * 255 + 0.5)))
               for c in premul] if alpha else [0, 0, 0]
        rgba = rgb + [min(255, max(0, int(alpha * 255 + 0.5)))]
        return rgba, rang.rgba_to_hex(rgba)

    stages = []
    for color, opacity in zip(colors, opacities):
        a = color[3] / 255 * opacity
        premul = [color[i] / 255 * a + premul[i] * (1 - a) for i in range(3)]
        alpha = a + alpha * (1 - a)
        stages.append(snapshot()[1])
    rgba, result = snapshot()
    return {"hex": result, "rgba": rgba, "layer_count": len(colors),
            "stages": stages, "order": "bottom-to-top", "space": "encoded-sRGB"}


def selftest():
    import contextlib
    import copy
    import io

    class Tests(unittest.TestCase):
        def test_normal(self):
            self.assertEqual(compute(["#ff000080"], "#fff")["hex"], "#ff7f7fff")
            self.assertEqual(compute(["#f00", "#0000ff80"])["hex"], "#7f0080ff")
            self.assertEqual(compute(["#0000ff80", "#f00"])["hex"], "#ff0000ff")
            self.assertEqual(compute(["#ff000080", "#0000ff80"])["rgba"], [85, 0, 170, 192])
            self.assertEqual(compute(["#f00", "#fff"])["stages"], ["#ff0000ff", "#ffffffff"])
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--data", '{"layers":["#000"]}']), 0)
            self.assertEqual(json.loads(out.getvalue())["hex"], "#000000ff")

        def test_messy(self):
            data = [" #Ff000000 ", [0, 255, 0], "#aabbcc00"]
            before = copy.deepcopy(data)
            self.assertEqual(compute(data)["hex"], "#00ff00ff")
            self.assertEqual(data, before)
            self.assertEqual(compute([])["hex"], "#00000000")
            self.assertEqual(compute([], "#ff000000")["hex"], "#00000000")
            self.assertEqual(compute([], "#abc")["hex"], "#aabbccff")
            self.assertEqual(compute(["#ffffff01"] * 64)["rgba"][:3], [255, 255, 255])

        def test_opacities(self):
            layers = ["#f00", "#00f"]
            opacity = [1, 0.5]
            before = copy.deepcopy((layers, opacity))
            self.assertEqual(compute(layers, opacities=opacity)["hex"], "#800080ff")
            self.assertEqual((layers, opacity), before)
            self.assertEqual(compute(layers), compute(layers, opacities=[1, 1]))
            self.assertEqual(compute(layers, "#fff", [0, 0])["hex"], "#ffffffff")
            self.assertEqual(compute(["#ff000080"], opacities=[0.5])["rgba"], [255, 0, 0, 64])
            self.assertEqual(compute(["#ffffff01"] * 64, opacities=[0.5] * 64)["rgba"], [255, 255, 255, 30])
            self.assertEqual(compute([], opacities=[]), compute([]))
            self.assertEqual(compute(["#f00"], opacities=[0])["hex"], "#00000000")
            for bad in ([], [1, 1], [True], ["0.5"], [None], [-0.1], [1.1],
                        [float("nan")], [float("inf")], {}, "1", (1,)):
                with self.assertRaises(ValueError):
                    compute(["#fff"], opacities=bad)
            with self.assertRaises(ValueError):
                compute(["bad"], opacities=[0])
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--data", '{"layers":["#f00"],"opacities":[0.5]}']), 0)
            self.assertEqual(json.loads(out.getvalue())["hex"], "#ff000080")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                main(["--data", '{"layers":["#fff"],"opacities":[true]}'])
            self.assertEqual(cm.exception.code, 2)

        def test_adhura(self):
            for bad in (None, "#fff", {}, ["#fff"] * 65, ["bad"], [[True, 0, 0]], [123]):
                with self.assertRaises((ValueError, TypeError)):
                    compute(bad)
            for bad in (None, "red", [0, 0], [256, 0, 0]):
                with self.assertRaises((ValueError, TypeError)):
                    compute([], bad)
            for payload in ('{}', '[]', '{"layers":[],"unknown":1}', 'null', '{bad'):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                    main(["--data", payload])
                self.assertEqual(cm.exception.code, 2)

    return unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--data", help="JSON object with layers, optional canvas and opacities")
    args = parser.parse_args(argv)
    if args.test:
        return 0 if selftest() else 1
    try:
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        print(json.dumps(compute(**data), allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
