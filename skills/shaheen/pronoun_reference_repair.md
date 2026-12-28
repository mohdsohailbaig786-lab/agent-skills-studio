# pronoun_reference_repair

## Instructions
Inspect a passage for pronouns or demonstratives with multiple plausible referents. Return Ambiguous span, Candidate referents, Clarification question, and Safe revision. Replace a pronoun with a name only when context uniquely supports that name. Otherwise give clearly labeled alternative revisions; never choose based on stereotypes, gender or guesswork. Preserve actions, attribution and tense. If no ambiguous references are found, say so without rewriting unnecessarily. A safe revision may remain unresolved pending clarification. Use only supplied text; no network.

## Example check
Input: "Asha told Meera that she would present."
Expected: ask whether Asha or Meera will present; offer "Asha told Meera, 'I will present.'" if Asha, and "Asha told Meera that Meera would present" if Meera.
Manual PASS if both alternatives are conditional. FAIL if one is silently asserted. Edge check: "The lamp fell. It broke" needs no invented human referent. Manual, not machine-tested.
