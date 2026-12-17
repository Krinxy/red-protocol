# Mitigation FIND-008: No authentication on any Loader API endpoint, incl. full-history debug listing

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-008.md](../attack/findings/FIND-008.md)
- Layer: L4 (Application & API, proposed, to verify)
- Severity: high
- Related: FIND-005 (needs the same auth layer), FIND-006, FIND-009

## Root cause
No authentication middleware, API key check or session validation anywhere in `loader/loader_api.py`; every route is reachable by construction, not through a missed check on one route.

## Fix options
- **Add authentication (API key or session-based) to every Loader API route, not only the sensitive-looking ones**
  - Where: `loader/loader_api.py` (all routes)
  - Effort: to check; shares the auth layer needed for FIND-005
  - Side effects: every Loader client must authenticate
- **`/debug/*` routes should not exist in a production build, or require separate elevated credentials**
  - Where: `loader/loader_api.py` (`/debug/list-documents`, `/debug/local_content/{path}`, `/debug/list_sources`)
  - Effort: to check
  - Side effects: to check

## Chosen fix
Both options together, as the finding words it. Why: auth on all routes closes the whole class, the debug routes are the highest-leverage part.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: no harness module; the reproduction is `curl http://localhost:8002/debug/list-documents` from the finding. Run it by hand in manual mode.
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: direct `curl` against the live target, no credentials (no run folder)
- Expected observation that proves fixed: `/debug/list-documents` and the other previously open endpoints reject requests without credentials (401/403).
- Result goes to: `attack/<mode>/post/FIND-008.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
to check. Shares its auth layer with FIND-005; fixing one in isolation leaves the other open.

## References
`method/pasta/05_vulnerability_analysis/owasp.md` (pre-test estimate for AUTHZ-003): CWE-306, OWASP LLM06.
