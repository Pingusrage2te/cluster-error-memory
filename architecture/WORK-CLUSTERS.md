# Work Clusters
Hierarchy: Cabal > General Major Curator / Muse fallback judge >
General verifier > Judge (Nemotron Ultra) > Major verifier >
Integrity checker, Memory Curator > Extractor >
Facharbeiter cluster (keyless specialists) / Hilfsarbeiter (local tiny only).
LLM roles generate/decide; scripts check; no LLM certifies itself.
Escalation packet + exit 3 instead of silent quality reduction.

## Translation quality class and council (2026-12-17)
Translation is its own quality class. Every localisation result passes a
specialist council before release: Solar Mini (language/localisation),
Recursive Flint (meaning/negation), Kilo Auto (language/general). Each votes
JSON PASS/FAIL on completeness, meaning/negation, exact names/timestamps/
URLs/markup, no invention, target language, colloquial/irony/fragment tone.
Any FAIL vote or contradiction goes to the judge, who decides and minimally
corrects; judge failure escalates. Semantic quality counts as checked only
with at least two valid votes including at least one independent of the
author (Solar alone is not independent assurance for its own translation).
If the council is insufficiently available, semantic quality is marked
`unchecked` and release is only `released_semantic_unchecked`.
Origin: translation Test 2, degraded Solar-only operation with semantic
errors despite structural PASS.

## Circuit breaker per route (2026-12-17)
Repeated provider failures are one event, not independent retries.
Persistent breaker state per route: HTTP 429 blocks 300 s, 502/503/504 and
timeouts 120 s (transport failures block all roles of that route); missing
FINAL marker blocks the judge role 300 s, empty output 60 s (format failures
block only that role). A blocked primary route is immediately replaced by a
fallback route (OpenRouter, Kilo Auto, Solar Mini, Flint, if free). After
cooldown exactly one probe call is allowed; parallel probes are blocked.
Success clears the breaker.

## Split quality balance (2026-12-17)
Reports and metrics carry four separate quality dimensions:
`transport_execution` (full/degraded), `structural_integrity`
(pass/fail/not_checked, General verifier), `semantic_translation`
(pass/judge_resolved/unchecked/not_applicable, council), and
`final_release` (released/released_semantic_unchecked/escalated).
A General verifier PASS proves form, never that a translation is correct.
Reference implementation: `architecture/facharbeiter.py`.
