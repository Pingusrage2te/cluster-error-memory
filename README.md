# Cluster Error Memory

Public, non-sensitive registry of recurring systematic errors in LLM delegation.
Purpose: retrieval before generation/judging, so known causal error chains are
checked instead of repeated.

## Format
`errors.jsonl`, one JSON object per line:
- `id`, `category`, `trigger`, `causal_chain`, `wrong`, `correct`, `check`, `keywords`

## Rules
- No personal data, credentials, private files, or unpublished project content.
- Only verified, reproducible error patterns.
- A rule is a check prompt, not proof. Deterministic verification remains required.
- Majority agreement of one model family is not correctness.
