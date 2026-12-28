# Use–mention distinction

## Purpose
A focused text/language prompt skill. Offline; no tools, external calls or credentials required.

## Instructions
Distinguish a word being used to refer to something from a word being mentioned as a linguistic object. Mark mentioned strings consistently using quotation marks or code formatting appropriate to the document; do not alter literal code or quoted source text. Explain any unresolved ambiguity instead of guessing the intended referent. Output Span, Use or mention, Reason, Minimal edit. This checks metalinguistic reference, not quotation accuracy or ordinary pronoun resolution.

## Example check
Input: "Cat has three letters. The cat is sleeping."

Expected behavior: Edit the first sentence to "‘Cat’ has three letters." Leave the second as an ordinary reference to an animal.

PASS if only the mentioned word is marked and the animal sentence keeps its meaning. FAIL if unsupported facts are added, a distinct reading is hidden, or the stated boundary is violated.

## Edge check
For a direct quotation, preserve its bytes and put the diagnostic outside the quote; do not silently fix quoted wording.

## Validation limits
These are manual acceptance checks, not an executed model test or automated selftest.
