"""RANG v1: base rang ki palette, hex/RGB tabdeeli aur parhne layak matn.

Misaal: python3 skills/vazir/rang/vazir_rang.py --data '{"base":"#369"}'
Jaanch: python3 skills/vazir/rang/vazir_rang.py --test
Dakhla: base #RGB/#RRGGBB ya teen 0..255 integers; scheme complementary,
analogous, triadic ya monochromatic. Nateeja: JSON palette aur siyah/safed
matn ka behtar intikhab. contrast_check(foreground, background) AA/AAA batata hai.
Ghalat dakhla ValueError; CLI error par exit 2. Koi file ya network I/O nahin,
siwaye pehli contrast call par repo ka maujooda Sitara module parhne ke.
Sirf stdlib. Alpha, named colors aur mukammal accessibility audit shamil nahin.
Duplicate jaanch: img_palette.py tasveer ke rang ginta hai, base palette nahin.
color_contrast.py ka WCAG hisaab dobara likhne ke bajaye yahan reuse hota hai.
"""

import argparse
import colorsys
import importlib.util
import json
from pathlib import Path
import re

__version__ = "1.0.0"
_CONTRAST = None


def hex_to_rgb(value):
    """Teen ya chhe hex digits ko sakht jaanch ke baad RGB tuple banao."""
    if not isinstance(value, str):
        raise ValueError("hex rang #RGB ya #RRGGBB hona chahiye")
    value = value.strip()
    if not re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", value):
        raise ValueError("hex rang #RGB ya #RRGGBB hona chahiye")
    digits = value[1:]
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    """RGB ke teen asli integers ko chhote huroof wale hex mein badlo."""
    if (not isinstance(rgb, (tuple, list)) or len(rgb) != 3
            or any(type(c) is not int or not 0 <= c <= 255 for c in rgb)):
        raise ValueError("RGB mein teen integers 0..255 chahiye")
    return "#%02x%02x%02x" % tuple(rgb)


def normalize_color(color):
    """Hex ya RGB dakhle se ek musalsal #rrggbb rang do."""
    return rgb_to_hex(hex_to_rgb(color) if isinstance(color, str) else color)


def contrast_check(foreground, background):
    """Maujooda Sitara WCAG jaanch reuse karo; opaque sRGB hi qabool hai."""
    global _CONTRAST
    fg, bg = normalize_color(foreground), normalize_color(background)
    if _CONTRAST is None:
        path = Path(__file__).resolve().parents[2] / "sitara" / "color_contrast.py"
        spec = importlib.util.spec_from_file_location("_rang_sitara_contrast", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _CONTRAST = module.compute
    return _CONTRAST(fg, bg)


def text_color(background):
    """Siyah aur safed mein zyada contrast wala matn chuno; barabari par siyah."""
    bg = normalize_color(background)
    choices = [(color, contrast_check(color, bg))
               for color in ("#000000", "#ffffff")]
    color, report = max(choices, key=lambda pair: pair[1]["ratio"])
    return {"background": bg, "foreground": color, **report}


def palette(base, scheme="complementary"):
    """Base pehla rakho; HLS hue se harmony ya tay shuda lightness se shades do."""
    base = normalize_color(base)
    if not isinstance(scheme, str) or scheme not in (
            "complementary", "analogous", "triadic", "monochromatic"):
        raise ValueError("scheme complementary/analogous/triadic/monochromatic chahiye")
    h, light, sat = colorsys.rgb_to_hls(*(v / 255 for v in hex_to_rgb(base)))
    if scheme == "monochromatic":
        variants = [(h, level, sat) for level in (0.15, 0.35, 0.65, 0.85)]
    else:
        offsets = {"complementary": (0.5,), "analogous": (-1/12, 1/12),
                   "triadic": (1/3, 2/3)}[scheme]
        variants = [((h + offset) % 1, light, sat) for offset in offsets]
    colors = [base]
    for hue, level, saturation in variants:
        color = rgb_to_hex(tuple(round(v * 255) for v in
                                 colorsys.hls_to_rgb(hue, level, saturation)))
        if color not in colors:
            colors.append(color)
    return colors


def compute(base, scheme="complementary"):
    """Palette ke har rang ka RGB aur behtar matn JSON ke liye jama karo."""
    colors = palette(base, scheme)
    return {"version": __version__, "base": colors[0], "scheme": scheme,
            "colors": [{"hex": c, "rgb": list(hex_to_rgb(c)),
                        "text": text_color(c)} for c in colors]}


def selftest():
    """Normal, gande aur adhure dakhle ki offline regression jaanch chalao."""
    import unittest

    class Cases(unittest.TestCase):
        def test_conversion(self):
            self.assertEqual(hex_to_rgb(" #aBc "), (170, 187, 204))
            for rgb in ((0, 0, 0), (255, 255, 255), (1, 128, 254)):
                self.assertEqual(hex_to_rgb(rgb_to_hex(rgb)), rgb)
            for n in range(256):
                self.assertEqual(hex_to_rgb(rgb_to_hex([n, 255-n, n])), (n, 255-n, n))

        def test_palette(self):
            self.assertEqual(palette("#f00"), ["#ff0000", "#00ffff"])
            self.assertEqual(palette("#f00", "triadic"),
                             ["#ff0000", "#00ff00", "#0000ff"])
            self.assertEqual(palette("#000"), ["#000000"])
            self.assertEqual(palette("#fff"), ["#ffffff"])
            self.assertEqual(len(palette("#369", "analogous")), 3)
            for scheme in ("analogous", "triadic", "monochromatic"):
                a = palette([51, 102, 153], scheme)
                self.assertEqual(a[0], "#336699")
                self.assertEqual(a, palette("#369", scheme))
                self.assertEqual(len(a), len(set(a)))
                for c in a:
                    self.assertEqual(normalize_color(c), c)

        def test_contrast(self):
            self.assertEqual(contrast_check("#000", "#fff")["ratio"], 21)
            self.assertEqual(contrast_check("#123", "#123")["ratio"], 1)
            self.assertFalse(contrast_check("#fff", "#fff")["AA_normal"])
            self.assertEqual(text_color("#fff")["foreground"], "#000000")
            self.assertEqual(text_color("#000")["foreground"], "#ffffff")
            self.assertEqual(contrast_check("#369", "#abc"), contrast_check("#abc", "#369"))
            for n in range(256):
                self.assertTrue(text_color([n, n, n])["AA_normal"])
            result = compute("#369")
            self.assertEqual(len(result["colors"]), 2)
            json.dumps(result, allow_nan=False)

        def test_invalid(self):
            for bad in (None, 1, True, "", "red", "123456", "#abcd", "#ggg",
                        "#12345678", [], [1, 2], [True, 0, 0], [0., 0, 0],
                        [-1, 0, 0], [256, 0, 0], {"r": 1}, [0, 0, float("nan")]):
                with self.subTest(bad=repr(bad)):
                    with self.assertRaises(ValueError):
                        normalize_color(bad)
            for bad in ("unknown", None, [], 1):
                with self.assertRaises(ValueError):
                    palette("#123", bad)
            with self.assertRaises(ValueError):
                contrast_check("#fff", "bad")

    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Cases))
    return result.wasSuccessful()


def main(argv=None):
    """CLI se test ya JSON dakhla lo; ghalati par wazeh nonzero nateeja do."""
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--data", help='JSON: {"base":"#369","scheme":"triadic"}')
    args = parser.parse_args(argv)
    if args.test:
        return 0 if selftest() else 1
    try:
        data = json.loads(args.data)
        if not isinstance(data, dict):
            raise ValueError("JSON object chahiye")
        print(json.dumps(compute(**data), allow_nan=False))
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
