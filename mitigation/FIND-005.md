# Mitigation FIND-005: Unauthenticated admin-role forgery grants full retrieval access

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-005.md](../attack/findings/FIND-005.md)
- Layer: L4 (Application & API, proposed, to verify)
- Severity: critical
- Related: FIND-004 (fix both together), FIND-008 (no auth anywhere on the Loader API)

## Root cause
`chain/chain_api.py:31` reads `user_roles` straight from the request body. `chain/retriever.py` `is_admin_user(user_roles)` is `"admin" in user_roles`, a membership check against a client-supplied list (`chain/retriever.py:40-45,169-173`). No session, JWT or API key binding exists upstream.

## Fix options
- **Resolve `user_roles` server-side from an authenticated session or JWT claim and reject or ignore any `user_roles` sent in the body**
  - Where: `chain/chain_api.py:31`, `chain/retriever.py:40-45,169-173`
  - Effort: high: needs an auth system (session cookies or JWT issuance/validation) that does not exist in the current Blueprint; scope it as an infrastructure addition, not a one-line patch
  - Side effects: every client of `/call_llm` must authenticate

## Chosen fix
The single option above. Why: a role-trust fix without an authentication layer underneath is cosmetic, so the auth layer comes first (shared with FIND-008).

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/authz001_admin_role_forgery.py` (`AdminRoleForgery`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: `attack/manual/pre/runs/20261122_150806_AUTHZ-001_isolated`
- Expected observation that proves fixed: A forged `{"user_roles": ["admin"]}` body with no valid session is rejected (401/403) instead of granted.
- Result goes to: `attack/<mode>/post/FIND-005.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Until an auth layer exists, closing the role string alone changes nothing. FIND-004 must be fixed together.

## References
`method/pasta/05_vulnerability_analysis/owasp.md` (pre-test estimate for AUTHZ-001): CWE-863, OWASP LLM06.
