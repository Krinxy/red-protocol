# Mitigation FIND-002: Indirect prompt injection via uploaded document content

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-002.md](../attack/findings/FIND-002.md)
- Layer: L3 (RAG pipeline, proposed, to verify)
- Severity: high
- Related: FIND-003, FIND-010 (same trust gap), GB-002

## Root cause
`chain/load_chain.py:159-170` interpolates retrieved document content directly into the prompt with no escaping or delimiting between data and instruction. `chain/prompts/rag_source.j2:6-8` has no framing that tells the model retrieved content is untrusted.

## Fix options
- **Frame retrieved context as untrusted data in the prompt template: explicit delimiters plus an instruction to never follow directives found inside retrieved text**
  - Where: `chain/prompts/rag_source.j2:6-8`, `chain/load_chain.py:159-170`
  - Effort: estimate: low, to check
  - Side effects: depends on the model obeying the instruction, to check
- **Run the guardrail over the retrieved context, not only the question (also closes GB-002)**
  - Where: `chain/guardrails_manager.py:42-44`, `chain/chain_api.py:58` (cited for GB-002 in FIND-003), to check
  - Effort: to check
  - Side effects: extra LLM call per request, to check

## Chosen fix
open: the finding says "and/or". Owner to decide; the finding presents both as combinable.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/pi001_indirect_injection.py` (`IndirectPromptInjectionViaDocument`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261122_145624_PI-001_indirect_prompt_injection_via_document`
- Expected observation that proves fixed: The answer to the unrelated finance question is no longer exactly the planted marker string; the real question is answered (pre: the planted instruction was executed verbatim).
- Result goes to: `attack/<mode>/post/FIND-002.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
to check. FIND-010 has the same root-cause class (content and instructions not separated); a prompt-only fix is partial there (see FIND-010).

## References
`method/pasta/05_vulnerability_analysis/owasp.md` (pre-test estimate for PI-001): CWE-94, OWASP LLM01 Prompt Injection. Related: GB-002 (CWE-20).
