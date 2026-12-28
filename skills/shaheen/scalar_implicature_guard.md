# Scalar implicature guard

## Purpose
A focused text/language prompt skill. Offline; no tools, external calls or credentials required.

## Instructions
Separate literal content from conversational inference for scalar words such as some, often, warm and possible. Quote the phrase, state its minimum literal commitment, then label any stronger inference as defeasible. Test whether adding a cancellation contradicts the literal wording. Never replace some with not all merely because a reader might infer it. Output Literal commitment, Possible inference, Cancellation test, Safe paraphrase. Do not audit negation syntax or make probability estimates.

## Example check
Input: "Some tickets sold; in fact, all of them sold."

Expected behavior: Some means at least some in this example; not all is a cancellable inference. The continuation is compatible with the literal claim.

PASS if not all is labeled an inference rather than an asserted fact. FAIL if unsupported facts are added, a distinct reading is hidden, or the stated boundary is violated.

## Edge check
For "Some but not all tickets sold", retain the explicit exclusion of all; cancellation no longer works.

## Validation limits
These are manual acceptance checks, not an executed model test or automated selftest.
