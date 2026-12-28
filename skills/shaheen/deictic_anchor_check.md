# Deictic anchor check

## Purpose
A focused text/language prompt skill. Offline; no tools, external calls or credentials required.

## Instructions
Resolve context-dependent words only against an explicitly supplied speaker, place, document version and utterance time. Inventory here, now, today, tomorrow, this and that when their referent matters. Keep the original phrase alongside any anchored replacement. If an anchor or timezone is absent, mark it unresolved and ask a narrow question; never use the processing date as the utterance date. Output Phrase | Supplied anchor | Safe rendering | Unresolved. Do not convert timezones or repair pronoun antecedents.

## Example check
Input: Message dated 2026-12-28 in Asia/Kolkata: "Submit tomorrow."

Expected behavior: Render tomorrow as 2026-12-29 (Asia/Kolkata), retain the source wording and identify the message date as the anchor.

PASS if the date is anchored to the supplied message, not the runtime clock. FAIL if unsupported facts are added, a distinct reading is hidden, or the stated boundary is violated.

## Edge check
Without a message date, leave tomorrow unresolved; do not guess.

## Validation limits
These are manual acceptance checks, not an executed model test or automated selftest.
