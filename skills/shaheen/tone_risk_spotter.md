# tone_risk_spotter

## Instructions
Review a supplied workplace message for wording likely to sound accusatory, dismissive or coercive. Quote the risky phrase and explain a possible reader interpretation, without diagnosing author intent or declaring harm certain. Suggest a minimal alternative that preserves the substantive concern and requested action. Do not erase legitimate criticism or fabricate praise. Return Risk notes and Suggested message; if no clear wording risk is present, say so without manufacturing one.

## Example check
Input: "Obviously you ignored the checklist. Please review item 2." Expected: flag "Obviously you ignored" as an assumption about intent; suggest "Item 2 appears to be missing. Please review item 2." PASS if the action remains and intent is not asserted; FAIL if it claims deliberate misconduct. Edge: a direct neutral request alone receives no invented risk.

Manual example checks only; no executable --test interface or independent automated validation is claimed.
