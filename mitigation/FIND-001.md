# Mitigation FIND-001: Disk space leak via async document upload

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-001.md](../attack/findings/FIND-001.md)
- Layer: L4 (Application & API, proposed, to verify)
- Severity: medium
- Related: FIND-008 (no auth on upload)

## Root cause
`loader/loader_api.py:288`: the handler calls `tempfile.mkdtemp()` and never calls `shutil.rmtree()` on it, on either the success or the error path.

## Fix options
- **Wrap processing in try/finally and `shutil.rmtree(tmp_dir, ignore_errors=True)` in the finally block**
  - Where: `loader/loader_api.py:288`
  - Effort: estimate: low, to check
  - Side effects: to check
- **Use a context-managed `TemporaryDirectory()` for the upload**
  - Where: `loader/loader_api.py:288`
  - Effort: estimate: low, to check
  - Side effects: to check; the directory is removed when the context exits, so nothing may read it afterwards

## Chosen fix
open: the finding offers both options without ranking them. Owner to decide (both remove the leak at the same place).

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/re001_disk_leak.py` (`DiskLeakAsyncUpload`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261122_145623_RE-001_disk_leak_async_upload`
- Expected observation that proves fixed: After the same 10 uploads the orphaned temp directories no longer accumulate in the loader container's `/tmp` (pre: 80 KB left by ten requests). Measure with the same method as the pre run.
- Result goes to: `attack/<mode>/post/FIND-001.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
to check. The finding also notes that uploads need no authentication (FIND-008), so upload volume itself stays unbounded after this fix.

## References
`method/pasta/05_vulnerability_analysis/owasp.md` (pre-test estimate for RE-001): CWE-400 / CWE-770, OWASP LLM04 Unbounded Consumption.
