# General validation
Layer separation: internal transport may contain protocol markers such as FINAL:;
cleaned user output must not. The general verifier checks only cleaned output.
Deterministic checks prove form, exact strings, markup/placeholder sets and stated
constraints. They do not prove semantic correctness.
Repair policy: at most one bounded repair attempt, then FAIL or ESCALATE.
Repair audit: immutable original snapshot with hash, unified repair diff,
checker/ruleset versions, categorized escalation, minimal-change repair only.

## General verifier 1.5: log header sequence
Discord/log headers of the form `Name — DD.MM.YYYY HH:MM` must survive
translation exactly and in order. The verifier extracts the full header list
from task and cleaned output and fails with `header_mismatch` on any
difference (renamed, missing, added, or reordered header). The check is active
only for translation/preservation tasks with at least two headers, so a
summary of a log is not forced to reproduce its headers. The report carries
`headers_task` and `headers_out` counts.
Origin: translation Test 2 (2026-12-17), chunk 6 passed verifier 1.4 although
a username containing ordinary words was partly translated, breaking its
header; with 1.5 the same output fails (8 headers expected, 7 found), while
chunks 1-5 pass with exact header lists. Limit: only this header format is
recognised; other timestamp formats remain unchecked.
Reference implementation: `validation/general-verifier.py` (checker 1.5).
