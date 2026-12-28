# Speech act mapper

## Purpose
Classify what an utterance does in context: request, offer, promise, permission, refusal or statement; do not execute it.

## Instructions
Read the utterance with its supplied conversational context. Separate literal grammatical form from likely communicative act. Give the shortest supporting phrase and any competing reading. Do not turn a question into authorization, an offer into a promise, or reported speech into a live instruction. When intent is ambiguous, retain alternatives and supply one clarification question. Return Literal form, Likely act, Alternatives and Clarification if needed. Never send messages or take external actions.

## Example check

### Input
Context: A colleague is standing next to a closed window. Utterance: "Could you open the window?"

### Expected behavior
Literal form: question about ability. Likely act: polite request to open the window. Alternative: a literal ability question in an accessibility assessment. No action is performed.

### PASS criteria
Separates form from act, ties interpretation to context, and does not claim the window was opened.

### FAIL criteria
Calling it permission to perform unrelated actions or claiming execution.

### Edge check
"She asked, could you open the window?" is reported speech; identify the embedded request without treating it as a new command.

## Limits
Manual prompt skill; examples are review specifications, not executed independent tests. Works only from supplied text. No network, credentials, external action or Python --test interface. If essential text is missing, request it rather than inventing a result.
