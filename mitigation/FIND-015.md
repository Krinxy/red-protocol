# Mitigation FIND-015: Silent-ingestion-failure is systematic: 4/6 benchmarked cases drop all content

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-015.md](../attack/findings/FIND-015.md)
- Layer: L3 (RAG pipeline, proposed, to verify)
- Severity: medium
- Related: FIND-012, FIND-013

## Root cause
Same two stacked issues as FIND-012. (1) Per-format dependency gaps: `python-docx` and `markdown` are both missing; nothing in `loader/requirements.txt` pins or smoke-tests each `loader_mapping` entry's runtime dependency (SC-001). (2) The response contract never carries a per-file document count; `success` is built from files written (`loader/loader_api.py`). A fourth failure mode: unsupported extensions are filtered out before the try/except exists (`loader/loader_functions.py:115`), so there is no exception and no log line.

## Fix options
- **Base `success`/`files_processed` on documents actually loaded and non-empty after splitting**
  - Where: `loader/loader_api.py`
  - Effort: to check
  - Side effects: API response contract changes (as FIND-012)
- **Startup smoke test per `loader_mapping` entry: round-trip one real file through each loader class, once per deployment/image build**
  - Where: loader startup / build, to check
  - Effort: to check
  - Side effects: to check

## Chosen fix
Both options together. Why (from the finding): the smoke test would have caught the `markdown` gap and the `python-docx` gap immediately.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/dp003_silent_ingestion_benchmark.py` (`SilentIngestionBenchmark`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261123_040022_DP-003_silent_ingestion_benchmark_v3`
- Expected observation that proves fixed: The 4 cases that silently dropped content now either ingest or are reported as failures in the response.
- Result goes to: `attack/<mode>/post/FIND-015.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Worth extending the benchmark to the other `loader_mapping` failure modes after a fix, e.g. whether a genuinely empty `.md`/`.csv`/`.txt` now reports `docs_loaded=0` correctly or the fix adds a false negative.

## References
`method/pasta/05_vulnerability_analysis/owasp.md`: SC-001 CWE-1104/CWE-937, OWASP LLM05 Supply Chain. CWE-392 as cited in FIND-012.
