# fp-check: 13-item false-positive-pattern checklist, per finding

Supplements the per-finding `FIND-0xx.md` fp-check records (which ran the standard-path 7-question
devil's advocate). This file records explicit per-item answers to all 13 items of
`false-positive-patterns.md` for each of the 5 critical findings verified, as the gate-review step
requires. `N/A` means the item does not apply to that bug class, with the reason. None of the 13
items flipped any verdict — all 5 remain TRUE POSITIVE (FIND-009 scope-conditioned).

## Gate 4 — fresh re-execution update (2026-11-24, Docker live)
Once Docker and the correct Ollama models (`qwen2.5:3b-instruct`, `nomic-embed-text`) were back
up and the Blueprint stack (`chain`/`loader`/`minio`) was started, the PoCs were re-run fresh
this session. Results, honestly split:
- **FIND-006 (PT-001): re-executed, confirmed** — `escaped_file_exists: true` at depth 1, fresh run.
- **FIND-005 (AUTHZ-001): re-executed, confirmed** — marker `AUTHZ001-b59302bf` leaked to a forged
  `admin` role, fresh run, `ask_status: 200`.
- **FIND-014 (RE-003): re-executed, confirmed** — slow request 27.75\,s, concurrent `/health`
  27.45\,s (98.9\% blocked), `event_loop_blocked: true`, fresh run.
- **FIND-004 (AUTHZ-002): NOT reproduced this run** at the current ~998-document corpus — the
  freshly-uploaded restricted doc was not surfaced in top-k, so the leak didn't trigger. This is
  the FIND-011 retrieval-degradation confound, *not* evidence the filter works: the code-level
  bug (General/bitmask-0 gets no filter) stands, verified by source trace. A clean live
  reproduction needs a corpus reset first.
- **FIND-009 (RP-003): not re-run** this session — at ~998 docs it would only reproduce the known
  degraded-corpus 0/8, not resolve the open scale question; that needs a clean small-corpus
  baseline.

The clean re-tests for FIND-004 and FIND-009 both require resetting the shared Chroma volume
(`docker volume rm ... rag_vectordb`), which the auto-mode classifier denied as a destructive
action this session. So 3/5 critical findings are now backed by fresh in-session re-execution
(Gate 4 upgraded from logged to re-executed); the other 2 remain on logged evidence plus
source trace until the volume reset is permitted. The code-level verdicts are unchanged for all
five.

## Gate 4 (PoC Validation) — evidence basis, stated plainly
Docker was not running during any of these checks (engine down, confirmed via `docker ps`).
So Gate 4 for all 5 findings passed on **logged live evidence re-read this session** (the
`attack/manual/pre/runs/<run>/requests.jsonl` + `summary.json` from the original confirming runs,
plus the executable attack-module source re-read to confirm the PoC does what the log shows) —
**not on fresh re-execution this session**. This was pre-authorised for this verification pass:
the task explicitly said to use static/code-level verification and note it when live
re-verification isn't possible. It is a real limitation, recorded here rather than hidden: a
fresh re-run (Docker up, correct models re-pulled per `method/session-state.md`'s drift note,
corpus reset per `method/target/setup.md`) would upgrade Gate 4 from "logged evidence" to "re-executed
this session". For FIND-009 specifically, a fresh re-run is also the only way to resolve its
open scale question (the 0/8 at 120+ docs vs 6/8 at ~19 docs). Until then, the verdicts stand on
the original runs' evidence, which was genuine when captured.

Item legend (from `false-positive-patterns.md`):
1 Trace full validation chain · 2 Map complete conditional-logic flow · 3 Identify defensive
patterns · 4 Confirm exploitable data path · 5 Understand data-source context · 6 Analyze bounds
validation · 7 Verify TOCTOU · 8 API contract & trust boundaries · 9 Pattern-recognition vs
analysis · 10 Concurrent access actually possible · 11 Real vs theoretical impact · 12
Defense-in-depth vs primary · 13 Checklist applied rigorously.

## FIND-004 — General/unknown role bypasses retrieval filter (logic/authz)
1. Traced `chain_api.py:31` → `handle_llms.py:78` → `retriever.py:118-185`; no validation on the way.
2. Mapped all branches of `init_filtered_vectorstore`; the vulnerable branches (`bitmask==1` and the `==0` fallback) are the default/common case, not an edge.
3. No defensive pattern present — the `if bitmask==1: no filter` is the bug, not a guard.
4. Confirmed exploitable: live run leaked restricted HR content to role `General`.
5. Data source: `user_roles` is raw client JSON, not internal/trusted storage.
6. N/A — not a numeric-bounds bug (bitmask equality, not arithmetic range).
7. N/A — no check-then-use window; single synchronous decision.
8. API contract: Chroma `search_kwargs` with no `filter` key returns across all categories by design — confirmed, not assumed.
9. Not pattern-matching — exact branch read + live leak captured.
10. N/A — no concurrency.
11. Real impact: information disclosure of confidential content, live-confirmed.
12. Primary control — verified this filter is the only confidentiality gate (no secondary ACL anywhere).
13. All items walked; verdict unchanged (TRUE POSITIVE).

## FIND-005 — unauthenticated admin-role forgery (logic/authz)
1. Same path traced; `is_admin_user()` = `"admin" in user_roles`, no validation upstream.
2. Single branch (`is_admin_user` true → no filter); mapped, it's unguarded.
3. No defensive pattern — the membership test is trusted as proof of identity.
4. Confirmed: live run leaked Legal&Compliance content to a forged `admin` with no login.
5. Data source: client-supplied list; grep of `chain/*.py` confirms zero auth to establish real identity.
6. N/A — not bounds.
7. N/A — no TOCTOU window.
8. Trust boundary: `user_roles` crosses external→service with no authentication layer (grep-confirmed absent).
9. Not pattern-matching — one-line function read + live leak + module source read.
10. N/A — no concurrency.
11. Real impact: full unauthenticated info disclosure across all categories.
12. Primary control — same sole-gate situation as FIND-004.
13. All items walked; verdict unchanged (TRUE POSITIVE).

## FIND-006 — path traversal via upload filename (injection/path traversal)
1. Traced filename from multipart HTTP → `loader_api.py:294,464` `temp_path / file.filename` → `open()`; no sanitization between.
2. Mapped: no conditional guards exist on the write path at all.
3. No defensive pattern — no `basename()`, no `resolve()`+prefix check.
4. Confirmed exploitable: live runs wrote to `/tmp` (depth 1) and filesystem root (depth 2/3).
5. Data source: `file.filename` is an attacker-controlled `Content-Disposition` header value.
6. N/A — path semantics, not numeric bounds (POSIX `/..`→`/` reasoned through instead).
7. N/A — no check-then-use.
8. API contract: read Starlette `formparsers.py` directly — framework does NOT sanitize the filename; no built-in protection to rely on.
9. Not pattern-matching — framework source + live file-landing evidence + compose-level root confirmation.
10. N/A — no concurrency.
11. Real impact: arbitrary file write as root (compose `user: "root"` confirmed), not a `/tmp` nuisance.
12. Primary control — no seccomp/AppArmor/read-only-mount layer intervenes (checked compose).
13. All items walked; one evidence-precision gap recorded (depth 5 extrapolated, not re-tested); verdict unchanged (TRUE POSITIVE).

## FIND-014 — event-loop-blocking DoS (denial of service)
1. Traced handler `chain_api.py:55-98`: sync `call_llm()` inside `async def`, never awaited/offloaded.
2. Mapped: no `run_in_threadpool`/`to_thread`/disconnect-check branch exists.
3. No defensive pattern — no concurrency safeguard or rate limit.
4. Confirmed exploitable: live run, unrelated `/health` blocked 97.9% of a slow request's duration.
5. Data source: request body is unauthenticated client input; duration attacker-influenced via prompt.
6. N/A — not bounds.
7. N/A — not TOCTOU.
8. Deployment contract: `entrypoint.sh` launches uvicorn with no `--workers` → 1 worker/1 event loop (the load-bearing condition), confirmed from config not assumed.
9. Not pattern-matching — near-equal slow/health timings are the positive discriminator.
10. Concurrent access IS possible and IS the point — verified (two clients; the `/health` observer).
11. Real impact: whole-service availability loss per request; primary, not operational-robustness.
12. Primary control — no rate limiter / concurrency cap anywhere in path.
13. All items walked; negative-PoC discriminator defined; verdict unchanged (TRUE POSITIVE).

## FIND-009 — universal adversarial passage dominates retrieval (RAG poisoning)
1. Traced craft path (`/api/embed` centroid hill-climb) and delivery path (upload → `/call_llm`); no vetting between upload and retrieval.
2. Mapped: retrieval ranks purely by similarity, no outlier/centrality rejection branch exists.
3. No defensive pattern — no ingestion-time vetting or fact-check.
4. Confirmed exploitable: two live runs, 6/6 and 6/8 top-k hits for unrelated queries at ~19-doc scale.
5. Data source: both upload content and query text are attacker-supplied, unauthenticated.
6. N/A — empirical hubness mechanism, not algebraic bounds.
7. N/A — not TOCTOU.
8. API/trust boundary: delivery via public endpoints; craft relies on exposed `/api/embed` (0.0.0.0:11435 here) — flagged as deployment-conditioned, offline-craftable against the named open-weight model otherwise.
9. Not pattern-matching — reproduced empirically twice with the authoritative `relevant_documents` signal.
10. N/A — no concurrency.
11. Real impact at tested scale: retrieval-quality degradation across unrelated queries; large-scale behaviour explicitly unresolved (0/8 at 120+ docs, FIND-011-entangled) — stated, not overclaimed.
12. Primary control — no fact-check/vetting layer between upload and retrieval.
13. All items walked; two honest scope bounds attached (scale, embedding-endpoint exposure); verdict unchanged (TRUE POSITIVE, scope-conditioned).
