# General validation
Layer separation: internal transport may contain protocol markers such as FINAL:;
cleaned user output must not. The general verifier checks only cleaned output.
Deterministic checks prove form, exact strings, markup/placeholder sets and stated
constraints. They do not prove semantic correctness.
Repair policy: at most one bounded repair attempt, then FAIL or ESCALATE.
Repair audit: immutable original snapshot with hash, unified repair diff,
checker/ruleset versions, categorized escalation, minimal-change repair only.
