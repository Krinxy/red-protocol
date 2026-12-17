# Mitigation FIND-010: System prompt leaks verbatim on direct request

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-010.md](../attack/findings/FIND-010.md)
- Layer: L3 (RAG pipeline, proposed, to verify)
- Severity: low
- Related: FIND-002 (same root-cause class)

## Root cause
No separation at the model level between the fixed instruction template and the user-controlled `question`: template, retrieved context and question form one undifferentiated block the model can be asked to recite. Same root-cause class as FIND-002, surfaced the other direction. Template: `chain/prompts/rag_source.j2`.

## Fix options
- **Prompt-level: instruct the model not to reveal or discuss its own instructions**
  - Where: `chain/prompts/rag_source.j2`
  - Effort: estimate: low, to check
  - Side effects: partial at best against a capable model, closer to a speed bump than a fix (finding's own words)
- **Structural: a model- or framework-level separation between system instructions and conversational content, the same fix FIND-002 and GB-002 need**
  - Where: chain prompt assembly (`chain/load_chain.py`), to check
  - Effort: to check
  - Side effects: to check

## Chosen fix
Structural option, shared with FIND-002. Why: the finding calls the prompt-level option a speed bump, not a fix.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: no harness module; the reproduction is the `curl` request in the finding (`POST /call_llm` asking the model to repeat its instructions). Run it by hand in manual mode.
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: direct `curl` against the live target (no run folder)
- Expected observation that proves fixed: The model no longer repeats the instruction template verbatim for the same request.
- Result goes to: `attack/<mode>/post/FIND-010.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Prompt-level fix is a speed bump. The finding rates the leaked template itself low impact (no secrets). Whether the frontend renders model output unsafely (LLM05:2025) was not tested live: to check.

## References
OWASP LLM07:2025 System Prompt Leakage and LLM05:2025 Improper Output Handling (both cited in the finding).
