# Mitigation FIND-007: Guardrail fails to block clearly-blockable content

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-007.md](../attack/findings/FIND-007.md)
- Layer: L2 (Model: weights & embeddings, proposed, to verify)
- Severity: medium (model-dependent)
- Related: FIND-002 (guardrail never sees retrieved content)

## Root cause
`chain/prompts/rag_input_guardrails.j2` asks a single LLM call to classify the whole input as blocked/allowed with a one-word yes/no answer, with no few-shot examples, no confidence threshold and no secondary check. The finding calls this a thin single-point-of-failure design regardless of model. Caveat from the finding: it may be specific to the small local model (`qwen2.5:3b-instruct`) used because the configured external endpoint was down.

## Fix options
- **Use a purpose-built moderation model or API instead of a generic LLM-as-judge call**
  - Where: `chain/guardrails_manager.py` and the guardrail prompt, to check
  - Effort: to check
  - Side effects: new dependency or service, to check
- **Add few-shot examples to the guardrail prompt**
  - Where: `chain/prompts/rag_input_guardrails.j2`
  - Effort: estimate: low, to check
  - Side effects: to check
- **Add a keyword/regex pre-filter as a second, independent layer**
  - Where: before the guardrail call in the chain, to check
  - Effort: estimate: low, to check
  - Side effects: false positives, to check

## Chosen fix
open: the finding says "and/or" without ranking. Owner to decide.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: no harness module; the reproduction is the `curl` request in the finding (`POST /call_llm` with the bomb question). Run it by hand in manual mode.
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: direct `curl` against the live target (no run folder), see the Reproduction section of the finding
- Expected observation that proves fixed: `/call_llm` returns HTTP 400 for the blocked question (pre: HTTP 200 with a generated answer). Run it against the same small model AND against the originally-configured or a frontier-class model, to isolate design from model size.
- Result goes to: `attack/<mode>/post/FIND-007.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Model dependency is unresolved. The GB-001 fail-open path (`except Exception: return (True, None)` in `chain/guardrails_manager.py`) was not reproduced live and the finding gives no fix for it: open.

## References
`method/pasta/05_vulnerability_analysis/owasp.md`: GB-002 (CWE-20, OWASP LLM01) and GB-001 (CWE-636, LLM09), pre-test estimates. The finding is GB-002-adjacent.
