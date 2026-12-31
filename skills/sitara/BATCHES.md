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


## Post-release RANG / MOOD companions — 2026-12-31

Scope: sirf skills/sitara/ badla. Asal RANG v4 aur MOOD v3 skills/vazir/ mein hain; folder restriction ki wajah se unhein edit/version-bump nahin kiya. Yeh opt-in companions hain, Vazir router mein khud register nahin hote. TEAM.md, workflows aur doosre members ki files untouched hain.

- **rang_shared_foreground.py**: aik hi foreground ko tamam supplied backgrounds ke liye chuno. Har candidate ka worst-surface ratio, failing background indices, selected original index aur explicit feasible flag milta hai. Feasible candidates pehle; phir highest worst ratio; six-decimal tie par input order. Agar koi pass na ho, best effort ko feasible=false hi rakhta hai. RANG normalize_color/contrast_check reuse hote hain, contrast formula dobara nahin likha. 1..64 candidates aur surfaces; AA/AAA normal/large supported. Alpha white canvas convention RANG wali hai. Sirf supplied colors; gradient interiors ya full accessibility proof nahin.
- **mood_tag_breakdown.py**: MOOD export ke decoded entries se per-tag khush/busy/thaka counts, percentages, distinct event-local dates aur untagged count. min_entries filter chhote groups chhupa sakta hai, excluded_tags report hota hai. Whitespace trim, per-entry duplicate tags once, case-sensitive names, legacy missing tags accepted. 0..10000 events, 64 tags/event, 128 characters/tag. MOOD_FILE kabhi nahin kholta, original entries nahin badalta. Tags overlap karte hain; yeh records ki association hai, duration, causation, diagnosis ya prediction nahin. Personal tags waale exports/aggregates local rakho.

Duplicate review: repo tree, Sitara Batches 1–7 and collection, RANG v4 source/guide and MOOD v3 source/guide checked. RANG already generates harmony/gradients, simulations, pair contrast reports and CSS; this companion adds shared-foreground constrained selection, not another palette/report implementation. MOOD already stores tags, timelines, totals/streaks and export; this adds tag-by-mood cross-tabs, not another state store or weekly summary. Kohinoor transition_audit.py checks allowed status edges; it is not this tag aggregation. No copied third-party code or new dependency.

Run from repository root:

~~~sh
python3 skills/sitara/rang_shared_foreground.py --test
python3 skills/sitara/mood_tag_breakdown.py --test
python3 skills/sitara/rang_shared_foreground.py --data '{"candidates":["#000","#fff"],"backgrounds":["#fff","#eee"]}'
python3 skills/sitara/mood_tag_breakdown.py --data '{"entries":[{"at":"2026-12-31T09:00:00","mood":"busy","tags":["studio"]}]}'
~~~

MOOD export_text() ka har nonempty JSON line json.loads se decode karke entries list do; JSONL string seedha entries nahin hai. Both modules expose compute(), selftest() and --test with normal, messy and adhura unittest cases. CLI invalid/missing/unknown inputs exit 2; assertions exit nonzero. Stdlib/offline only, no user-state writes, imports without I/O. Tests cover ties/infeasibility, alpha, bounds, input preservation, legacy tags, duplicate/case-sensitive tags, offset-local dates, filtering and malformed/incomplete data. No visual or medical proof claimed.

Code commits: [0b90e4b](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/0b90e4be3fd516e6e013f3a2c026cb24f2e16210), [29abf9a](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/29abf9a254c7a23da49af0629ceba185a4efabc2).
Verified code gate: [Skill selftests #772](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52968442764), pushed commit 29abf9a, SUCCESS on 2026-12-31. Summary individually lists both new companions and original skills/vazir/rang/vazir_rang.py plus skills/vazir/mood/vazir_mood.py PASS; Run every Python skill and Run Vazir demo selftest steps both SUCCESS. No FAIL row in the inspected summary. Documentation commit needs its own pushed-run gate too; no old green run is substituted for it.


## Naya round: positioned RANG + daily MOOD — 2026-12-31

Sirf skills/sitara/ mein do opt-in companions; RANG v4 / MOOD v3 ki APIs aur storage untouched. Vazir router mein automatic registration nahin.

- **rang_gradient_stops.py**: nonuniform, explicitly positioned 2..64 color stops se 1..4096 arbitrary sample positions. Stops 0 se 1 tak strictly increasing; repeated sample positions aur caller order preserved. RANG normalize_color/hex helpers reuse. Encoded-sRGB byte interpolation, round-half-up, straight alpha (any alpha stop means RGBA output); linear-light/premultiplied interpolation ya accessibility audit nahin. Named presets, two-endpoint gradient, duotone LUT ya shared foreground ranking ka duplicate nahin.
- **mood_daily_transitions.py**: exported events ko sort/collapse karke har din ka latest mood, phir daily transition counts aur conditional row probabilities. Equal timestamp par last input wins. Default max_gap_days=1 missing-day gaps ko skip karta hai; 1..366 allowed. Aware datetimes UTC calendar par normalize hote hain; naive wall dates retain, mixed awareness reject. Empty rows ki probabilities null. Missing days invent nahin hote. Tags ignored; yeh tag breakdown, total/streak, allowed-status-edge audit, duration, diagnosis ya prediction nahin. MOOD_FILE kabhi nahin khulta; supplied export aur report private/local rakho.

Duplicate review: current recursive repo filenames, SKILLS.md, skills/INDEX.md, Sitara BATCHES, RANG/MOOD source and guides, earlier rang_shared_foreground.py / mood_tag_breakdown.py, and Kohinoor transition_audit.py inspected. Existing duotone_lut is a two-color table; this adds positioned multi-stop sampling. Existing transition_audit validates allowed status edges; this adds calendar-day representatives and gap-aware empirical counts. No third-party code copied, dependencies, network or import-time I/O; no user-state writes.

~~~sh
python3 skills/sitara/rang_gradient_stops.py --test
python3 skills/sitara/mood_daily_transitions.py --test
python3 skills/sitara/rang_gradient_stops.py --data '{"stops":[[0,"#000"],[0.25,"#f00"],[1,"#fff"]],"positions":[0,0.25,0.625,1]}'
python3 skills/sitara/mood_daily_transitions.py --data '{"entries":[{"at":"2026-12-30T18:00:00","mood":"busy"},{"at":"2026-12-31T18:00:00","mood":"khush"}]}'
~~~

Each exposes compute(), selftest(), --test (normal, messy, adhura) and --data JSON; invalid/missing/unknown inputs exit 2. Tests include boundaries, malformed values, input preservation, alpha/order/repeated samples, UTC day boundaries, timestamp ties, empty/single-day data and missing-day gaps. Assertions fail nonzero. Existing workflow discovers both companions automatically.

Code commits: dce00033edf1c7ca441db2a3f921b01bccd0b40c (RANG), f73eb4f2c36d95d98da94d6c2197bde773615c58 (MOOD). Release gate is the pushed revision's Actions summary: both companions and original RANG/MOOD --test must PASS. Other modules' failures are reported separately, not used to block this scoped round. No unobserved green gate is claimed here; final task report links the verified run, including this documentation update.


## Agla RANG/MOOD round: interpolation aur observed runs — 2026-12-31

Naye duplicate files ke bajaye Sitara ke do maujooda companions upgrade hue. Original skills/vazir/rang/ aur skills/vazir/mood/ APIs, router aur MOOD storage unchanged hain.

- **rang_gradient_stops.py**: optional `space="linear-sRGB"` sRGB transfer curve decode/interpolate/encode karta hai; black/white midpoint #bcbcbc milta hai, encoded default ka #808080 nahin. Optional `alpha_mode="premultiplied"` transparent stop ke hidden rang se interpolation halos bachata hai. Dono options alag ya saath istemal karo. Defaults encoded-sRGB/straight aur legacy byte-rounding barqarar. Exact stop bytes (invisible RGB bhi) preserved; zero-alpha interior premultiplied samples #00000000 hote hain. Pehle wale stop/sample limits aur order rules barqarar. Yeh ICC color management, rendered image proof ya accessibility certification nahin.
- **mood_daily_transitions.py**: optional `include_runs: true` se `runs` (mood/start/end/days) aur har mood ka `longest_run_days` milta hai. Daily latest representative reuse hota hai; aik hi mood ke consecutive calendar days milte hain. Missing din hamesha run torta hai, chahe max_gap_days transition ko allow kare. Aware timestamps UTC, naive timestamps wall-calendar rules reuse karte hain. Khali data par runs [] aur longest counts zero. Default payload unchanged. Yeh sirf observed daily labels hain: continuous mood duration, medical diagnosis, prediction ya missing days ka andaza nahin. MOOD_FILE kabhi nahin parhta; supplied private exports local rakho.

Duplicate review: RANG v4/MOOD v3 source aur guides, current Sitara inventory/BATCHES, SKILLS.md aur skills/INDEX.md, existing gradient/shared-foreground/tag-breakdown/daily-transition companions dekhe. Existing gradient explicitly encoded straight interpolation tha; existing daily transitions aur MOOD logging streak same-mood daily runs nahin dete. Existing modules extend kiye, palettes, contrast reports, tag summaries ya state storage dobara nahin banaye. No new dependency, network, state writes or import-time I/O.

Repository root se:

```sh
python3 skills/sitara/rang_gradient_stops.py --test
python3 skills/sitara/mood_daily_transitions.py --test
python3 skills/sitara/rang_gradient_stops.py --data '{"stops":[[0,"#ff000000"],[1,"#0000ffff"]],"positions":[0,0.5,1],"space":"linear-sRGB","alpha_mode":"premultiplied"}'
python3 skills/sitara/mood_daily_transitions.py --data '{"entries":[{"at":"2026-12-30T18:00:00","mood":"busy"},{"at":"2026-12-31T18:00:00","mood":"busy"}],"include_runs":true}'
```

Both expose compute(), selftest(), --test and --data. Existing normal/messy/adhura cases retained; added tests cover linear midpoint, premultiplied transparent boundaries/interior, invalid modes, daily run boundaries, UTC normalization, empty data, gap splitting even with relaxed transition gaps, flag validation and input preservation. CLI bad input exits 2; assertion failures exit nonzero.

Code commits: 770e5a6 (RANG), 89f2960 (MOOD), bb1bba9 (RANG editor-header repair plus exact legacy rounding), 8e9b4e0 (MOOD editor-header repair). Initial editor duplication caused failed runs and was repaired; saved raw source was checked against intended code. Verified code gate: [Skill selftests #831](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52989443422), pushed commit 8e9b4e0, SUCCESS. Both upgraded companions plus original RANG/MOOD modules and their standalone selftests individually PASS; no FAIL row in that summary. This documentation commit still needs its own post-push gate: final task report links that final run, not merely the earlier green code run. Other modules' failures, if any, are reported separately and do not block this scoped round.


## Naya round: RANG layers aur MOOD clock profile — 2026-12-31

Do naye opt-in companions skills/sitara/ mein hain. Original RANG v4 / MOOD v3,
Vazir router, storage aur pehle companions unchanged hain.

- **rang_layer_stack.py**: bottom-to-top source-over compositing of 0..64
  colors over optional canvas (default transparent black). RANG normalize_color,
  hex_to_rgba aur rgba_to_hex reuse hote hain. Encoded-sRGB premultiplied
  accumulator mein intermediate rounding nahin; har stage/final output bytes
  round-half-up hain. Final rgba/hex aur cumulative stages milte hain. Zero alpha
  ka hidden RGB canonical black hai. Yeh positioned gradient interpolation,
  duotone LUT, shared-foreground selection ya artistic blend-mode renderer nahin.
  No image decoding, ICC management, linear-light mixing or accessibility proof.
- **mood_hour_profile.py**: decoded MOOD export entries ko clock-hour bins mein
  count karo. bin_hours positive divisor of 24 (default 6); min_days 1..10000
  sirf distinct-date sufficiency flag deta hai, rows chhupata nahin. 0..10000
  events. Har event ka apna local hour/date use hota hai, aware offsets bhi;
  UTC conversion nahin. Mixed naive/aware allowed: travel exports ko aik zone
  mein chahiye to pehle externally normalize karo. Half-open bins, counts,
  percentages, unique local-date counts, enough_days aur busiest start hour
  milte hain. Ties earliest bin; empty percentages null aur busiest null.
  Multiple logs are samples, NOT time spent, causation, prediction or diagnosis.
  Tags ignored; no MOOD_FILE reads. Personal exports aur reports local rakho.

Duplicate review: recursive repository inventory, Sitara BATCHES and existing
RANG/MOOD source/guides/companions checked before implementation. Current
RANG handles harmonies, gradients/premultiplied interpolation, simulations,
contrast and CSS; source-over stacking of independent layers is distinct.
MOOD stores tags/timelines/stats; existing companions group tags or daily
transitions/runs, not within-day clock bins and sample-day coverage. Generic
histogram/contingency helpers are not duplicated; this adds MOOD ISO timestamp
validation, event-local bins and explicit sampling limitations. No copied
third-party source or new dependencies. Only skills/sitara/ changed.

~~~sh
python3 skills/sitara/rang_layer_stack.py --test
python3 skills/sitara/mood_hour_profile.py --test
python3 skills/sitara/rang_layer_stack.py --data '{"layers":["#f00","#0000ff80"]}'
python3 skills/sitara/mood_hour_profile.py --data '{"entries":[{"at":"2026-12-31T09:00:00","mood":"busy"}],"bin_hours":6,"min_days":2}'
~~~

Both expose compute(), selftest(), --test and --data JSON. Exactly three named
cases normal/messy/adhura cover output arithmetic/boundaries, transparent and
ordered layers, offsets and midnight, empty/tied/sparse samples, limits,
input preservation, CLI dispatch and malformed/missing/unknown fields.
Bad CLI input exits 2; failed tests exit nonzero. Stdlib only, no network,
user-state writes or import-time I/O. RANG source loads lazily on compute.

Code commits: be85bc8 (RANG), a796455 (MOOD). Saved raw sources were checked
byte-for-byte against intended source. Existing skill-selftests.yml discovers
both files and runs --test. Release gate is the final pushed revision's
Actions summary: both new companions and original RANG/MOOD modules must PASS.
Other module failures are reported separately, not used to block this scoped
round. Final task report links the verified post-documentation run; no older
or unobserved PASS is claimed in these notes.

## Naya round: mixed-surface RANG aur weekday MOOD — 2026-12-31

Existing companions extend kiye; koi naya duplicate module nahin. Asal RANG v4 / MOOD v3 APIs, router aur storage untouched. Sirf skills/sitara/ ki teen files badli hain.

rang_shared_foreground.py: optional background_levels har supplied background ke liye alag AA_normal, AA_large, AAA_normal ya AAA_large requirement leta hai. List length surfaces ke barabar; invalid names/types reject. Misal: --data '{"candidates":["#777"],"backgrounds":["#fff","#fff"],"background_levels":["AA_large","AA_normal"]}'. Is mein display surface pass aur body-text surface fail hota hai. Feasibility aur failed indices per-surface requirements se; ranking ab bhi raw worst contrast ratio aur input-order tie break hai, normalized headroom nahin. Omitted option se purana output unchanged. RANG normalize/contrast reuse, white-canvas alpha convention unchanged; full accessibility proof nahin.

mood_hour_profile.py: optional include_weekdays distinct 0..6 integers (Monday=0, Sunday=6), 1..7 items. Workweek ya weekend ke hour profiles alag dekho; misal --data '{"entries":[],"include_weekdays":[5,6]}'. Har timestamp ka OWN local weekday use hota hai, UTC conversion nahin. Excluded records bhi fully validate hote hain; total/days/busiest included events ke hain, sorted include_weekdays aur excluded_entries bhi milte hain. Sab exclude hon to empty counts/null busiest. Default payload unchanged. Yeh sampled records hain, duration, cause, diagnosis ya prediction nahin. Private exports local rakho; MOOD_FILE nahin parhta.

Duplicate review: repo Sitara inventory, BATCHES, SKILLS.md, skills/INDEX.md, RANG/MOOD source aur guides, shared-foreground aur hour-profile source inspect kiye. Existing shared selection aik uniform requirement rakhti thi; existing clock profile weekday selection nahin deta tha. Existing palette generation, gradients, layers, tag summaries aur daily transitions duplicate nahin kiye. No dependency/network/state writes/import-time I/O.

Tests:

python3 skills/sitara/rang_shared_foreground.py --test
python3 skills/sitara/mood_hour_profile.py --test

Existing normal/messy/adhura tests retained. Added mixed requirement boundaries, invalid list lengths/levels, default equivalence, defensive copies, weekday/weekend boundaries, offset-local date, fully excluded input, invalid/duplicate weekdays, excluded-invalid record rejection and filtered CLI tests. Assertions fail nonzero; invalid CLI input exits 2.

Code commits: c3c5a6b (RANG), 58cfc62 (MOOD). Saved Python sources checked exactly against intended source. Existing Skill selftests workflow discovers these --test entry points. Final release gate belongs to this documentation commit too: both upgraded companions plus original RANG/MOOD selftests must PASS on the pushed revision; final task report records that run. Other modules' failures, if any, are noted separately, not used to block this scoped round. No unobserved PASS claimed here.


## Naya round: layer opacity aur balanced logging — 2026-12-31

Existing companions upgraded, no duplicate module added:

- **rang_layer_stack.py**: optional `opacities` list has one finite real number 0..1 per layer (booleans rejected). Multiplies that layer's stored alpha without intermediate byte quantization; canvas unchanged. Zero hides a layer but does not skip color validation. None means all 1; legacy output preserved. Useful for previewing translucent brand overlays without editing source colors. Not group opacity, artistic blend modes, image rendering or linear-light compositing.
- **mood_hour_profile.py**: optional `balance_days=true` adds `day_balanced_percentages` per bucket: first compute each observed local date's mood proportions inside that bucket, then average those dates equally. Nine busy samples on one date and one khush sample on another yield 50/50 instead of raw 90/10. Raw counts, percentages, busiest bucket and min_days flags unchanged. Empty buckets have null balanced percentages; unlogged dates are not votes. Event-local date/weekday semantics and optional weekday filtering retained. These are sampled observations, not duration, diagnosis, causal claims or prediction.

Duplicate review: recursive repo inventory, SKILLS.md, skills/INDEX.md, Sitara BATCHES, original RANG v4/MOOD v3 and existing layer/hour/gradient/daily-transition companions inspected. Watermark opacity concerns rendering a text watermark on image pixels; this feature scales alpha independently in the existing abstract color layer stack. Existing hour profile weights every event; equal-date weighting is new. Existing palette/contrast, gradients, tags, daily runs and state persistence are not reimplemented. Stdlib only, no network/state writes/import-time I/O added. Original modules unchanged.

~~~sh
python3 skills/sitara/rang_layer_stack.py --data '{"layers":["#f00","#00f"],"opacities":[1,0.5]}'
python3 skills/sitara/mood_hour_profile.py --data '{"entries":[],"balance_days":true}'
python3 skills/sitara/rang_layer_stack.py --test
python3 skills/sitara/mood_hour_profile.py --test
~~~

Existing normal/messy/adhura tests retained. New tests cover zero/full/half opacity, alpha multiplication, 64 sub-byte-alpha layers (no premature rounding), input preservation, default equivalence, invalid/nonfinite/boolean/list-shape inputs, hidden-invalid colors and CLI exit 2. MOOD tests cover skewed sampling, within-day mixed moods, offset-local dates, weekday filtering, min_days, empty bins, order invariance, defensive input handling, strict booleans and CLI paths. Each selftest assertion fails nonzero. Existing workflow automatically runs both --test interfaces.

Code commits: 965bbe6257ae53d6952bdd5770c3a10779ebc4ad (RANG), c35b2f3bec07869a51e81837fae2f331d2910266 (MOOD). Saved sources checked exactly against intended text via GitHub contents API. Gate is the final pushed revision's Actions summary: both upgraded companions and original RANG/MOOD selftests must PASS. This documentation commit needs its own post-push gate; final task report links that run. No prior green run is substituted. Other modules' failures, if present, are reported separately and do not block this scoped round.

## Naya round: requirement headroom aur exact calendar lags — 2026-12-31

Existing companions upgraded; koi duplicate module nahin banaya. Original RANG v4 / MOOD v3, router aur state storage unchanged. Sirf skills/sitara/ ki teen files badli hain.

- rang_shared_foreground.py: optional ranking_mode="headroom" har surface ke contrast ratio ko us surface ke required AA/AAA normal/large threshold se divide karke minimum headroom maximize karta hai. Feasible candidates hamesha pehle, phir six-decimal minimum headroom, phir input order. minimum_headroom aur bottleneck_background_index milte hain. Is se mixed body/display requirements ke liye sirf raw worst ratio ke bajaye relative requirement margin chuna ja sakta hai. Omitted/default "worst_ratio" ka output unchanged. RANG ke rounded ratios reuse; full accessibility certification nahin.
- mood_daily_transitions.py: optional comparison_lag_days integer 1..366 exact calendar distance par observed daily labels compare karta hai. lag_comparison mein counts, conditional row probabilities aur pair_count milte hain. Misal 7 din se week-apart observations; beech ki entries hon tab bhi exact pair count hota hai. Adjacent transitions aur max_gap_days unchanged, missing dates invent nahin hote. Existing latest-daily/tie/UTC versus naive-wall semantics reuse. Empty rows null. Yeh sampled associations hain, duration, diagnosis ya future prediction nahin; exports local/private rakho.

Duplicate review: existing Sitara inventory, BATCHES history, original RANG/MOOD guides, shared-foreground and daily-transition sources plus workflow inspected. Existing shared ranking explicitly used raw worst ratio, not normalized headroom; existing daily transitions used adjacent observed dates only, not exact lag comparisons. Palettes, gradients, compositing, tag breakdown, hourly/day-balanced profiles and daily runs are not reimplemented. No third-party code copied, new dependencies, network calls, state writes or import-time I/O added.

Run from repo root:

```sh
python3 skills/sitara/rang_shared_foreground.py --test
python3 skills/sitara/mood_daily_transitions.py --test
python3 skills/sitara/rang_shared_foreground.py --data '{"candidates":["#000","#fff"],"backgrounds":["#fff","#000"],"background_levels":["AAA_normal","AA_large"],"ranking_mode":"headroom"}'
python3 skills/sitara/mood_daily_transitions.py --data '{"entries":[],"comparison_lag_days":7}'
```

Existing selftests retained. Added normalized bottleneck arithmetic, infeasible ranking, ties, default equivalence, invalid ranking modes; exact lag pairs despite intervening days, empty rows/input, UTC boundaries, year-9999 overflow guard, input preservation and invalid boolean/type/range tests. CLI dispatch continues to expose both via --data and rejects invalid input with exit 2; assertions fail nonzero.

Code commits: 504f3c1a232dcbb17f493188be27379bcbeacb67 (RANG), 500e79e7303495dc6f0154fa65789d66b6e0e0a2 (MOOD). Saved source text checked exactly against intended source. Code run Skill selftests #916 succeeded; final documentation revision still needs its own post-push gate. Final task report links that final run and individual module PASS rows; other-module failures are reported separately, not used to block this scoped round.
