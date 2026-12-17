# Extractor Memory
Deterministic task router. No LLM. Version 1.0, 2026-12-17.
## Rules
- Hilfsarbeiter (local Qwen2.5-1.5B): only tiny tasks <=280 chars:
  classification, extraction, only-value. Never long text, code, translation.
  Cause: Test 1, 3/3 batches escalated, 20.3 min wasted.
- Facharbeiter (keyless specialists, 2 parallel, shared pool max 2):
  coding Nemotron Ultra + GLM 5.3; reasoning Ultra + Flint;
  fast Solar Mini + Nemotron Lightning; localisation Solar + Kilo Auto;
  long Ultra + Solar; vision Super VL + Nano Omni; fallback Kilo Auto + OpenRouter.
- Category by keyword rules; explicit category overrides extractor.
- Disagreement: judge Nemotron Ultra, FINAL marker extraction.
- General verifier final gate; failure or no specialist: ESCALATE to Muse subagent.
## Known risks
- Keyword misclassification; judge correlated with coding/reasoning specialist;
  shared rate limit (~200 req/h/IP claim); GLM upstream rate-limited.
## Change rule
Extractor rule changes require version bump and regression case. No silent edits.
