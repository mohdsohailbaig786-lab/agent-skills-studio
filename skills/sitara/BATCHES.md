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

COMPLETE (2026-12-28): all six Batch 4 planners are committed. The earlier HTTP 429 partial-delivery warning is resolved; the four previously missing modules are now present.

Offline, standard-library-only creative production planners:

- [exposure_bracket](exposure_bracket.py): Plan manual photographic exposure times; no camera control.
- [mat_window](mat_window.py): Center a rectangular art-mat opening in mm; no cutting output or blade compensation.
- [mosaic_tile_budget](mosaic_tile_budget.py): Count square mosaic tiles on a rectangular grid; edge tiles count whole, no cutting optimization.
- [animation_hold_sheet](animation_hold_sheet.py): Expand cel hold lengths into inclusive zero-based frame ranges; no rendering or video decoding.
- [running_stitch_thread](running_stitch_thread.py): Estimate running-stitch thread as full path length plus explicit percentage slack and TOTAL tails in mm; not satin fill or thickness simulation.
- [paper_grain_fold](paper_grain_fold.py): Compare grain and crease-line directions modulo 180 degrees, within supplied tolerance; geometry only, not a cracking prediction.

Each module starts with a usage docstring (purpose, JSON example, inputs/outputs, failure behavior, network requirements). Each exposes selftest() with exactly three named cases: normal, messy, adhura, invoked with `python3 skills/sitara/<name>.py --test`. Real input: `--data` plus the documented JSON object. Invalid/incomplete data exits 2; failed selftests exit 1. No external dependencies, network calls, generated images, credentials or import-time actions.

Duplicate review refreshed 2026-12-28: compared the current Sitara inventory and Batches 1–4, Signal Desk root inventory and SKILLS.md / SKILLS-2.md, and two_d_graphics.py, two_d_materials.py, kinetic_video.py and two_d_edit.py. These four additions plan centered mat geometry, cel hold ranges, thread allowance and grain/crease alignment; they do not repeat prior image transforms, drawing, textures, video rendering, roll-fold panel widths or other Sitara planners. No upstream code copied.

Verification: [skill-selftests.yml PASS for all six Batch 4 modules](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52272564196), source [commit 80e615a](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/80e615a), checked 2026-12-28. The run summary explicitly lists exposure_bracket.py, mat_window.py, mosaic_tile_budget.py, animation_hold_sheet.py, running_stitch_thread.py and paper_grain_fold.py as PASS. Planning/data tests only; no visual or physical proof claimed. Only skills/sitara changed by this completion; TEAM.md, root README and other members' files are untouched.


## Batch 5

Six new offline, standard-library-only creative production helpers (2026-12-28):

| Skill | Purpose | Limits |
|---|---|---|
| [halftone_cell](halftone_cell.py) | Plan non-overlapping circular halftone dots on a square screen. | No raster, screen angle, dot gain or overlapping-dot model. |
| [pinhole_camera](pinhole_camera.py) | Estimate rectilinear pinhole-camera field of view and subject projection. | Ideal similar triangles only; no diffraction, exposure or optical distortion model. |
| [zoetrope_slits](zoetrope_slits.py) | Plan equally spaced viewing slit centers and angular openings on a zoetrope drum. | Geometry only; not animation timing, structural safety or a strobe-safety assessment. |
| [quilling_spiral](quilling_spiral.py) | Estimate paper length in a tightly wound quilling coil by annular area. | Ideal gap-free coil; excludes glue, paper compression, lead-in and waste. Not an Archimedean path integration. |
| [cyanotype_coating](cyanotype_coating.py) | Budget equal-part prepared cyanotype stock solutions for a supplied coating rate. | Volume planning only for caller-specified 1:1 stocks; no chemical recipe, exposure or safety guidance. Verify product instructions. |
| [lenticular_columns](lenticular_columns.py) | Plan the source-view index for each output column of a lenticular interlace. | Column assignment only; no image decoding, lens calibration, subpixel correction or physical print guarantee. |

Each module follows SKILL_FORMAT.md: initial usage docstring with command, inputs, outputs, failure behavior and network requirements; side-effect-free imports; selftest(); and a --test entry point. Each has three explicit cases: normal, messy (whitespace numeric strings), adhura (incomplete or invalid input). Numeric values must be finite, bounded and not booleans. No network, dependencies, paid routes, credentials, binary outputs or import-time actions.

Run `python3 skills/sitara/<name>.py --test`, or supply `--data` and the JSON object from that module docstring. JSON output is written to stdout; incomplete/malformed inputs exit 2, test assertion failures exit nonzero. These are data/planning tools, not visual, lens, printer or physical-process proofs.

Duplicate review: compared Batches 1-4 above and Signal Desk root inventory, SKILLS.md, SKILLS-2.md, signal_combo_skills.py and the graphics/materials/edit modules. Halftone area-to-dot geometry, ideal pinhole projection, circumferential viewing slits, annular quilling paper estimates, supplied-rate equal-part coating budgets and column-to-view interlace maps do not repeat prior Sitara image transforms, print/crop/fold planners, masks, thread estimates or animation hold sheets. Signal Desk draws graphics/textures and renders scenes; it does not provide these six production calculations. No upstream code copied.

Verification: [skill-selftests.yml PASS including all six Batch 5 modules](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52282887274), [source commit d9cab15](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/d9cab15706fa1a2f4cc0fa18c6cc3204cf4c846c), checked 2026-12-28. Only skills/sitara changed; TEAM.md, root README and other member folders untouched.

## Batch 6

Six new offline, standard-library-only creative production planners (2026-12-28):

| Skill | Purpose | Limitations |
| --- | --- | --- |
| [cross_stitch_canvas](cross_stitch_canvas.py) | Plan Aida fabric size from stitch counts, holes per inch and framing margin. | One stitch per fabric hole; no embroidery rendering or thread budget. |
| [book_spine_bulk](book_spine_bulk.py) | Estimate a perfect-bound book block spine from page count and measured paper caliper. | Text block plus supplied glue allowance only; no covers, signatures or binder certification. |
| [panorama_overlap](panorama_overlap.py) | Plan image count for a single-row panorama from angular field of view and overlap fraction. | Angular planning only; no image stitching, lens distortion or nodal-point calibration. |
| [macro_bellows](macro_bellows.py) | Calculate ideal macro bellows exposure compensation from extension and focal length. | Ideal symmetric thin lens; no TTL metering, pupil correction or camera control. |
| [string_art_chord](string_art_chord.py) | Calculate a single string-art chord and minor central angle on an equally pinned circular board. | One chord only; no nail allowances, full pattern generation or thread routing. |
| [oval_mount_area](oval_mount_area.py) | Estimate exposed elliptical artwork area and remaining rectangular mount area. | Area accounting only; no rectangular mat-window positioning, bevel or toolpath. |

All six follow SKILL_FORMAT.md: initial usage docstring documents purpose, example command, inputs, outputs, failure and network requirements; side-effect-free imports; selftest() with three named cases normal, messy and adhura; and --test entry point. Real inputs use --data JSON; results go to stdout. Invalid/missing data exits 2, failed assertions exit nonzero. Finite nonnegative bounded values and numeric strings are validated; booleans and nonfinite values are refused. No dependencies, API calls, paid routes, credentials or binary outputs.

Run: `python3 skills/sitara/<name>.py --test`. These are ideal geometric/production estimates, not renders, lens calibration, physical proofs or printer/binder guarantees.

Duplicate review: compared Sitara Batches 1-5 and current filenames against Signal Desk root inventory, SKILLS.md, SKILLS-2.md, signal_combo_skills.py, two_d_graphics.py and two_d_materials.py. Fabric-count sizing is not running-stitch thread budgeting; book paper bulk is not roll-fold panels; panorama angular coverage is not contact sheets or stitching; macro bellows compensation is not exposure bracketing or pinhole projection; a pin-to-pin chord is not radial motif placement; elliptical area accounting is not rectangular mat positioning. No upstream code copied.

Verification: [skill-selftests.yml PASS](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52288101774), source commit [388ac95](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/388ac95), checked 2026-12-28. The run explicitly lists all six Batch 6 modules as PASS. Only skills/sitara changed; TEAM.md, root README and other members files untouched.

## Batch 7

Six new offline, standard-library-only creative helpers.

- [screen_mesh_budget](screen_mesh_budget.py): Estimate ink screen open-area fraction from mesh pitch and thread width.
- [anamorphic_desqueeze](anamorphic_desqueeze.py): Calculate display width for anamorphic footage from stored width and squeeze factor.
- [weaving_warp_length](weaving_warp_length.py): Budget warp length from finished length and a combined allowance in the same units.
- [slit_scan_duration](slit_scan_duration.py): Estimate slit-scan capture duration from columns and scan speed in columns per second.
- [photo_enlarger_scale](photo_enlarger_scale.py): Calculate linear enlargement factor from original and projected widths in matching units.
- [print_registration_error](print_registration_error.py): Calculate registration offset magnitude from two measured axis offsets in matching units.

Run `python3 skills/sitara/<name>.py --test` for the normal, messy and adhura cases. These helpers return numeric estimates only; they do not render images, control equipment or certify print output. See repository Actions for the result.

## Open Source Collection

Collected 2026-12-29: six small, complementary image/vector-analysis adaptations from [scikit-image](https://github.com/scikit-image/scikit-image), pinned to upstream commit [52119f7](https://github.com/scikit-image/scikit-image/commit/52119f7c079d200725812d32f4c8cfe7be1d2d74). These are deliberately bounded, standard-library-only reimplementations/adaptations of the inspected upstream algorithms, not the complete scikit-image API or a new package dependency.

| Skill | Upstream function / source | Use and limit |
|---|---|---|
| [summed_area_table](summed_area_table.py) | [integral_image](https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/src/_skimage2/transform/integral.py) | Create an inclusive summed-area table for grayscale region statistics. 2D numeric arrays only, at most 10000 samples; no file decoding. |
| [raster_entropy](raster_entropy.py) | [shannon_entropy](https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/src/_skimage2/measure/entropy.py) | Measure grayscale tonal diversity in bits (not a perceptual quality score). Integer grayscale values 0..255, at most 10000 pixels; no file decoding. |
| [polygon_simplify](polygon_simplify.py) | [approximate_polygon](https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/src/_skimage2/measure/_polygon.py) | Simplify a vector path with iterative Douglas-Peucker segment distances. 2D paths, 2..1000 points; tolerance >=0 in coordinate units. No topology guarantee. |
| [polygon_subdivide](polygon_subdivide.py) | [subdivide_polygon (degree=2, open paths only)](https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/src/_skimage2/measure/_polygon.py) | Smooth an open vector path with one quadratic B-spline corner-cutting pass. 2..1000 points. Open paths only; endpoints not preserved; degree fixed at 2. No SVG parsing. |
| [otsu_mask_threshold](otsu_mask_threshold.py) | [threshold_otsu](https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/src/_skimage2/filters/thresholding.py) | Choose a grayscale mask threshold by maximum between-class variance. Integer grayscale 0..255 only; <=10000 samples. Foreground is value > threshold; no adaptive segmentation. |
| [mask_central_moments](mask_central_moments.py) | [moments_central](https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/src/_skimage2/measure/_moments.py) | Describe mask mass, centroid and central moments through order two on each axis. Nonnegative 2D intensity weights, positive total mass; <=10000 samples. Unit pixel spacing. Not rotation/scale invariant. |

License review: [upstream LICENSE.txt](https://github.com/scikit-image/scikit-image/blob/52119f7c079d200725812d32f4c8cfe7be1d2d74/LICENSE.txt): BSD-3-Clause for five modules; thresholding carries the BSD-2-Clause exception and named copyright holders. Every module header retains its source repository URL, pinned source URL and upstream commit, license identification, copyright credit, full conditions and disclaimer. No nonpermissive code included.

Usage: run any file as `python3 skills/sitara/<name>.py --test`; real usage is `--data '<JSON object>'`, with a concrete example in each usage docstring. Exactly three named cases per selftest: normal (known result), messy (numeric strings/whitespace or uniform raster), adhura (missing required data rejected). CLI invalid input exits 2; test assertions exit nonzero. Imports have no side effects. No network, credentials, paid APIs, dependencies or generated image/binary files. Raster arrays are capped at 10000 samples; vector paths at 1000 points. This is numerical analysis/planning, not a visual rendering or production proof.

Duplicate review: checked Batches 1–7 and current Sitara inventory plus Signal Desk's full Python inventory, SKILLS.md, SKILLS-2.md and relevant image/graphics/materials/game-math/edit/video/photo source entry points. These additions compute cumulative raster sums, tonal entropy, segment-distance path simplification, quadratic path subdivision, global histogram thresholding and mask central moments. They do not repeat prior resize/border/convert/watermark/contact-sheet/palette work, contrast ratios, pixel differences/encoding, radial placement or creative production planners. Signal Desk draws shapes/textures, renders videos, handles game geometry and describes/generates images; it has no matching numerical helpers in the inspected entry points. No Signal Desk code copied.

Verification: all six present at [collection code commit 29d4f76](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/29d4f76823ee56febeacd2977498e09d455b417a); [skill-selftests.yml PASS](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52461754169), checked 2026-12-29. Existing workflow discovers and executes every Python module with --test. Only skills/sitara changed; root README, TEAM.md, workflow and other members' folders remain untouched by this collection.
