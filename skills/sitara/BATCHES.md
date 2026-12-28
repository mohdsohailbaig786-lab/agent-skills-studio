# Sitara batches

## Batch 1

- [image_resize](image_resize.py)
- [image_border](image_border.py)
- [contact_sheet](contact_sheet.py)
- [image_convert](image_convert.py)
- [watermark_overlay](watermark_overlay.py)
- [svg_badge](svg_badge.py)

Run each Python module with `--test`. Image commands use Pillow offline; install it separately. The standard-library checks exercise sizing, layout, validation and SVG escaping; JPEG compositing and watermark pixel checks run when Pillow is available. See repository Actions for the run tied to this commit.
