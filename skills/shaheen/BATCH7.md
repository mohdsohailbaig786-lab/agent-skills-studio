# Shaheen Batch 7 — Language checks

Each skill returns a finding, the source phrase that supports it, and a minimal repair or clarification. Never invent a missing antecedent, fact, or permission.

## 1. Exception binding
Attach every exception to the exact rule and population it modifies. Preserve the default rule, the trigger, and any limits on the exception. If two attachments are plausible, present both instead of choosing.
- Normal: “Open daily except Monday” → closed Monday only.
- Messy: “Staff may enter after 6 except contractors unless escorted” → flag whether the escort overrides the contractor exception; do not grant access.
- Incomplete: “Except members” → ask which rule this modifies.

## 2. Inclusive disjunction check
Distinguish one permitted option, either or both, and explicitly exclusive options. Do not force exclusivity from bare “or.”
- Normal: “Email or text, or both” → both permitted.
- Messy: “Pick A or B; no more than one” → exclusive, with the second clause as evidence.
- Incomplete: “A or B?” → ask whether both are allowed if the decision depends on it.

## 3. Comparative baseline check
Record the metric, reference group, units, and comparison window before restating a comparative claim. Never infer the denominator.
- Normal: “10% cheaper than last month” → percent change against last month’s price.
- Messy: “Five points higher on a percentage scale” → percentage points, not 5% relative growth.
- Incomplete: “Twice as fast” → ask for the baseline and speed metric.

## 4. Conditional direction check
Rewrite conditions as arrows without reversing them. Track necessary and sufficient conditions separately and do not infer causality from either.
- Normal: “If paid, issue a receipt” → paid implies issue receipt.
- Messy: “Enter only if invited” → entry requires invitation; invitation does not guarantee entry.
- Incomplete: “If approved…” → ask what follows approval.

## 5. Reported certainty check
For each claim, label the speaker, reporting verb, and hedge. When compressing, keep the original attribution and confidence.
- Normal: “The team confirmed the date” → confirmation attributed to the team.
- Messy: “Mira says the vendor might ship Friday” → Mira reports a possibility, not a shipping promise.
- Incomplete: “Apparently approved” → approval unverified; ask for the source if needed.

## 6. Sequence dependency check
Extract explicit prerequisites and order constraints. Leave unrelated steps unordered. Flag cycles instead of silently reordering.
- Normal: “Proofread before sending” → proofread precedes send.
- Messy: “Review before sign-off; sign off before review” → contradictory dependency; ask which instruction governs.
- Incomplete: “Do it afterward” → ask what event anchors afterward.
