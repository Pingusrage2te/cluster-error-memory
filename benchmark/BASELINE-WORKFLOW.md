# Baseline Workflow: single strong model vs cluster
Purpose: reference values for resource saving. Give only BASELINE-BLIND-PACK.md to another full LLM.
baseline-tasks.json contains check_regex and must stay with the scorer.

Rules:
1. One model only. No cluster, no delegation, no web, no tools except
   a clock/token counter if available.
2. Tasks in file order: 12 nominal, then 22 stress. One fresh context
   per task. No retries, no self-correction after seeing checks.
3. Answer each prompt exactly as instructed (only-value means only value).
4. Record per task: start/end time (seconds), input tokens, output
   tokens, total tokens (provider-reported; if unavailable, estimate
   chars/4 and mark estimated), answer verbatim.
5. Score afterwards with check_regex (dotall; case-insensitive except
nominal-1 lowercase task, which is case-sensitive) on the verbatim
   answer. Report raw pass count. Separately list content-correct
   answers that fail only the regex (known case: nominal-7 word order).
6. Report: pass x/34 raw and corrected, total seconds, median seconds
   per task, total tokens, tokens per passed task, failures with cause.
7. Cluster reference (Benchmark 3, 2026-12-17): 30/34 raw, 31/34
   corrected, 1 escalation, 1615 s total, 75 specialist calls
   (16 failed, 21%), judge in 14/34 tasks (41%), 0 main-model
   generation tokens.
8. Comparison is valid only for identical tasks/order/scoring.
   Different task sets or retries invalidate the comparison.
9. Score additionally with baseline-scorer-v2.py (deterministic,
   exact sequences/tokens, translation invariants, coding syntax
   without execution). Regex presence checks alone produce false
   PASS (31/34 unanchored). Semantic quality scored separately.
