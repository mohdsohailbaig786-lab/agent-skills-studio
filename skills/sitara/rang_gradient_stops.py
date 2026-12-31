"""RANG companion: positioned multi-stop gradient sampling (encoded sRGB).
Usage: python3 skills/sitara/rang_gradient_stops.py --data '{"stops":[[0,"#000"],[0.25,"#f00"],[1,"#fff"]],"positions":[0,0.25,0.5,1]}'
Tests: python3 skills/sitara/rang_gradient_stops.py --test
2..64 strictly increasing stops, endpoints exactly 0 and 1; 1..4096
sample positions in [0,1], arbitrary order and duplicates preserved.
RANG hex/RGB validation reused. Alpha is straight (not premultiplied),
with round-half-up byte interpolation; any alpha stop yields RGBA output.
Not linear-light/color-managed interpolation or accessibility certification.
Offline stdlib; no writes, no import-time I/O. Invalid input exits 2.
"""
Usage: python3 skills/sitara/rang_gradient_stops.py --data '{"stops":[[0,"#000"],[0.25,"#f00"],[1,"#fff"]],"positions":[0,0.25,0.5,1]}'
Tests: python3 skills/sitara/rang_gradient_stops.py --test
2..64 strictly increasing stops, endpoints exactly 0 and 1; 1..4096
sample positions in [0,1], arbitrary order and duplicates preserved.
RANG hex/RGB validation reused. Alpha is straight (not premultiplied),
with round-half-up byte interpolation; any alpha stop yields RGBA output.
Opt-in space="linear-sRGB" uses the sRGB transfer curve; alpha_mode="premultiplied"
avoids transparent-color halos. Defaults remain byte-compatible. Transparent
interior samples canonicalize RGB to zero in premultiplied mode; exact stops
retain their bytes. No ICC management or accessibility certification.
Offline stdlib; no writes, no import-time I/O. Invalid input exits 2.
"""
import argparse
import bisect
import importlib.util
import json
import math
from pathlib import Path
import unittest




def _rang():
    path = Path(__file__).resolve().parents[1] / "vazir/rang/vazir_rang.py"
    spec = importlib.util.spec_from_file_location("_gradient_rang", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module




def _position(value):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError("positions must be finite numbers in [0,1]")
    return value




def compute(stops, positions, space="encoded-sRGB", alpha_mode="straight"):
    if space not in ("encoded-sRGB", "linear-sRGB"):
        raise ValueError("space must be encoded-sRGB or linear-sRGB")
    if alpha_mode not in ("straight", "premultiplied"):
        raise ValueError("alpha_mode must be straight or premultiplied")
    if not isinstance(stops, list) or not 2 <= len(stops) <= 64:
        raise ValueError("2..64 stops required")
    if not isinstance(positions, list) or not 1 <= len(positions) <= 4096:
        raise ValueError("1..4096 sample positions required")
    rang = _rang()
    offsets, colors = [], []
    for stop in stops:
        if not isinstance(stop, (list, tuple)) or len(stop) != 2:
            raise ValueError("each stop needs position and color")
        offsets.append(_position(stop[0]))
        colors.append(rang.normalize_color(stop[1]))
    if offsets[0] != 0 or offsets[-1] != 1 or any(a >= b for a, b in zip(offsets, offsets[1:])):
        raise ValueError("stops must increase strictly from 0 to 1")
    samples = [_position(p) for p in positions]
    rgba = [rang.hex_to_rgba(c) for c in colors]
    alpha = any(len(c) == 9 for c in colors)
    rows = []
    for p in samples:
        i = min(bisect.bisect_right(offsets, p) - 1, len(offsets) - 2)
        t = (p - offsets[i]) / (offsets[i + 1] - offsets[i])
        left, right = rgba[i], rgba[i + 1]
        opacity = (left[3] * (1 - t) + right[3] * t) / 255
        def decode(c):
            c = c / 255
            return (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) if space == "linear-sRGB" else c
        def encode(c):
            if space == "linear-sRGB":
                c = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
            return max(0, min(255, math.floor(c * 255 + 0.5)))
        rgb = []
        for a, b in zip(left[:3], right[:3]):
            a, b = decode(a), decode(b)
            if alpha_mode == "premultiplied":
                value = (a * left[3] / 255 * (1 - t) + b * right[3] / 255 * t) / opacity if opacity else 0
            else:
                value = a * (1 - t) + b * t
            rgb.append(encode(value))
        channels = tuple(rgb) + (math.floor(opacity * 255 + 0.5),)
        # Preserve exact stop bytes, including invisible RGB at transparent stops.
        if t == 0:
            channels = left
        elif t == 1:
            channels = right
        color = rang.rgba_to_hex(channels) if alpha else rang.rgb_to_hex(channels[:3])
        rows.append({"position": p, "hex": color})
    return {"space": space, "alpha": alpha_mode, "samples": rows}




def selftest():
    class Tests(unittest.TestCase):
        def test_normal(self):
            r = compute([[0, "#000"], [0.25, "#f00"], [1, "#fff"]], [0, 0.25, 0.625, 1])
            self.assertEqual([s["hex"] for s in r["samples"]], ["#000000", "#ff0000", "#ff8080", "#ffffff"])
        def test_messy(self):
            stops = [[0, " #00000000 "], [1, [255, 255, 255]]]
            before = json.dumps(stops)
            r = compute(stops, [1, 0.5, 0, 0.5])
            self.assertEqual([s["hex"] for s in r["samples"]], ["#ffffffff", "#80808080", "#00000000", "#80808080"])
            self.assertEqual(json.dumps(stops), before)
        def test_interpolation_modes(self):
            stops = [[0, "#000"], [1, "#fff"]]
            self.assertEqual(compute(stops, [0.5], space="linear-sRGB")["samples"][0]["hex"], "#bcbcbc")
            faded = [[0, "#ff000000"], [1, "#0000ffff"]]
            for space in ("encoded-sRGB", "linear-sRGB"):
                r = compute(faded, [0, 0.5, 1], space, "premultiplied")
                self.assertEqual([s["hex"] for s in r["samples"]], ["#ff000000", "#0000ff80", "#0000ffff"])
            self.assertEqual(compute([[0,"#ff000000"],[1,"#00ff0000"]], [0.5], alpha_mode="premultiplied")["samples"][0]["hex"], "#00000000")
            for key in ("space", "alpha_mode"):
                for bad in (None, True, [], "unknown"):
                    with self.assertRaises(ValueError):
                        compute(stops, [0.5], **{key: bad})
        def test_adhura(self):
            good = [[0, "#000"], [1, "#fff"]]
            for stops, pos in [([], [0]), (good, []), (good, [True]), (good, [float("nan")]),
                               (good, [float("inf")]), (good, [-1]), (good, [1.1]),
                               ([[0, "#000"], [0, "#fff"]], [0]),
                               ([[0.1, "#000"], [1, "#fff"]], [0]),
                               ([[0, "red"], [1, "#fff"]], [0]),
                               ([[0, "#000"], [0.8, "#fff"], [0.7, "#000"], [1, "#fff"]], [0]),
                               (good, [0] * 4097), ([[0, "#000"]] * 65, [0])]:
                with self.assertRaises(ValueError):
                    compute(stops, pos)
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    if not result.wasSuccessful():
        raise AssertionError("RANG gradient stops selftest failed")




def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--data")
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    try:
        data = json.loads(args.data or "null")
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        print(json.dumps(compute(**data), allow_nan=False))
        return 0
    except (ValueError, TypeError) as exc:
        parser.exit(2, str(exc) + "\n")




if __name__ == "__main__":
    raise SystemExit(main())
