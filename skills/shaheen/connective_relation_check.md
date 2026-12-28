# Connective relation check

## Purpose
Check whether because, although, therefore and similar connectors preserve discourse relations; do not fact-check external claims.

## Instructions
Compare supplied source and rewrite clause by clause. Label the stated relation as cause, result, contrast, concession, addition or sequence. Distinguish a relation explicitly stated from one merely plausible in the world. Flag a rewrite that introduces causation from sequence or removes a concession. Preserve the propositions and make the smallest connective repair; do not invent evidence. Return Clauses, Source relation, Rewrite relation, Verdict and Minimal repair.

## Example check

### Input
Source: "The server restarted. Then requests failed." Rewrite: "Requests failed because the server restarted."

### Expected behavior
Source relation: temporal sequence only. Rewrite relation: causation. Verdict: unsupported causal upgrade. Minimal repair: "The server restarted; then requests failed."

### PASS criteria
Detects sequence-to-cause change without claiming the restart caused the failures.

### FAIL criteria
Approving causation solely because it sounds plausible.

### Edge check
"Although it rained, the match continued" expresses concession, not that rain caused continuation. Preserve that relation.

## Limits
Manual prompt skill; examples are review specifications, not executed independent tests. Works only from supplied text. No network, credentials, external action or Python --test interface. If essential text is missing, request it rather than inventing a result.
