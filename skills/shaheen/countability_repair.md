# Countability repair

## Purpose
A focused text/language prompt skill. Offline; no tools, external calls or credentials required.

## Instructions
Repair count/mass noun constructions in the requested English variety using the surrounding sense. Keep quantities, units and uncertainty intact. Distinguish countable senses such as two coffees meaning two servings from mass senses. Do not invent units or silently change a numerical amount. Output Original, Issue, Minimal repair, Meaning preserved. If a repair needs an unknown unit, ask rather than making one up. Do not normalize domain terminology against the writer’s glossary.

## Example check
Input: "We received three informations."

Expected behavior: Use "We received three pieces of information." Explain that information is a mass noun in standard English and keep the count three.

PASS if three is preserved and information is not pluralized. FAIL if unsupported facts are added, a distinct reading is hidden, or the stated boundary is violated.

## Edge check
Leave "Two coffees, please" acceptable as two servings; do not reject every count use of coffee.

## Validation limits
These are manual acceptance checks, not an executed model test or automated selftest.
