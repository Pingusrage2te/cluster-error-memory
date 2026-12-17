# LLM Council Protocol v1.0
Position: below General verifier, above judge output release.
Deterministic General verifier remains final gate; council cannot override FAIL.
Council checks semantics deterministic scripts cannot prove.
Members (diverse, not judge model): Recursive Flint, Solar Mini, Kilo Auto.
Use only high-risk, uncertain, or General-borderline tasks; not every task
(cost: 3 external calls, shared pool).
Checks: 1 completeness 2 semantics/negation 3 format/markup
4 no invention 5 target language.
Vote: JSON verdict PASS/FAIL + failed check ids + short reason.
Majority >=2 PASS releases to General verifier; otherwise repair/escalate.
Members have specialisms (Flint reasoning/logic, Solar localisation/language,
Kilo Auto general/format) but each checks all 5 points.
Round 2 cross-check: each member reviews anonymised votes of the others
against task/output; objections recorded, majority rule unchanged.

## Translation council (2026-12-17)
Exception to "not every task": every translation/localisation result is
council-checked, because context, colloquial language, irony, and fragmented
sentences make semantic errors likely and structural checks cannot see them.
Single voting round (3 calls, no cross-check round) inside the specialist
worker, so the circuit breaker applies to council routes as well.
Roles: Solar language, Flint meaning/negation, Kilo language/general.
Any FAIL vote goes to the judge for decision/minimal correction.
Checked requires >=2 valid votes with >=1 independent of the author;
otherwise semantic quality is `unchecked` and release is conditional.
