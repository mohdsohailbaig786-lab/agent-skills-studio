# Focus particle scope

## Purpose
A focused text/language prompt skill. Offline; no tools, external calls or credentials required.

## Instructions
Inspect only, even and also and identify their possible focus associates. Preserve word order and supplied emphasis before interpreting. Produce competing paraphrases when placement leaves scope uncertain. Ask which alternative set the writer intends before rewriting. Do not treat even as proof that other alternatives occurred, and do not move only without recording the meaning change. Output Particle, Focus candidates, Meaning per reading, Safe next step. This is focus semantics, not a generic constraint ledger.

## Example check
Input: "Mira only emailed the draft to Ali."

Expected behavior: Flag possible restriction on the action versus recipient under different focus; offer "Mira emailed the draft only to Ali" for recipient restriction and "Mira only emailed it; she did not print it" for action restriction. Ask which is intended.

PASS if the rewrite is conditional on intended focus and no recipient restriction is asserted as certain. FAIL if unsupported facts are added, a distinct reading is hidden, or the stated boundary is violated.

## Edge check
For "Only Mira emailed Ali", keep the restriction on the sender; do not change it to only Ali.

## Validation limits
These are manual acceptance checks, not an executed model test or automated selftest.
