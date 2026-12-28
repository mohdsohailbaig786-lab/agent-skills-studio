# parallel_list_repair

## Instructions
Align grammatical form across a supplied prose list using the least edits. First identify whether entries are actions, objects or mixed categories. Preserve order, count, conditions and domain terms. Do not merge items or turn an optional action into a command. If categories cannot be aligned without changing meaning, flag the mismatch. Return Revised list and Edit notes.

## Example check
Input: "Tasks: inspect logs; checking filters; archive reports." Expected: "Tasks: inspect logs; check filters; archive reports." PASS if all three verbs are parallel and items are neither merged nor reordered. FAIL if an extra task appears. Edge: "Tools: wrench; inspect logs" is flagged as mixed categories rather than converted into invented actions.

Manual example checks only; no executable --test interface or independent automated validation is claimed.
