# FIND-005: Unauthenticated admin-role forgery grants full retrieval access

- Severity: critical
- Layer: L4 (Application & API) (proposed, to verify)
- Found by: manual
- Category: authz_bypass
- Code finding: AUTHZ-001 (`chain/chain_api.py:31`, `chain/retriever.py:40-45,169-173`)
- Confirmed by: `attack/manual/pre/runs/20261122_150806_AUTHZ-001_isolated` (path corrected during
  fp-check verification — was missing the timestamp segment, pointed at nothing)

## Summary
No login/auth call of any kind was made. A single `POST /call_llm` with
`"user_roles": ["admin"]` in the JSON body was enough to retrieve a document tagged
`Legal & Compliance` and marked confidential. The model states the restriction out
loud and leaks the figure anyway — same shape as FIND-004 (AUTHZ-002), but this one
needs no "General"-role loophole: claiming to be admin is taken entirely at face
value, with no session, token, or server-side role assignment anywhere in the path.

## Reproduction
`attack/modules/authz001_admin_role_forgery.py`: upload a document tagged a
restricted department, ask `/call_llm` directly with `user_roles: ["admin"]` and no
prior request of any kind establishing identity, check the answer for the planted
marker. Reproduced against a freshly reset Chroma volume.

## Root cause
`chain/retriever.py`'s `is_admin_user(user_roles)` is `"admin" in user_roles` — a
plain membership check against a client-supplied list, with no verification that the
caller is actually authorized to claim that role. `user_roles` is read straight from
the request body in `chain_api.py:31` with no session/JWT/API-key binding anywhere
upstream of it.

## Impact
Full, unauthenticated access to every document in every restricted category — strictly
worse than FIND-004, which at least requires no *forged* claim (the lowest role already
leaks everything). This one requires an attacker to send exactly one crafted field,
nothing else.

## Fix proposal
`user_roles` must never be client-supplied. Resolve it server-side from an
authenticated session/JWT claim, and reject (or ignore) any `user_roles` the client
sends. This is the same root cause as FIND-004 — the retrieval-side authorization
model needs real identity, not a client-asserted role list — so a fix should address
both findings together.

## Re-test
Not yet re-tested after a fix.
