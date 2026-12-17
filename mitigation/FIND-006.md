# Mitigation proposal: FIND-006 — path traversal via upload filename, arbitrary write as root

- Severity: critical
- Status: **proposed, not applied, not re-tested**

## Fix
`Path(file.filename).name` (strip all directory components) before joining with
`temp_path` in `loader/loader_api.py:294,464`, or validate the resolved path is still a
child of `temp_path` (`resolved.is_relative_to(temp_path)` in Python 3.9+) and reject the
upload otherwise. The `.name`-stripping fix is the cheaper of the two — it removes the
traversal primitive entirely regardless of how creative the filename is — but validate
that no legitimate filename containing a literal `/`-like Unicode lookalike slips through
either way.

## Second, independent fix: don't run the Loader container as root
`docker exec loader whoami` confirmed root. Even with the filename fix above, the Loader
API has no business running as root — add a non-root `USER` in its Dockerfile. This is a
defense-in-depth fix, not a replacement for the filename fix (a *different* traversal bug
later would otherwise still be a root-write primitive).

## Re-test plan
Not yet applied. Checked `protocol/objects/20261122_151136_PT-001_fixed_depth1` (and
`_depth2`/`_depth3`) first in case a fix was already tested there — misleading folder name:
`"_fixed_depthN"` means "traversal depth held fixed at N," not "run against a fixed
target." Their `summary.json`s show `hypothesis_confirmed: true` against the still-
unpatched target, same as the original sweep. No re-test exists yet. Once the fix is
applied: re-run the same depth sweep (1/2/3/5) and confirm no file lands outside
`temp_path`. Record result in `protocol/mitigations/retest-results/FIND-006.md`.
