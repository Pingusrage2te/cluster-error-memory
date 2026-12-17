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

## 1.8: executable acceptance contracts (2026-12-17)

Origin: Minesweeper programming test, same day. Specification limits
(line limits, required API, forbidden constructs) existed only as prose
in prompts. Four of five cluster outputs violated their line limit and
no check fired; a core-logic bug and four wrong test assertions also
passed structural validation. Prose requirements are not enforcement.

Fix: `--contract-file` JSON, written before generation, enforced by the
verifier: `max_lines`, `min_lines`, `max_chars`, `min_chars`,
`required`/`forbidden` as `{id, pattern}` regex lists, `end_marker`,
`language` and `code_only` overrides. Violations fail as
`contract_max_lines`, `contract_required_missing:<id>`,
`contract_forbidden_found:<id>`, `contract_end_marker_missing` etc.
The delegating runner additionally supports an operator-supplied
acceptance command (`--accept-cmd`, no shell, timeout, expected output
marker) so independent specification tests run inside the cluster path;
failure escalates instead of releasing.

Regression: contract/health suite 10/10 (contract pass, max-lines,
required-missing, forbidden-found, end-marker cases plus route-health
demotion), verifier regression 12/12 unchanged. Real fast-mode run with
contract and independent acceptance test passed in 1.3 s total.

Limits: contract regexes check presence/absence, not semantics; a
required pattern can be satisfied by a comment. Acceptance tests remain
necessary for behaviour. Contract quality is the spec author's duty.

## 1.9-1.11: end marker position, code length ratio, code fences (2026-12-17)

- 1.9: contract end marker must appear in the last non-empty line;
  trailing text after the marker fails.
- 1.10: length-ratio prose heuristic no longer applies to declared
  code-only output (it false-failed 4/4 valid code outputs).
- 1.11: markdown fences in code-only output fail as `code_fence`;
  fences pass syntax checks as template literals but break at runtime
  when embedded in HTML.

## Generalized defect classes (two game builds, 2026-12-17)

Observed across Minesweeper and Sokoban, stated generally:
producer/consumer interface mismatch (array vs map, 2D vs flat, field
names, status enums, return values); state-to-view gap (logic correct,
entities never rendered); format leak in code-only output (fences,
duplicate class definition colliding in the delivered artifact);
incomplete state machine (terminal state, visible feedback, follow-up
state); undo snapshot taken after mutation; wrong operand and
off-by-one; parser symbol table not specified; tests inventing layout
and semantics instead of following fixtures; route-pool exhaustion by
one failing prompt (fast mode now caps route attempts at 3).
Countermeasures: one binding interface specification in every partial
prompt, contract forbids redefinition and fences, integrated acceptance
loading components together as delivered with user-action simulation and
visibility assertions per entity type, independent solver/property
verification, exact fixtures for generated tests.
