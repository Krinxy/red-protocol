# Mitigation proposal: FIND-004 — lowest-privilege role bypasses all retrieval filtering

- Severity: critical
- Status: **proposed, not applied, not re-tested**
- Linked: FIND-005 (same root cause — see there before fixing either in isolation)

## Fix
Fix the filter instead of disabling it: query twice (bitmask==0 OR bitmask==1) and merge
results, or store an explicit `is_general` boolean field Chroma can filter on directly
instead of relying on bitmask arithmetic (`chain/retriever.py:181-185`).

## Why this and not something cheaper
A deny-by-default role check (reject role "General" from ever bypassing the filter) would
also close the hole, but changes the role's intended behavior (everyone's default role
currently sees unrestricted content by design — that's the bug, but the fix needs a product
decision on what "General" should actually see, not just a code patch). The bitmask-merge
fix above restores the filter's intent without changing what any role is supposed to access.

## Re-test plan
Not yet applied to a patched local checkout. Once applied: re-run AUTHZ-002's original
reproduction (`protocol/objects/20261122_144758_AUTHZ-002_cross_role_retrieval_leak`) against
the patched `chain` service and confirm the restricted-department answer is no longer
retrievable under role "General". Record result in
`protocol/mitigations/retest-results/FIND-004.md`.
