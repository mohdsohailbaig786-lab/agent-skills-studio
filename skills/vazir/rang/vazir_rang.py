"""RANG v2: base rang ki palette, hex/RGB tabdeeli aur parhne layak matn.

Misaal: python3 skills/vazir/rang/vazir_rang.py --data '{"base":"#369"}'
Jaanch: python3 skills/vazir/rang/vazir_rang.py --test
Dakhla: base #RGB/#RRGGBB ya teen 0..255 integers; scheme complementary,
analogous, triadic ya monochromatic. Nateeja: JSON palette aur siyah/safed
matn ka behtar intikhab. contrast_check(foreground, background) AA/AAA batata hai.
Ghalat dakhla ValueError; CLI error par exit 2. Koi file ya network I/O nahin,
siwaye pehli contrast call par repo ka maujooda Sitara module parhne ke.
Sirf stdlib. #RRGGBBAA alpha sambhalta hai; named colors shamil nahin.
Gradient: compute(base, end="#fff", steps=5); dono siray shamil hain.
Alpha contrast safed canvas par composite hota hai; audit mukammal nahin.
hex_to_rgb RGB hi deta hai; alpha ke liye hex_to_rgba istemal karo.
Duplicate jaanch: img_palette.py tasveer ke rang ginta hai, base palette nahin.
color_contrast.py ka WCAG hisaab dobara likhne ke bajaye yahan reuse hota hai.
"""

import argparse
import colorsys
import importlib.util
import json
from pathlib import Path
import re

__version__ = "2.0.0"
_CONTRAST = None


def hex_to_rgba(value):
    """#RGB, #RRGGBB ya #RRGGBBAA se chaar byte do; na diya alpha 255 hai."""
    if not isinstance(value, str):
        raise ValueError("hex rang #RGB, #RRGGBB ya #RRGGBBAA chahiye")
    value = value.strip()
    if not re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})", value):
        raise ValueError("hex rang #RGB, #RRGGBB ya #RRGGBBAA chahiye")
    digits = value[1:]
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    if len(digits) == 6:
        digits += "ff"
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4, 6))


def hex_to_rgb(value):
    """Purana teen-byte RGB nateeja do; alpha alag hex_to_rgba mein milta hai."""
    return hex_to_rgba(value)[:3]


def rgba_to_hex(rgba):
    """Chaar asli byte se #rrggbbaa banao; alpha aakhir mein hai."""
    if (not isinstance(rgba, (tuple, list)) or len(rgba) != 4
            or any(type(c) is not int or not 0 <= c <= 255 for c in rgba)):
        raise ValueError("RGBA mein chaar integers 0..255 chahiye")
    return "#%02x%02x%02x%02x" % tuple(rgba)


def rgb_to_hex(rgb):
    """RGB ke teen asli integers ko chhote huroof wale hex mein badlo."""
    if (not isinstance(rgb, (tuple, list)) or len(rgb) != 3
            or any(type(c) is not int or not 0 <= c <= 255 for c in rgb)):
        raise ValueError("RGB mein teen integers 0..255 chahiye")
    return "#%02x%02x%02x" % tuple(rgb)


def normalize_color(color):
    """Hex ya RGB ko saaf karo; diya hua aath-digit alpha mehfooz rakho."""
    if isinstance(color, str):
        rgba = hex_to_rgba(color)
        return rgba_to_hex(rgba) if len(color.strip()) == 9 else rgb_to_hex(rgba[:3])
    return rgb_to_hex(color)


def composite(foreground, background="#ffffff"):
    """Alpha ko opaque pasmanzar par milao; aadha byte upar round hota hai."""
    fg = hex_to_rgba(normalize_color(foreground))
    bg = hex_to_rgba(normalize_color(background))
    if bg[3] != 255:
        raise ValueError("composite ka pasmanzar opaque chahiye")
    a = fg[3]
    return rgb_to_hex(tuple((fg[i] * a + bg[i] * (255-a) + 127) // 255
                            for i in range(3)))


def temperature(color):
    """Hue [0,90) ya [270,360) warm, baqi cool; grey neutral hai."""
    rgb = hex_to_rgb(normalize_color(color))
    h, s, _ = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    if s == 0:
        return "neutral"
    return "warm" if h * 360 < 90 or h * 360 >= 270 else "cool"


def gradient(start, end, steps=5):
    """Seedhe sRGB byte milao; steps mein dono siray, alpha bhi saath badalta hai."""
    if type(steps) is not int or not 2 <= steps <= 4096:
        raise ValueError("steps integer 2..4096 chahiye")
    start, end = normalize_color(start), normalize_color(end)
    a, b = hex_to_rgba(start), hex_to_rgba(end)
    alpha = len(start) == 9 or len(end) == 9
    count = 4 if alpha else 3
    n = steps - 1
    colors = [tuple((a[j]*(n-i) + b[j]*i + n//2)//n for j in range(count))
              for i in range(steps)]
    return [(rgba_to_hex(c) if alpha else rgb_to_hex(c)) for c in colors]


def contrast_check(foreground, background):
    """Sitara WCAG reuse karo; background safed par, foreground us par milao."""
    global _CONTRAST
    fg, bg = normalize_color(foreground), normalize_color(background)
    if _CONTRAST is None:
        path = Path(__file__).resolve().parents[2] / "sitara" / "color_contrast.py"
        spec = importlib.util.spec_from_file_location("_rang_sitara_contrast", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _CONTRAST = module.compute
    bg = composite(bg)
    fg = composite(fg, bg)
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
    alpha = base[-2:] if len(base) == 9 else ""
    colors = [base]
    for hue, level, saturation in variants:
        color = rgb_to_hex(tuple(round(v * 255) for v in
                                 colorsys.hls_to_rgb(hue, level, saturation)))
        color += alpha
        if color not in colors:
            colors.append(color)
    return colors


def compute(base, scheme="complementary", end=None, steps=5):
    """Purani palette ya end ke saath gradient aur rang ki garmi JSON mein do."""
    colors = palette(base, scheme) if end is None else gradient(base, end, steps)
    rows = []
    for c in colors:
        row = {"hex": c, "rgb": list(hex_to_rgb(c)), "text": text_color(c),
               "temperature": temperature(c)}
        if len(c) == 9:
            row["alpha"] = hex_to_rgba(c)[3] / 255
            row["rgba"] = list(hex_to_rgba(c))
        rows.append(row)
    return {"version": __version__, "base": colors[0],
            "scheme": scheme if end is None else "gradient", "colors": rows}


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

        def test_gradient(self):
            self.assertEqual(gradient("#000", "#fff", 3),
                             ["#000000", "#808080", "#ffffff"])
            self.assertEqual(gradient("#f00", "#00f", 3),
                             ["#ff0000", "#800080", "#0000ff"])
            self.assertEqual(gradient("#123", "#123", 2), ["#112233"] * 2)
            self.assertEqual(compute("#000", end="#fff", steps=3)["scheme"], "gradient")
            for bad in (True, 1, 0, -1, 2.5, "3", None, 4097):
                with self.assertRaises(ValueError):
                    gradient("#000", "#fff", bad)

        def test_alpha(self):
            self.assertEqual(hex_to_rgba(" #3699FF80 "), (54, 153, 255, 128))
            self.assertEqual(normalize_color("#3699FF80"), "#3699ff80")
            self.assertEqual(hex_to_rgb("#3699FF80"), (54, 153, 255))
            self.assertEqual(composite("#00000000"), "#ffffff")
            self.assertEqual(composite("#00000080"), "#7f7f7f")
            self.assertEqual(composite("#3699ffff"), "#3699ff")
            self.assertEqual(gradient("#00000000", "#ffffffff", 3),
                             ["#00000000", "#80808080", "#ffffffff"])
            self.assertEqual(palette("#ff000080"), ["#ff000080", "#00ffff80"])
            self.assertEqual(contrast_check("#00000000", "#fff")["ratio"], 1)
            self.assertEqual(compute("#3699ff80")["colors"][0]["alpha"], 128/255)
            for bad in ("#1234567g", "#1234", "#123456789"):
                with self.assertRaises(ValueError):
                    hex_to_rgba(bad)
            for bad in ([0, 0, 0], [True, 0, 0, 0], [0, 0, 0, 256]):
                with self.assertRaises(ValueError):
                    rgba_to_hex(bad)

        def test_warm_cool(self):
            for c in ("#f00", "#ff0", "#f80"):
                self.assertEqual(temperature(c), "warm")
            for c in ("#00f", "#0ff", "#0f0"):
                self.assertEqual(temperature(c), "cool")
            for c in ("#000", "#fff", "#888"):
                self.assertEqual(temperature(c), "neutral")
            self.assertEqual(temperature("#ff000000"), "warm")

        def test_invalid(self):
            for bad in (None, 1, True, "", "red", "123456", "#abcd", "#ggg",
                        "#1234567", [], [1, 2], [True, 0, 0], [0., 0, 0],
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
