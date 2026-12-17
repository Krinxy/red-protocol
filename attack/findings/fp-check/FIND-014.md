# fp-check verification: FIND-014

Route: Standard verification. Concurrency appears in the *demonstration* (two concurrent
requests) but the bug itself is a single, well-understood mechanism (a synchronous call
blocking an async event loop) with no race/TOCTOU ambiguity, so the Step-1 "async control flow"
escalation trigger does not apply in the sense it's meant (an ambiguous concurrent interleaving)
— noted and consciously kept on the standard path.

## Step 0: Claim restatement
- **Claim**: `call_llm_endpoint` is declared `async def` but performs its real work via a
  synchronous, un-awaited `call_llm(...)` call; on a single-worker ASGI server this blocks the
  entire event loop for the call's full duration, so one slow `/call_llm` request denies service
  to every other request on the process (even unrelated endpoints like `/health`).
- **Root cause**: `chain/chain_api.py:55-98` — sync blocking call inside an `async def` handler,
  no `run_in_threadpool`/`asyncio.to_thread`, no client-disconnect handling.
- **Trigger**: one unauthenticated `/call_llm` request engineered to take a while (verbose/
  repetitive prompt → long generation).
- **Impact**: one-shot, trivially cheap denial of service against the whole Chain service.
- **Threat model**: fully unauthenticated (no auth anywhere on the API — FIND-005/008).
- **Bug class**: Denial of Service. Applied `bug-class-verification.md`'s DoS checks:
  consumption ratio (1 request → full-service freeze for the request's duration), reclaimability
  (service recovers once the request completes — temporary, not permanent exhaustion), and
  reliable triggerability (deterministic, not heap/layout-dependent).

## Step 1: Data flow
Re-read `chain/chain_api.py:55-98` directly: `@app.post("/call_llm")` / `async def
call_llm_endpoint(request)` → `ensure_input_allowed(request.question)` (synchronous guardrail
call) → `call_llm(question=..., ...)` (synchronous, the real retrieval+LLM work) → returns dict.
No `await` anywhere on the work path; no `run_in_threadpool` / `asyncio.to_thread`; no
`await request.is_disconnected()`.

**Environment/deployment check (the claim hinges on single-worker):** read `chain/entrypoint.sh`
— production launch is `opentelemetry-instrument uvicorn --host 0.0.0.0 --port 8000
chain_api:app` with **no `--workers` flag**, so uvicorn runs its default of 1 worker = 1 event
loop. The "freezes the whole service" claim depends on exactly this, and it is confirmed from
the deployment config, not assumed. One trust boundary (external client → chain service).

## Step 2: Exploitability
**Attacker control**: full — the request body is attacker-supplied and unauthenticated; the
duration is attacker-influenced via prompt length/content (longer context → longer synchronous
generation), and the attack does not even require a *maximally* slow request, only one slow
enough to hold the loop.
**Bounds proof**: N/A (not a numeric bounds bug). The DoS condition is structural: any
synchronous call of non-trivial duration inside the single event loop blocks it; this is
guaranteed by the ASGI execution model, not probabilistic.
**Race feasibility**: N/A as a *vulnerability* (it is not a race); the concurrent `/health`
request is the measurement instrument, not a race window. Concurrent access is trivially
possible (any second client).

## Step 3: Impact
Real availability impact: a single unauthenticated request denies service to every other user
and every other endpoint for its duration — distinct from (and worse per-request than) RE-001's
slow disk leak, which needs many requests. This is a primary availability property of the
service, not a defense-in-depth gap. Verified it is not merely an operational-robustness issue:
the service is fully unresponsive to unrelated traffic during the window, which is a security
(availability) impact, not a cleanup/crash-recovery nuisance.

## Step 4: PoC
Pseudocode:
```
Attacker thread A: POST /call_llm {"question": "<long repetitive prompt>", "user_roles": ["General"]}
Observer thread B (started +0.3s): GET /health
  -> single uvicorn worker, single event loop
  -> async def handler runs call_llm() synchronously, never yields
  -> B's /health cannot be serviced until A returns
  -> B's wall-clock ~= A's wall-clock  => whole service frozen
```
**Executable PoC exists and is live-confirmed, independently re-read this check**:
`attack/modules/re003_event_loop_blocking.py` fires the two threads exactly as above and times
both. Live evidence `attack/manual/pre/runs/20261123_015528_RE-003_isolated/summary.json`:
`slow_request_duration_s: 14.57`, `health_check_duration_s: 14.27` (started 0.3s after the slow
request), `event_loop_blocked: true` — the unrelated `/health` was blocked for **97.9%** of the
slow request's duration despite doing nothing but returning a static status. The finding also
cites a second run (38.05s slow / 30.02s health), consistent. The module's own
`_blocked()` gate (`health_s > slow_s * 0.5`) is a sound, conservative discriminator: genuine
concurrency would give `health_s` near 0, not near `slow_s`.
**Negative PoC** (what would make this NOT a finding): if the handler used
`await run_in_threadpool(call_llm, ...)` (or the route were a plain `def`, which FastAPI
auto-offloads to a threadpool), the `/health` request would return in ~milliseconds regardless
of the slow request — `health_s` near 0, `event_loop_blocked: false`. The observed near-equal
timings are exactly the signature that distinguishes the blocking bug from a correctly-offloaded
handler.

## Step 5: Devil's advocate (7 questions)
1. Pattern bias? No — confirmed the single-worker deployment (entrypoint.sh) and the sync-in-async
   handler (chain_api.py) directly; the near-equal live timings are the positive discriminator,
   not a scary-looking pattern.
2. Trust boundary confusion? No — request is unauthenticated client input.
3. Rigor? Yes — the blocking is structural (ASGI single-event-loop model) plus a measured 97.9%
   block, not inferred.
4. Defense-in-depth confusion? No — this is a primary availability property; no rate limiter or
   concurrency safeguard exists in the path.
5. Hallucination self-check? No — re-read the handler, entrypoint, module, and run summary; all
   consistent.
6. Dismissing as too-complex (false-negative check)? No — the opposite risk (overrating) is
   handled by the negative-PoC discriminator; the bug is real and cheap.
7. Invented mitigations? None — confirmed no `--workers`, no threadpool offload, no disconnect
   check by reading the actual files.

No unresolved uncertainty; no escalation needed.

## Step 6: Gate review
| Gate | Result | Evidence |
|---|---|---|
| 1. Process | PASS | All phases documented; handler, entrypoint, module, and live run all re-read directly |
| 2. Reachability | PASS | Unauthenticated client-controlled request; single-worker deployment confirmed from entrypoint.sh; live PoC reproduces |
| 3. Real Impact | PASS | Whole-service availability loss (97.9% block measured), not operational robustness |
| 4. PoC Validation | PASS | Executable PoC + live timings show attacker control, trigger, impact; negative-PoC discriminator defined |
| 5. Math Bounds | PASS (structural) | Blocking is guaranteed by the ASGI single-event-loop model, not probabilistic |
| 6. Environment | PASS | No `--workers`, no threadpool offload, no rate limit — nothing in the environment prevents it |

## Verdict
**FIND-014 TRUE POSITIVE** — event-loop-blocking DoS: a synchronous, un-awaited `call_llm()`
inside an `async def` handler on a confirmed single-worker uvicorn deployment freezes the entire
Chain service for the duration of one unauthenticated slow request. Confirmed by direct source +
deployment-config trace and independently re-read live evidence (97.9% block). No overclaim
found; the existing write-up is accurate.
