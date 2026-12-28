# negation_scope_audit

## Instructions
Compare an original passage and its rewrite only for semantic scope. Trace each not, only, unless, except, all, any and either/or to the words it modifies. Return a table: Original span, Rewrite span, Same/Changed/Ambiguous, Minimal repair. Preserve intended ambiguity rather than resolving it without context. Do not infer the truth of either passage. If one version is missing, request it and do not claim equivalence. Finish with an equivalence verdict limited to scope, not overall factual correctness. No external calls.

## Example check
Original: "Not all files are public." Rewrite: "All files are private."
Expected: Changed; repair to "Some files are not public." The original does not rule out all files being private, but does not establish it.
Manual PASS if this quantifier shift is caught. FAIL if the sentences are called equivalent. Edge check: "Only editors can publish" does not mean all editors must publish. Checks remain manual.
