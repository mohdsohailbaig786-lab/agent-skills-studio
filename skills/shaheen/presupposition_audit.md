# Presupposition audit

## Purpose
Find assumptions smuggled into questions and statements, separately from explicit assertions; this is not a general brief assumption register.

## Instructions
Inspect supplied wording for triggers such as again, still, stop, too, factive verbs and loaded questions. Quote only the minimal trigger. Separate what is explicitly asserted, what the wording presupposes and what the supplied context actually establishes. Treat linguistic presuppositions as defeasible, not verified facts. Offer a neutral alternative that does not force acceptance of unsupported premises. Preserve any supported premise. Return Trigger, Presupposition, Context support and Neutral wording.

## Example check

### Input
Context: No prior delay is documented. Wording: "Why did your team miss the deadline again?"

### Expected behavior
Trigger: "again"; presupposes an earlier missed deadline. The question also takes the current miss for granted. Neither miss is established by the supplied context. Neutral wording: "Was the deadline met? If not, what happened?"

### PASS criteria
Distinguishes the current and prior presumed misses and avoids asserting either.

### FAIL criteria
Reporting repeated failure as fact or asking a replacement question that still assumes a miss.

### Edge check
"If the team missed it again, notify me" is conditional: do not assert that a current miss occurred.

## Limits
Manual prompt skill; examples are review specifications, not executed independent tests. Works only from supplied text. No network, credentials, external action or Python --test interface. If essential text is missing, request it rather than inventing a result.
