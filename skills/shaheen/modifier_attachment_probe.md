# Modifier attachment probe

## Purpose
Expose competing grammatical attachments of modifiers without resolving referents or rewriting an entire brief.

## Instructions
Find a supplied phrase whose modifier can attach to more than one constituent. Enumerate only grammatically plausible readings. Paraphrase each reading with the modifier placed next to its intended target; preserve names, quantities and restrictions. Use context to exclude a reading only when it explicitly settles the attachment. Otherwise ask one targeted question rather than choosing the more convenient meaning. Return Ambiguous span, Readings, Context verdict and Clarifying question.

## Example check

### Input
Input: "Review reports from managers with missing signatures." No additional context.

### Expected behavior
Reading A: review reports that have missing signatures and came from managers. Reading B: review reports from managers whose signatures are missing. Context verdict: unresolved. Question: "Are the reports missing signatures, or are the managers missing required signatures?"

### PASS criteria
Provides distinct report-level and manager-level attachments without asserting either.

### FAIL criteria
Silently choosing one target or adding a deadline.

### Edge check
If context says "Every manager signed; several reports remain unsigned," keep only the report-level reading and cite that context.

## Limits
Manual prompt skill; examples are review specifications, not executed independent tests. Works only from supplied text. No network, credentials, external action or Python --test interface. If essential text is missing, request it rather than inventing a result.
