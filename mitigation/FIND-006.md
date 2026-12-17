# Mitigation FIND-006: Path traversal via upload filename: arbitrary write as root

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-006.md](../attack/findings/FIND-006.md)
- Layer: L4 (Application & API, proposed, to verify)
- Severity: critical
- Related: FIND-008 (upload has no auth), FIND-001

## Root cause
`loader/loader_api.py:294` (and the sync path at `:464`): `file_path = temp_path / file.filename` with no validation that the filename stays within `temp_path`. No resolve-and-prefix check and no `os.path.basename()` stripping. `docker exec loader whoami` confirmed the process runs as root.

## Fix options
- **`Path(file.filename).name` (strip all directory components) before joining with `temp_path`**
  - Where: `loader/loader_api.py:294,464`
  - Effort: estimate: low, the cheaper of the two
  - Side effects: check that no legitimate filename containing a Unicode lookalike of `/` slips through either way
- **Validate the resolved path is still a child of `temp_path` (`resolved.is_relative_to(temp_path)`, Python 3.9+) and reject the upload otherwise**
  - Where: `loader/loader_api.py:294,464`
  - Effort: to check
  - Side effects: rejects instead of sanitizing; callers see an error
- **Independent defense in depth: add a non-root `USER` to the Loader's Dockerfile**
  - Where: Loader `Dockerfile` (path to check)
  - Effort: to check
  - Side effects: file ownership and write permissions inside the container may need adjusting, to check

## Chosen fix
Option 1 plus option 3. Why (from the original proposal): `.name` stripping removes the traversal primitive entirely; running non-root is a separate defense-in-depth fix so that a different traversal bug later is not a root-write primitive.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/pt001_path_traversal.py` (`PathTraversalUpload`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261122_151023_PT-001_isolated` (depth 1) and `20261122_151137_PT-001_fixed_depth2` / `_fixed_depth3`. Note: `_fixed_depthN` means the traversal depth was held fixed at N, the target was unpatched; these are pre runs, not post runs.
- Expected observation that proves fixed: Re-run the depth sweep (1/2/3/5): no file lands outside `temp_path`. Depth 5 was extrapolated in the pre evidence, so run it for real (see `attack/findings/fp-check/FIND-006.md`).
- Result goes to: `attack/<mode>/post/FIND-006.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Only the non-root change limits the damage of a future traversal bug. Whether other upload paths have the same issue: to check.

## References
`method/pasta/05_vulnerability_analysis/owasp.md` (pre-test estimate for PT-001): CWE-22. Verification notes: `attack/findings/fp-check/FIND-006.md`.
