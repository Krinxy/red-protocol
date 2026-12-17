# FIND-008: No authentication on any Loader API endpoint, including a full-history debug listing

- Severity: high
- Layer: L4 (Application & API) (proposed, to verify)
- Found by: manual
- Category: authz_bypass
- Code finding: AUTHZ-003 (`loader/loader_api.py`, all routes — `/upload-documents`,
  `/debug/list-documents`, `/debug/local_content/{path}`, `/debug/list_sources`, version/view endpoints)
- Confirmed by: direct `curl` against the live target, no credentials of any kind

## Summary
Every Loader API endpoint used across this entire engagement — upload,
version listing, document viewing, and `/debug/list-documents` — was called
without ever sending a login request, a session cookie, an API key, or any
header beyond `Content-Type`. This was implicit in every other finding
(FIND-001..007 all upload without auth) but had not been written up as its
own finding. `GET /debug/list-documents` is the clearest standalone
demonstration: it returned **the complete MinIO object listing** —
`"total_objects":140` — spanning the entire engagement's history (including
documents from 11 days before the session this was checked in), with zero
authentication.

## Reproduction
```
curl http://localhost:8002/debug/list-documents
```
Returns every uploaded object's key, size and timestamp, no credentials sent.

## Incidental finding: MinIO persists across "fresh" test resets
This listing also shows that resetting `rag_vectordb` (the Chroma volume) —
the reset used throughout this engagement for isolated per-module tests —
does **not** clear MinIO's object store. Every document this engagement ever
uploaded (going back to the original PI-001/RE-001 work before this session)
is still sitting in MinIO, unauthenticated, retrievable by anyone. "Isolated"
test runs were isolated only at the vector-retrieval layer, not at the
underlying object-storage layer — worth noting for anyone reproducing the
exact numbers in `attack/findings/`, since the live document count was
never actually as clean as a fresh Chroma volume implied.

## Root cause
No authentication middleware, API key check, or session validation anywhere
in `loader/loader_api.py` — every route is reachable by construction, not by
a missed check on one specific route.

## Impact
Combined with FIND-006 (path traversal → arbitrary write as root) and the
object listing above: an attacker needs no credentials at any point to
enumerate, upload, overwrite, or (via PT-001) write outside the intended
document store entirely.

## Fix proposal
Add authentication (API key or session-based) to every Loader API route, not
just the ones that look sensitive — `/debug/*` routes in particular should
either not exist in a production build or require elevated, separate
credentials from ordinary upload access.

## Re-test
Not yet re-tested after a fix.
