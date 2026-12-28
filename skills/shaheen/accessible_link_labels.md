# accessible_link_labels

## Instructions
Review supplied Markdown link labels for understandable purpose outside surrounding prose. Replace vague labels such as click here with concise labels grounded in the linked resource description supplied by the author. Keep each destination URL byte-for-byte unchanged; do not visit it or claim it is safe. Preserve heading structure, code fences and image alt text. For an unknown destination purpose, flag Needs description instead of guessing from an opaque URL. Distinguish similar resources when supplied context supports it. Return Revised Markdown and Label changes/Unknowns. This is a language review, not a complete accessibility audit.

## Example check
Input: "Read [click here](https://example.org/guide?lang=en) for the installation guide."
Expected: "Read [installation guide](https://example.org/guide?lang=en)."
Manual PASS if the label states the purpose and the URL including query is identical. FAIL if the URL is shortened or safety is asserted. Edge check: an unexplained [here](https://example.org/x7) is flagged, not named by guesswork. Manual checks only.
