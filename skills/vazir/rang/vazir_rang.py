"""RANG v4: base rang ki palette, hex/RGB tabdeeli aur parhne layak matn.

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
V3: compute(base, simulation="protanopia", report=True) se badle hex rang aur
har jore ka AA/AAA normal/large report milta hai; default nateeja purana hai.
V4: harmony(base, scheme) se teen harmonies; gradient_preset("ocean", steps=5)
se tayyar gradient; compute(preset="sunset", export_css=True) se CSS bhi lo.
CSS: palette_to_css(colors, prefix="rang") numbered --rang-1 variables deta hai.
Presets: sunset, ocean, forest, aurora; preset ke saath base/end mat do.
Simulation andazati hai; report mein zyada se zyada 256 rang qabool hain.
"""

import argparse
import colorsys
import importlib.util
import json
from pathlib import Path
import re

__version__ = "4.0.0"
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
    result = dict(_CONTRAST(fg, bg))
    result["AAA_large"] = result["AA_normal"]
    return result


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



# Machado, Oliveira aur Fernandes (2009), severity 1.0; linear sRGB matrices.
_CVD = {
    "protanopia": ((.152286, 1.052583, -.204868),
                   (.114503, .786281, .099216),
                   (-.003882, -.048116, 1.051998)),
    "deuteranopia": ((.367322, .860646, -.227968),
                     (.280085, .672501, .047413),
                     (-.011820, .042940, .968881)),
    "tritanopia": ((1.255528, -.076749, -.178779),
                   (-.078411, .930809, .147602),
                   (.004733, .691367, .303900)),
}


def simulate_colorblind(color, mode="protanopia"):
    """Linear sRGB mein andazati badla rang do; alpha mehfooz, tibbi tashkhees nahin.

    Machado 2009 ki severity 1.0 matrices lagti hain; gamut bahar clamp hota hai.
    Protanopia, deuteranopia aur tritanopia qabool hain; asal rang nahin badalta.
    """
    if not isinstance(mode, str) or mode not in _CVD:
        raise ValueError("mode protanopia/deuteranopia/tritanopia chahiye")
    color = normalize_color(color)
    rgb = [v / 255 for v in hex_to_rgb(color)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
              for v in rgb]
    transformed = [max(0., min(1., sum(a * b for a, b in zip(row, linear))))
                   for row in _CVD[mode]]
    encoded = [12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055
               for v in transformed]
    return rgb_to_hex(tuple(round(v * 255) for v in encoded)) + (
        color[-2:] if len(color) == 9 else "")


def palette_contrast_report(colors):
    """Har alag index ka foreground/background jora aur AA/AAA pass/fail do.

    Dono simtein shamil hain kyun ke alpha ka contrast simt se badalta hai.
    Ek rang ya khali list ke zero jore hain; duplicate indices nahin mitate.
    Bari report se bachne ke liye zyada se zyada 256 rang qabool hain.
    """
    if not isinstance(colors, (list, tuple)) or len(colors) > 256:
        raise ValueError("report ke liye zyada se zyada 256 rang ki list chahiye")
    colors = [normalize_color(c) for c in colors]
    pairs = []
    keys = ("AA_normal", "AA_large", "AAA_normal", "AAA_large")
    for i, fg in enumerate(colors):
        for j, bg in enumerate(colors):
            if i == j:
                continue
            result = contrast_check(fg, bg)
            pairs.append({"foreground_index": i, "background_index": j,
                          "foreground": fg, "background": bg, **result,
                          "status": {k: "pass" if result[k] else "fail" for k in keys}})
    return {"colors": colors, "pair_count": len(pairs), "pairs": pairs,
            "summary": {k: {"pass": sum(p[k] for p in pairs),
                            "fail": sum(not p[k] for p in pairs)} for k in keys}}


GRADIENT_PRESETS = {
    "sunset": ("#ff7e5f", "#feb47b"),
    "ocean": ("#2193b0", "#6dd5ed"),
    "forest": ("#134e5e", "#71b280"),
    "aurora": ("#7f00ff", "#00ffcc"),
}


def harmony(base, scheme="complementary"):
    """Teen harmony qismon ko purane palette hisaab se nikalo; alpha bachao."""
    if not isinstance(scheme, str) or scheme not in (
            "complementary", "analogous", "triadic"):
        raise ValueError("harmony complementary/analogous/triadic chahiye")
    return palette(base, scheme)


def gradient_preset(name, steps=5):
    """Tayyar gradient ke dono siray samait naya rangon ka list do."""
    if not isinstance(name, str) or name not in GRADIENT_PRESETS:
        raise ValueError("preset sunset/ocean/forest/aurora chahiye")
    return gradient(*GRADIENT_PRESETS[name], steps=steps)


def palette_to_css(colors, prefix="rang"):
    """Rangon ko :root ke numbered CSS variables mein do; alpha bhi bachao."""
    if not isinstance(prefix, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", prefix):
        raise ValueError("CSS prefix mein harf/underscore se shuru mehfooz naam chahiye")
    if not isinstance(colors, (list, tuple)) or not colors:
        raise ValueError("CSS ke liye rangon ka ghair khali list chahiye")
    values = [normalize_color(c) for c in colors]
    return ":root {\n" + "".join(
        "  --%s-%d: %s;\n" % (prefix, i, c)
        for i, c in enumerate(values, 1)) + "}"


def compute(base=None, scheme="complementary", end=None, steps=5, simulation=None,
            report=False, preset=None, export_css=False, css_prefix="rang"):
    """Purani palette/gradient do; ikhtiyari simulation aur report alag keys mein do."""
    if type(export_css) is not bool:
        raise ValueError("export_css boolean chahiye")
    if preset is not None:
        if base is not None or end is not None:
            raise ValueError("preset ke saath base/end nahin chahiye")
        colors = gradient_preset(preset, steps)
        base = colors[0]
    if type(report) is not bool:
        raise ValueError("report boolean chahiye")
    if simulation is not None:
        simulate_colorblind(base, simulation)
    if preset is None:
        colors = palette(base, scheme) if end is None else gradient(base, end, steps)
    rows = []
    for c in colors:
        row = {"hex": c, "rgb": list(hex_to_rgb(c)), "text": text_color(c),
               "temperature": temperature(c)}
        if len(c) == 9:
            row["alpha"] = hex_to_rgba(c)[3] / 255
            row["rgba"] = list(hex_to_rgba(c))
        rows.append(row)
    result = {"version": __version__, "base": colors[0],
              "scheme": scheme if end is None and preset is None else "gradient", "colors": rows}
    if export_css:
        result["css"] = palette_to_css(colors, css_prefix)
    if report:
        result["contrast_report"] = palette_contrast_report(colors)
    if simulation is not None:
        simulated = [simulate_colorblind(c, simulation) for c in colors]
        result["simulation"] = {"mode": simulation, "colors": simulated}
        if report:
            result["simulation"]["contrast_report"] = palette_contrast_report(simulated)
    return result


def selftest():
    """Normal, gande aur adhure dakhle ki offline regression jaanch chalao."""
    import unittest

    class Cases(unittest.TestCase):
        def test_v4_harmony(self):
            """Maloom harmony rang, alpha aur purane scheme ka milan jaancho."""
            expected = {
                "complementary": ["#ff0000", "#00ffff"],
                "analogous": ["#ff0000", "#ff0080", "#ff8000"],
                "triadic": ["#ff0000", "#00ff00", "#0000ff"],
            }
            for scheme, colors in expected.items():
                self.assertEqual(harmony("#f00", scheme), colors)
                self.assertEqual(harmony("#ff000080", scheme), [c + "80" for c in colors])
                self.assertEqual([r["hex"] for r in compute("#f00", scheme)["colors"]], colors)
            self.assertEqual(harmony("#000", "triadic"), ["#000000"])
            for bad in (None, [], "monochromatic", "bad"):
                with self.assertRaises(ValueError):
                    harmony("#f00", bad)

        def test_v4_preset(self):
            """Har preset ke siray, darmiyan, CLI aur ghalat dakhla jaancho."""
            for name, ends in GRADIENT_PRESETS.items():
                colors = gradient_preset(name, 3)
                self.assertEqual(colors, gradient(*ends, steps=3))
                self.assertEqual((colors[0], colors[-1]), ends)
                data = compute(preset=name, steps=3, simulation="protanopia", report=True)
                self.assertEqual([r["hex"] for r in data["colors"]], colors)
                self.assertEqual(data["scheme"], "gradient")
                self.assertIn("contrast_report", data["simulation"])
            import contextlib
            import io
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--data", '{"preset":"ocean","steps":3,"export_css":true}']), 0)
            self.assertIn("css", json.loads(out.getvalue()))
            for bad in ("missing", [], 2):
                with self.assertRaises(ValueError):
                    gradient_preset(bad)
            for bad in (True, 1, 4097):
                with self.assertRaises(ValueError):
                    gradient_preset("ocean", bad)
            for kwargs in ({"base": "#000"}, {"end": "#fff"}):
                with self.assertRaises(ValueError):
                    compute(preset="ocean", **kwargs)

        def test_v4_css_export(self):
            """CSS ka poora matn, alpha, prefix aur injection rokna jaancho."""
            self.assertEqual(palette_to_css(["#F00", "#00000080"]),
                             ":root {\n  --rang-1: #ff0000;\n  --rang-2: #00000080;\n}")
            data = compute("#f00", export_css=True, css_prefix="brand")
            self.assertEqual(data["css"], palette_to_css(harmony("#f00"), "brand"))
            for bad in ("x;}", "", "1bad", None):
                with self.assertRaises(ValueError):
                    palette_to_css(["#fff"], bad)
            for bad in ([], "#fff", ["bad"]):
                with self.assertRaises(ValueError):
                    palette_to_css(bad)
            with self.assertRaises(ValueError):
                compute("#fff", export_css=1)

        def test_v4_legacy(self):
            """Naye options band hon to purane nateeje aur gradient bachao."""
            data = compute("#369")
            self.assertEqual(set(data), {"version", "base", "scheme", "colors"})
            self.assertEqual(data, compute("#369", export_css=False))
            self.assertEqual([r["hex"] for r in compute("#000", end="#fff", steps=3)["colors"]],
                             ["#000000", "#808080", "#ffffff"])

        def test_v3_levels(self):
            """AA aur AAA ke normal/large pass, fail aur darmiyani cases jaancho."""
            for key in ("AA_normal", "AA_large", "AAA_normal", "AAA_large"):
                self.assertTrue(contrast_check("#000", "#fff")[key])
                self.assertFalse(contrast_check("#fff", "#fff")[key])
            mid = contrast_check("#777", "#fff")
            self.assertTrue(mid["AA_large"])
            self.assertFalse(mid["AA_normal"])
            self.assertFalse(mid["AAA_large"])
            mid = contrast_check("#767676", "#fff")
            self.assertTrue(mid["AA_normal"])
            self.assertTrue(mid["AAA_large"])
            self.assertFalse(mid["AAA_normal"])

        def test_v3_colorblind(self):
            """Teen simulations ke maloom surkh nateeje aur alpha jaancho."""
            expected = {"protanopia": "#6d5f00", "deuteranopia": "#a39000",
                        "tritanopia": "#ff000f"}
            for mode, red in expected.items():
                self.assertEqual(simulate_colorblind("#f00", mode), red)
                self.assertEqual(simulate_colorblind("#ff000080", mode), red + "80")
                for neutral in ("#000000", "#ffffff", "#888888"):
                    self.assertEqual(simulate_colorblind(neutral, mode), neutral)
                result = compute("#f00", simulation=mode)
                self.assertEqual(result["simulation"]["colors"][0], red)
                self.assertEqual(result["colors"][0]["hex"], "#ff0000")
            for mode in (None, [], "unknown", 1):
                with self.assertRaises(ValueError):
                    simulate_colorblind("#f00", mode)
            with self.assertRaises(ValueError):
                simulate_colorblind("bad")

        def test_v3_report(self):
            """Har jore ke index, pass/fail, alpha simt aur CLI dakhle jaancho."""
            result = palette_contrast_report(["#000", "#fff", "#fff"])
            self.assertEqual(result["pair_count"], 6)
            self.assertEqual(result["summary"]["AAA_normal"], {"pass": 4, "fail": 2})
            self.assertEqual(result["pairs"][0]["status"]["AA_normal"], "pass")
            self.assertEqual(result["pairs"][-1]["status"]["AA_normal"], "fail")
            self.assertEqual(palette_contrast_report([])["pair_count"], 0)
            self.assertEqual(palette_contrast_report(["#000"])["pair_count"], 0)
            alpha = palette_contrast_report(["#00000000", "#000"])["pairs"]
            self.assertEqual([p["ratio"] for p in alpha], [1, 21])
            result = compute("#f00", simulation="tritanopia", report=True)
            self.assertEqual(result["contrast_report"]["pair_count"], 2)
            self.assertEqual(result["simulation"]["contrast_report"]["pair_count"], 2)
            for bad in ("#fff", None, ["bad"], ["#fff"] * 257):
                with self.assertRaises(ValueError):
                    palette_contrast_report(bad)
            for bad in (1, "yes", None):
                with self.assertRaises(ValueError):
                    compute("#fff", report=bad)
            import contextlib
            import io
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--data", '{"base":"#f00","simulation":"protanopia","report":true}']), 0)
            self.assertEqual(json.loads(out.getvalue())["simulation"]["colors"][0], "#6d5f00")

        def test_v3_legacy_shape(self):
            """Purane default keys, gradient aur alpha ka rawayya mehfooz rakho."""
            data = compute("#369")
            self.assertEqual(set(data), {"version", "base", "scheme", "colors"})
            self.assertEqual([r["hex"] for r in data["colors"]], palette("#369"))
            self.assertEqual(gradient("#00000000", "#ffffffff", 3)[1], "#80808080")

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
