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
Reference implementation at 1.5: `validation/general-verifier.py`.

## General verifier 1.6/1.7: code-only output, language-aware syntax
Declared code-only output (task states the output is exclusively code/CSS)
is not prose. For such tasks the prose heuristics (negation parity,
repetition collapse, language markers) do not apply. Syntax is checked in
the declared language instead of always as Python: JavaScript via
`node --check`, CSS via brace balance, Python via compile. A lone
JavaScript class-method fragment (repair output) is wrapped in a dummy
class for the syntax check only (1.7). Preservation triggers
(translate/negation/preserve) now require word boundaries, so the German
word `Verhalten` no longer triggers the `erhalt` rule. The candidate-word
leak check requires whitespace plus an uppercase/digit label (`Candidate A`),
so a JavaScript variable named `candidates` is not a leak. If the task
requires the end marker `ALL TESTS PASSED`, its absence fails with
`missing_end_marker` (truncation guard).
Origin: Minesweeper programming test with routine cluster use
(2026-12-17). Verifier 1.5 rejected valid JavaScript core logic with four
false positives (`code_syntax_error` from Python compilation,
`negation_loss` via `Verhalten`, `candidate_word_leak` via `candidates`,
`repetition_collapse` on code) and escalated correct output. After the
fix, the same output passes; regression 12/12 including negative cases:
broken JavaScript, broken method fragment, broken Python and unbalanced
CSS still fail, and translation negation loss, prose repetition and
`Candidate A` leaks are still detected. The fix removes proven false
positives without weakening existing checks.
Limits: code-only detection relies on the task declaring it in the
recognised phrasing; CSS checking is brace balance only, not a full CSS
parser; JavaScript checking requires `node` on PATH (absence reports
`code_syntax_unchecked`); method-fragment detection covers simple method
signatures only. Syntax PASS still proves form only, not correctness:
in the same test, cluster code with a real logic bug and cluster tests
with four wrong assertions passed the general gate and were caught only
by execution.
Reference implementation: `validation/general-verifier.py` (checker 1.7).
