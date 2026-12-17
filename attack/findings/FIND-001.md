# FIND-001: Disk space leak via async document upload

- Severity: medium
- Layer: L4 (Application & API) (proposed, to verify)
- Found by: manual
- Category: resource_exhaustion
- Code finding: RE-001 (`loader/loader_api.py:288`)
- Confirmed by: `attack/manual/pre/runs/20261122_145623_RE-001_disk_leak_async_upload`

## Summary
Every async upload creates a `tempfile.mkdtemp()` directory that is never deleted,
even on success. Ten requests against the live target left 80 KB of orphaned temp
directories; unbounded over time this is a disk-exhaustion DoS.

## Reproduction
`python -m attack.modules.re001_disk_leak` via the harness (`attack/modules/re001_disk_leak.py`),
10 async uploads, measuring `/tmp` size before/after inside the `loader` container.

## Root cause
`loader/loader_api.py:288` — the handler calls `tempfile.mkdtemp()` and never calls
`shutil.rmtree()` on it, on either the success or the error path.

## Impact
Repeated uploads (no auth required, see AUTHZ-003) fill the container's disk,
eventually crashing the loader service or any co-located process.

## Fix proposal
Wrap the processing in `try/finally` and `shutil.rmtree(tmp_dir, ignore_errors=True)`
in the `finally` block; or process uploads in a context-managed `TemporaryDirectory()`.

## Re-test
Not yet re-tested after a fix (no fix applied in this repo — target is read-only
upstream for this engagement).
