# Sitara batches

## Batch 1

- [image_resize](image_resize.py)
- [image_border](image_border.py)
- [contact_sheet](contact_sheet.py)
- [image_convert](image_convert.py)
- [watermark_overlay](watermark_overlay.py)
- [svg_badge](svg_badge.py)

Run each Python module with `--test`. Image commands use Pillow offline; install it separately. The standard-library checks exercise sizing, layout, validation and SVG escaping; JPEG compositing and watermark pixel checks run when Pillow is available. See repository Actions for the run tied to this commit.

## Batch 2

Six new standard-library-only, offline creative production helpers:

| Skill | Purpose | Limits |
|---|---|---|
| [color_contrast](color_contrast.py) | Opaque sRGB WCAG contrast ratio and AA/AAA thresholds | Six-digit hex only; not a complete accessibility audit |
| [print_bleed](print_bleed.py) | Millimetre bleed, trim, safe boxes and DPI canvas dimensions | Planning only, no print-file generation or printer profile |
| [focal_crop](focal_crop.py) | Focus-aware bounded integer crop rectangle | No pixel resizing; integer rounding may approximate target aspect |
| [sprite_css](sprite_css.py) | Existing sprite atlas to CSS background positions | Uniform tiles only; image URL/display rules supplied by caller |
| [pixel_runs](pixel_runs.py) | Lossless palette-index run encoding | Flat indices only, max 100000; not a general image codec |
| [image_diff](image_diff.py) | RGB-array difference metrics and changed-pixel box | Matching flat rasters, max 100000; no perceptual or file decoding |

Each starts with purpose, CLI example, input/output, failure and network documentation. Imports are side-effect-free; output is JSON on stdout. No files, API calls, credentials, paid routes or new dependencies. Each has selftest() and exactly three named cases: normal, messy and adhura (invalid/incomplete input).

Run each: `python3 skills/sitara/<name>.py --test`. For real usage, pass `--data` with the documented JSON object. Missing arguments or malformed data exit 2; failed tests exit nonzero.

Duplicate review: compared the studio skills tree and Signal Desk tree plus image-related source modules on 2026-12-28. None repeats existing palette extraction, quote cards, ASCII, image resize/border/convert, contact sheets, watermarks or badges. Signal Desk graphics/materials provide drawing/textures, photo_vision describes photos using a network model, and game math provides viewport/game motion; these helpers instead audit colors, plan print/crop geometry, generate atlas CSS, encode pixel indices and measure raster differences. No Signal Desk code copied.

Verification: [skill-selftests.yml PASS, all six present](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52261535271), source [commit 2b443c0](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/2b443c0a039aafc09741986586220e8a421c2720), checked 2026-12-28. Tests validate these numeric/text functions, not visual rendering or printer output. This batch index stays inside Sitara scope; root README and TEAM.md are unchanged by Sitara.
