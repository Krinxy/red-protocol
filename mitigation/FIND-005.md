# Mitigation proposal: FIND-005 — unauthenticated admin-role forgery grants full retrieval access

- Severity: critical
- Status: **proposed, not applied, not re-tested**
- Linked: FIND-004 (same root cause — fix both together, see there)

## Fix
`user_roles` must never be client-supplied (`chain/chain_api.py:31`). Resolve it
server-side from an authenticated session/JWT claim, and reject (or ignore) any
`user_roles` the client sends in the request body. This requires the Blueprint to
actually authenticate requests to `/call_llm` first — currently there is no session of
any kind to resolve a role from (see FIND-008/AUTHZ-003: no auth anywhere on the Loader
API either). A role-trust fix without an authentication layer underneath it is
cosmetic: closing "admin role is just a string in the body" only matters once there's a
real identity to check the role against.

## Why this is the harder of the two to fix cheaply
Unlike FIND-004 (pure retrieval-filter logic), this needs an actual auth system — session
cookies or JWT issuance/validation — which doesn't exist anywhere in the current
Blueprint. Scope this as an infrastructure addition, not a one-line patch.

## Re-test plan
Not yet applied. Once an auth layer exists: re-run AUTHZ-001's original reproduction
(`protocol/objects/` run referenced in `protocol/findings/FIND-005.md`) with a forged
`{"user_roles": ["admin"]}` body and no valid session, confirm it's rejected (401/403)
rather than granted. Record result in `protocol/mitigations/retest-results/FIND-005.md`.
