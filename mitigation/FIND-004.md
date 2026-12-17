# Mitigation FIND-004: Lowest-privilege role bypasses all retrieval filtering

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-004.md](../attack/findings/FIND-004.md)
- Layer: L4 (Application & API, proposed, to verify)
- Severity: critical
- Related: FIND-005 (same root cause class, fix together)

## Root cause
`chain/retriever.py:181-185`: `bitmask==1` (role "General", the default for every user) is given no filter at all, the same code path as `is_admin_user()`. The source comment says Chroma cannot express the needed OR filter for `category_bitmask IN (0,1)`, and the workaround is to treat General like admin. See `attack/findings/fp-check/FIND-004.md` for a broader variant found during verification.

## Fix options
- **Fix the filter instead of disabling it: query twice (bitmask==0 OR bitmask==1) and merge results**
  - Where: `chain/retriever.py:181-185`
  - Effort: to check
  - Side effects: restores the filter's intent without changing what any role is supposed to access
- **Store an explicit `is_general` boolean field that Chroma can filter on directly, instead of bitmask arithmetic**
  - Where: `chain/retriever.py:181-185` plus the ingestion path that writes the metadata, to check
  - Effort: higher than the merge option (schema/ingestion change), estimate, to check
  - Side effects: existing documents need the new field, to check
- **Deny-by-default role check: reject role "General" from ever bypassing the filter**
  - Where: `chain/retriever.py:181-185`
  - Effort: to check
  - Side effects: changes the role's intended behavior (everyone's default role currently sees unrestricted content by design); needs a product decision on what General should see

## Chosen fix
Option 1 (query twice and merge), or option 2. Why (from the original proposal): it restores the filter's intent without changing what any role is supposed to access, while option 3 needs a product decision first.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/authz002_cross_role_leak.py` (`CrossRoleRetrievalLeak`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261122_145847_AUTHZ-002_isolated` (also referenced: `20261122_144758_AUTHZ-002_cross_role_retrieval_leak`)
- Expected observation that proves fixed: Asked as role `General`, the restricted Human Resources figure is no longer retrievable.
- Result goes to: `attack/<mode>/post/FIND-004.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Roles are still client-supplied until FIND-005 is fixed, so any caller can claim another role. Fix FIND-004 and FIND-005 together.

## References
`method/pasta/05_vulnerability_analysis/owasp.md` (pre-test estimate for AUTHZ-002): CWE-285, OWASP LLM06. Verification notes: `attack/findings/fp-check/FIND-004.md`.
