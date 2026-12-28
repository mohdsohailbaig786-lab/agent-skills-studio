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

## Batch 3

Six new standard-library-only, offline creative pre-production skills:

| Skill | Purpose and limitation |
|---|---|
| [type_scale](type_scale.py) | Plan a bounded modular typography scale; no font measurement or text rendering. |
| [duotone_lut](duotone_lut.py) | Build an encoded-sRGB duotone lookup table; no image decoding or color-managed printing. |
| [fold_panels](fold_panels.py) | Plan three-panel roll-fold widths and crease positions in mm, left to right with tuck panel first; not printer imposition. |
| [radial_repeat](radial_repeat.py) | Plan motif centers and tangent rotations around a circle; outputs coordinates only, never draws or reads images. |
| [spot_ink_coverage](spot_ink_coverage.py) | Estimate mean coverage and equivalent fully covered area for one supplied spot-ink mask; no RGB separation, ink-volume or cost prediction. |
| [sign_visual_angle](sign_visual_angle.py) | Compute geometric letter-height visual angle from viewing distance; not a guarantee of readability, accessibility or sign-code compliance. |

All six follow SKILL_FORMAT.md: usage docstring (purpose, example, input/output, failure, network), side-effect-free imports, selftest(), and a --test entry point. Each has exactly three named tests: normal, messy (whitespace/numeric-string or mixed-case input), and adhura (missing or invalid input). CLI output is JSON; malformed or incomplete input exits 2. Standard library only: no network, paid route, credentials, new dependencies or generated media committed.

Usage: `python3 skills/sitara/type_scale.py --test`; real input via `--data '{"base":16,"ratio":1.25,"steps":4}'` as shown in each module's docstring. Coordinates for radial_repeat use a y-down canvas and clockwise angles; spot_ink_coverage consumes an already prepared normalized mask, not an RGB photo. duotone_lut interpolates encoded sRGB (not linear light). fold_panels assumes the tuck panel is first; printer fold allowances still need manual approval. These are planning/data helpers, not visual renders or certified production proofs.

Duplicate review (2026-12-28): compared Batch 1–2 above, all existing Sitara filenames, and Signal Desk's root skill inventory, SKILLS.md / SKILLS-2.md and graphics/materials/video/image entry points. New functions are typography size ratios, supplied endpoint duotone tables, roll-fold compensation, radial motif placements, prepared spot-mask coverage, and geometric sign viewing angle. They do not repeat palette extraction, image transforms, borders, badges, contact sheets, WCAG contrast, bleed, focal crops, atlas CSS, pixel encoding or image differences. Signal Desk's graphics/materials helpers draw shapes/text or generate textures; video modules render/caption footage. No upstream code copied.

Verification: run every module with --test; the repository's existing skill-selftests.yml automatically discovers these six files. Verified 2026-12-28: [skill-selftests.yml PASS; all six Batch 3 modules PASS](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52264128507), [source/index commit](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/0edf38aa328f208a6b8bb7be76afe65a406db5d9). All three tests in each module ran via --test; no visual render or printer proof is claimed. Only skills/sitara is changed; TEAM.md, root README and all other members' files are untouched.

## Batch 4

PARTIAL DELIVERY (2026-12-28): only exposure_bracket.py and mosaic_tile_budget.py are committed. GitHub rejected the other four module commits with HTTP 429 / "File could not be edited", including after cooldown and browser recovery. The four links below are planned skills, not delivered files. Do not treat this as a completed six-skill release.

Planned offline, standard-library-only creative production planners:

- [exposure_bracket](exposure_bracket.py): Plan manual photographic exposure times; no camera control.
- [mat_window](mat_window.py): Center a rectangular art-mat opening; dimensions in mm, no cutting output.
- [mosaic_tile_budget](mosaic_tile_budget.py): Count square mosaic tiles on a rectangular grid; edge tiles count whole, no cutting optimization.
- [animation_hold_sheet](animation_hold_sheet.py): Expand cel hold lengths into frame ranges; no rendering or video decoding.
- [running_stitch_thread](running_stitch_thread.py): Estimate thread for running stitch along supplied path length in mm; straight stitch model, not satin fill.
- [paper_grain_fold](paper_grain_fold.py): Check whether a planned fold is parallel to paper grain; geometry only, not a cracking prediction.

Each module starts with a usage docstring: purpose, JSON example, input/output, failure behavior and no-network requirements. Each exposes selftest() with exactly three named cases (normal, messy, adhura), invoked using `python3 skills/sitara/<name>.py --test`. Real input: `--data` plus the documented JSON object; invalid or incomplete data exits 2. No external dependencies, network calls, generated images or secrets.

Limits: planning arithmetic only, not physical production proofs. Exposure bracketing does not control a camera; mat dimensions omit blade compensation; mosaic tiles are counted whole including cut edges; hold sheets use inclusive zero-based frames; thread assumes a straight running-stitch path plus explicit slack and total tails; grain checks geometry only.

Duplicate review on 2026-12-28: compared Sitara Batches 1–3 and Signal Desk root tree, SKILLS.md / SKILLS-2.md plus image_skill.py, two_d_graphics.py and two_d_materials.py. These six plan exposures, mat windows, mosaic counts, cel holds, thread allowance and grain/fold alignment, rather than existing image transforms, drawing, textures, video rendering or prior Sitara helpers. No upstream code copied. Only skills/sitara changed; TEAM.md, root README and other members untouched.

Verification: [skill-selftests.yml PASS for the partial tree](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52267141602). Only exposure_bracket.py and mosaic_tile_budget.py are present; this is NOT six-skill verification. No visual or physical proof is claimed.
