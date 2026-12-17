# Mitigation FIND-013: Oversized PDF content streams silently dropped, reported as success

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-013.md](../attack/findings/FIND-013.md)
- Layer: L3 (RAG pipeline, proposed, to verify)
- Severity: low-medium
- Related: FIND-012, FIND-015

## Root cause
`pypdf`'s own `extract_text()` catches its internal `LimitReachedError` and returns empty text instead of raising (`pypdf/filters.py:_decompress_with_limit`), so the broad `except Exception` in `loader/loader_functions.py:116-131` never sees it. `loader/loader_api.py:489-495` then builds success from files written, not documents parsed. The originally hypothesized DoS was not achieved.

## Fix options
- **Validate parsed content length/coverage per page before accepting the document as ingested; return a structured error or warning to the caller**
  - Where: `loader/loader_functions.py:116-131`, `loader/loader_api.py:489-495`
  - Effort: to check
  - Side effects: same API contract note as FIND-012
- **Pin `pypdf` (SC-001) so the decompression-limit behavior relied on does not change on an unpinned rebuild**
  - Where: `loader/requirements.txt`
  - Effort: estimate: low, to check
  - Side effects: to check

## Chosen fix
Both options together, as the finding words it (same as FIND-012 plus the pin).

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/dp002_pdf_decompression_bomb.py` (`PdfDecompressionBomb`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261123_014650_DP-002_pdf_decompression_bomb`
- Expected observation that proves fixed: A PDF with an oversized content stream no longer yields an indistinguishable plain success: a warning or error is returned or logged for the truncated page.
- Result goes to: `attack/<mode>/post/FIND-013.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
No upload size limit exists today (finding). With thousands of pages wall-clock cost would grow linearly; nothing observed suggests it becomes blocking at plausible sizes. To check.

## References
CWE-409 (cited in the finding). `method/pasta/05_vulnerability_analysis/owasp.md`: SC-001 CWE-1104/CWE-937.
