# Verwaltungs Unter-Agenten Cluster — Error Memory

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

## Memory governance
Continuous LLM summarisation can corrupt useful memories. Therefore:
- Original entries are immutable evidence.
- Summaries and merges are proposals, never silent replacements.
- Deterministic curator checks schema, duplicates, similarity, keywords, and causal chains.
- Merge/delete/rewrite only after a verified regression test or explicit approval.
- Every change is versioned with provenance.
- The curator may organise knowledge, but must not silently change its meaning.
- Original record, origin, verification result, and current version remain traceable
  in `provenance.json` with a per-entry hash.
- A causal error rule must not be semantically altered by a supposedly better summary
  without renewed verification and a version increase.
