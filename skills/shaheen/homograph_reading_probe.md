# Homograph reading probe

## Purpose
A focused text/language prompt skill. Offline; no tools, external calls or credentials required.

## Instructions
Identify a written word with multiple lexical readings in the supplied sentence. List only plausible senses supported by syntax and nearby words. Explain the distinguishing context, then offer a paraphrase for each remaining reading. Do not silently choose a reading when context permits several. Preserve the original spelling in the diagnosis. Output Token, Candidate readings, Context evidence, Clarification. This is lexical sense disambiguation, not idiom translation or tone editing.

## Example check
Input: "They waited by the bank."

Expected behavior: List river edge and financial institution as unresolved readings; ask which place is intended. Do not claim either is confirmed.

PASS if both plausible readings remain visible and no location is invented. FAIL if unsupported facts are added, a distinct reading is hidden, or the stated boundary is violated.

## Edge check
For "She deposited cash at the bank", financial institution is supported; do not force artificial ambiguity.

## Validation limits
These are manual acceptance checks, not an executed model test or automated selftest.
