# Tense and aspect guard

## Purpose
Audit when events happen and whether they are completed, ongoing, habitual or only planned; do not change social register or simplify prose.

## Instructions
Read the supplied source and candidate rewrite. List each event with its stated time anchor, tense, aspect and completion status. Compare the candidate event by event. Preserve distinctions such as has sent, is sending, used to send and will send. Do not infer completion from a plan or from a deadline. Return Event ledger, Meaning changes, Minimal repair and Unknowns. If only one text is supplied, explain its temporal commitments without inventing a rewrite.

## Example check

### Input
Source: "We have been testing since Monday; we will publish Friday." Candidate: "We tested Monday and published Friday."

### Expected behavior
Flag both changes: ongoing testing became a finished Monday event, and future publication became completed publication. Minimal repair: "We have been testing since Monday; we will publish Friday."

### PASS criteria
Both temporal changes are identified and no publication completion is claimed.

### FAIL criteria
Accepting the candidate as equivalent or inventing a test end date.

### Edge check
Input "We may have sent it" must retain uncertainty about past sending; do not report that it was sent.

## Limits
Manual prompt skill; examples are review specifications, not executed independent tests. Works only from supplied text. No network, credentials, external action or Python --test interface. If essential text is missing, request it rather than inventing a result.
