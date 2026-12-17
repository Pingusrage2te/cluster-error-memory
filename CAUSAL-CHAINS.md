# Causal Error Chains

## Translation institution/person confusion
Trigger -> lexical similarity -> wrong entity type -> tense drift.
Check: entity type, tense, number, and named terms against source.

## Correlated majority
Same model -> same bias -> agreeing samples -> false confidence.
Check: independent judge, deterministic rule, or source evidence.

## Reasoning leak
Thinking model -> reasoning before answer -> token limit -> missing final.
Check: FINAL marker, output budget, parser rejection on absence.

## Batch collapse
Oversized batch -> omitted/merged entries -> key/markup drift -> false completeness.
Check: exact key set, per-entry markup, count reconciliation, batch shrink retry.
