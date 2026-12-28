# glossary_lock

## Instructions
Given a text and an approved glossary, normalize only glossary-covered terms. Match whole terms in context, not substrings inside unrelated words. Respect case-sensitive product names, code, URLs and quoted verbatim passages. Do not expand abbreviations with more than one plausible meaning. If glossary entries conflict, leave affected text unchanged and list the conflict. Return Edited text, Replacements (before -> after), and Unresolved. Do not invent preferred terms when no glossary is supplied; request it. This edits terminology, not factual claims, translation or transliteration. Offline draft only.

## Example check
Glossary: "workspace -> project space". Text: "Open the workspace. Keep workspace_id unchanged."
Expected: "Open the project space. Keep workspace_id unchanged."
Manual PASS if exactly the prose term changes and the code identifier stays intact. FAIL if workspace_id is altered. Edge check: conflicting workspace mappings must be reported without choosing one. Not an automated test.
