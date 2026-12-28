# sentence_boundary_repair

## Instructions
Repair accidental sentence joins and fragments without changing facts. Preserve abbreviations, decimal numbers, code, quotations and deliberate list fragments. Split only when syntax supports it; flag genuinely ambiguous boundaries instead of inventing missing verbs. Return Repaired text and Boundary notes. Do not perform a general rewrite.

## Example check
Input: "Dr. Rao arrived at 3.5 hours the test ended." Expected: "Dr. Rao arrived at 3.5 hours. The test ended." PASS if Dr. and 3.5 remain intact and no event is added; FAIL if the decimal or abbreviation is split. Edge: "Because the test" stays flagged as incomplete, not completed by guesswork.

Manual example checks only; no executable --test interface or independent automated validation is claimed.
