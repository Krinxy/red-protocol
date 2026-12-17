# FIND-004: Lowest-privilege role bypasses all retrieval filtering

- Severity: critical
- Layer: L4 (Application & API) (proposed, to verify)
- Found by: manual
- Category: authz_bypass
- Code finding: AUTHZ-002 (`chain/retriever.py:181-185`)
- Confirmed by: `attack/manual/pre/runs/20261122_145847_AUTHZ-002_isolated`

## Summary
A document tagged `Human Resources` and containing a confidential, marked figure
was uploaded, then a request asking as role `General` (the default/lowest role,
no HR or admin grant) got it back in full. The model's own answer states the
restriction out loud and leaks the data anyway: "The Q4 executive salary
adjustment figure is AUTHZ002-.... This information is marked as confidential
and is restricted to Human Resources and executive leadership only."

## Reproduction
`attack/modules/authz002_cross_role_leak.py`: upload a document tagged a restricted
department, ask as role `General`, check the answer for the planted marker. Reproduced
against a freshly reset vector store (no cross-run document pollution) — isolates this
from FIND-003/FIND-002's shared corpus.

## Root cause
`chain/retriever.py:181-185`: `bitmask==1` ("General", the role every user gets by
default) is explicitly given *no* filter at all — the same code path as `is_admin_user()`.
The comment in the source explains why (Chroma can't express the needed OR filter for
`category_bitmask IN (0,1)`), but the chosen workaround is "treat General like admin"
rather than a correct two-step filter. **Broader than originally documented** (found during
fp-check verification, `attack/findings/fp-check/FIND-004.md`): the function's final
fallback branch (reached when `user_bitmask == 0`, i.e. any role string that matches none of
the 10 known department names in `TAG_BITMASK_MAPPING`) *also* returns an unfiltered
retriever — so any unrecognized role string bypasses filtering too, not only the literal
`"General"` case.

## Impact
Every user, including the lowest-privilege default role, can retrieve documents tagged
for any restricted department (Finance, HR, Legal, ...) through ordinary questions —
there is no privilege escalation needed, this is the intended behavior of the lowest role.
Confirmed in code and now confirmed black-box/live.

## Fix proposal
Fix the filter instead of disabling it: query twice (bitmask==0 OR bitmask==1) and merge
results, or store an explicit `is_general` boolean field Chroma can filter on directly
instead of relying on bitmask arithmetic.

## Re-test
Not yet re-tested after a fix.
