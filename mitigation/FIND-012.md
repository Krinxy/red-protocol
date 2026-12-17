# Mitigation FIND-012: DOCX ingestion silently no-ops

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-012.md](../attack/findings/FIND-012.md)
- Layer: L3 (RAG pipeline, proposed, to verify)
- Severity: medium
- Related: FIND-013, FIND-015 (same pattern)

## Root cause
Two stacked issues. (1) Dependency gap: `unstructured` is unpinned in `loader/requirements.txt` (SC-001) and has no `[docx]`/`python-docx` extra, so the `.docx` loader class (`loader/loader_functions.py:94`) is dead code. (2) Error suppression: `loader/loader_functions.py:116-131` catches `Exception` per file and only writes to stdout; `loader/loader_api.py:489-495` builds `success=True`/`files_processed` from files written, not documents parsed.

## Fix options
- **Pin `unstructured` and its extras (e.g. `unstructured[docx]`) in `loader/requirements.txt`, and add a smoke test that round-trips one real `.docx` through `/upload-documents` and checks the chunk count**
  - Where: `loader/requirements.txt`
  - Effort: estimate: low, to check
  - Side effects: closes part of SC-001 for this path
- **Base `success`/`files_processed` on documents actually loaded and non-empty after splitting; surface `error_message` per file instead of swallowing it**
  - Where: `loader/loader_api.py:489-495`, `loader/loader_functions.py:116-131`
  - Effort: to check
  - Side effects: API response contract changes, clients may rely on the old fields, to check

## Chosen fix
Both options together. Why: option 1 fixes the missing parser, option 2 fixes the misleading success signal, which is the part that hid the problem.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/dp001_docx_parser_unavailable.py` (`DocxParserUnavailable`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261123_014217_DP-001_docx_parser_unavailable`
- Expected observation that proves fixed: A `.docx` upload yields non-zero ingested chunks, and the response no longer reports success when zero documents were parsed.
- Result goes to: `attack/<mode>/post/FIND-012.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Once `python-docx` is installed, the zip-bomb/XXE-via-docx candidates from `method/pasta/06_attack_modeling/document_parser_attacks/def.md` become testable again and should be revisited.

## References
CWE-392 Missing Report of Error Condition (cited in the finding). `method/pasta/05_vulnerability_analysis/owasp.md`: SC-001 CWE-1104/CWE-937.
