# Sitara Round 1: evidence and limits

Code commit: [5f88de8](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/commit/5f88de8).

Verified 2026-12-28: [Skill selftests run 52256382185](https://github.com/mohdsohailbaig786-lab/agent-skills-studio/actions/runs/52256382185) finished Success (14s). Its summary individually reports PASS for img_palette.py, quote_card.py, and ascii_render.py, plus all three Bijli modules and Toofan web_evidence.py. This is CI execution, not a claim of local execution or independent blind review.

Each module includes normal, messy and adhura assertions. Palette checks exact counts, comments/CRLF, scaled samples, truncated data, invalid range and extra samples. Quote checks XML escaping, logical-order Urdu/RTL, blanks/control/overlong inputs and no overwrite. ASCII checks black/white mapping, inversion, narrow images, incomplete pixels, invalid width/NaN/channel values.

No required packages or network calls. P3 is supported without Pillow; PNG/JPEG need optional Pillow and that path is not covered by CI. Transparent images must be composited explicitly. Palette is an exact-color histogram, not perceptual clustering. ASCII uses nearest-neighbor sampling. Quote output is SVG, not PNG; Urdu shaping and fonts depend on the viewer. No real visual Urdu/font validation is claimed.

Signal Desk scope check: image_skill.py is remote image generation, faith_cards.py is prayer/verse text retrieval, two_d_graphics.py is game graphics. This entry implements local exact-color analysis, image-to-ASCII, and arbitrary-text SVG quote layout, without copying their code.

Sitara remains 0 stars / Round 1 in progress until Boba independently judges it.
