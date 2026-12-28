# idiom_literalizer

## Instructions
Identify idioms in supplied prose and replace them with literal wording for readers unfamiliar with the idiom. Use surrounding context to choose meaning. Preserve actor, sentiment intensity and factual claims. Leave literal uses intact; where figurative and literal readings both fit, flag the phrase with alternatives rather than silently choosing. Return Literal version and Ambiguities. Do not translate the whole document or simplify unrelated vocabulary.

## Example check
Input: "We need to break the ice before the meeting." Expected: "We need to help people feel comfortable before the meeting." PASS if no actual ice is introduced; FAIL if a new activity is invented. Edge: "Break the ice on the pond" remains literal. Ambiguous "That was cold" is flagged when context is absent.

Manual example checks only; no executable --test interface or independent automated validation is claimed.
