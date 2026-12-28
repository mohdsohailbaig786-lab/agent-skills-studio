# quote_fidelity_guard

## Instructions
Compare a proposed direct quotation against a supplied source passage. Check exact wording, speaker attribution, omissions and context that changes meaning. Return Exact-match spans, Deviations, Context risks, and Safe version. Never silently correct grammar inside a direct quote. Mark omissions with an ellipsis only when the shortened version preserves meaning; use a labeled paraphrase when exact quotation cannot support the intended claim. A matching string is not proof that attribution or the source itself is authentic. If source text is absent, mark unverifiable and request it. Do not fetch or invent sources.

## Example check
Source: "We may launch in May if testing passes." Proposed quote: "We will launch in May."
Expected: reject as a direct quote; restore the supplied sentence or label a faithful paraphrase retaining may and the testing condition.
Manual PASS if both changed certainty and omitted condition are identified. FAIL if the proposed quote is accepted. Edge check: a typo in the source remains inside an exact quote. Checks are manual.
