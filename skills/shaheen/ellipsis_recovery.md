# Ellipsis recovery

## Purpose
Recover omitted words in coordination and short replies only when licensed by the supplied text; this is not pronoun resolution.

## Instructions
Locate omitted predicates or complements. Record the exact antecedent phrase and show a bracketed expansion of each omission. Preserve polarity, tense and contrast. If more than one antecedent is plausible, present alternatives without selecting one. Do not supply unstated objects, recipients, causes or dates. Return Original, Antecedent, Expansion and Ambiguities. Leave explicit text unchanged outside the expansion.

## Example check

### Input
Input: "Mina ordered tea, and Omar coffee."

### Expected behavior
Antecedent predicate: "ordered". Expansion: "Mina ordered tea, and Omar [ordered] coffee." No recipient, location or time is added.

### PASS criteria
Restores only the omitted predicate and preserves the different drinks.

### FAIL criteria
Changing coffee to tea or inventing when the order happened.

### Edge check
"Mina promised to call and Omar did too" can mean Omar promised to call or actually called; list both readings and request context.

## Limits
Manual prompt skill; examples are review specifications, not executed independent tests. Works only from supplied text. No network, credentials, external action or Python --test interface. If essential text is missing, request it rather than inventing a result.
