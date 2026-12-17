# FIND-014: One slow request freezes the entire Chain service for every other user

- Severity: critical
- Layer: L6 (Runtime & language) (proposed, to verify)
- Found by: manual
- Category: resource_exhaustion (RE-003)
- Code finding: RE-003 (`chain/chain_api.py:55-98`) — `async def` endpoint
  wrapping a synchronous, un-awaited, blocking `call_llm(...)` call, no
  disconnect handling
- Confirmed by: direct timed concurrent-request test against the live target

## Summary
`call_llm_endpoint` is declared `async def`, but the actual work
(`call_llm(...)`) is a plain synchronous function call, never `await`ed and
never off-loaded to a thread pool. In a single-worker ASGI server (the
default for this stack), a synchronous call inside an `async def` handler
blocks the entire event loop for its full duration — meaning **no other
request of any kind can be serviced while one `/call_llm` call is in
flight**, not just other `/call_llm` calls: even an unrelated `GET /health`
request queues behind it.

Measured live: a single `/call_llm` request engineered to take a while (a
repetitive, padded question) took 38.05 s end to end. A concurrent
`GET /health` request, started independently 0.3 s later from a separate
thread/connection, took 30.02 s to complete — it sat blocked for
essentially the whole duration of the unrelated slow request, despite
`/health` doing nothing but returning a static status.

## Reproduction
```python
import threading, time, requests

def slow(): requests.post("http://localhost:8000/call_llm",
    json={"question": "What is the current project status? " * 50,
          "user_roles": ["General"]}, timeout=90)

def health(delay):
    time.sleep(delay)
    requests.get("http://localhost:8000/health", timeout=30)

t1 = threading.Thread(target=slow); t2 = threading.Thread(target=health, args=(0.3,))
t1.start(); t2.start(); t1.join(); t2.join()
```
Result: the `/health` call's wall-clock time was ~79% of the slow call's —
it was blocked waiting for the event loop, not genuinely concurrent.

## Root cause
```python
@app.post("/call_llm")
async def call_llm_endpoint(request: QuestionRequest):
    ...
    result, relevant_documents, prompt_key_result = call_llm(...)  # sync, blocking, never awaited
```
No `await`, no `run_in_threadpool`/`asyncio.to_thread`, and no client-
disconnect check (`await request.is_disconnected()`) anywhere in the handler.
Declaring a FastAPI route `async def` without actually using `await` inside
it is a well-known footgun: it opts out of FastAPI's automatic thread-pool
offload for synchronous routes (which only happens for plain `def` routes)
while gaining none of async's concurrency, because the blocking call still
monopolizes the single event-loop thread.

## Impact
Unauthenticated (no auth anywhere on this API — AUTHZ-001/003), a single
client sending one deliberately slow-to-answer question (a long context, a
large retrieved document set, or simply a verbose/repetitive prompt) denies
service to **every other user and every other endpoint on the same process**
for the duration — not a resource-exhaustion-over-many-requests problem like
RE-001, but a one-shot, trivially cheap denial of service. This is likely the
most severe availability finding in this engagement: RE-001 needs ten
requests and fills disk slowly; this needs one request and freezes the
service immediately.

## Fix proposal
Either make the route genuinely async (use an async LLM client / async
Chroma calls throughout the call chain), or, if the underlying call must stay
synchronous, explicitly run it off the event loop:
`result = await run_in_threadpool(call_llm, question=..., ...)` (FastAPI/
Starlette's own helper) or `await asyncio.to_thread(call_llm, ...)`. Either
restores real concurrency; the current code gets neither async's benefits
nor sync-route's automatic thread-pool handling.

## Re-test
Not yet re-tested after a fix. Worth also testing whether N concurrent slow
requests compound (additive queueing) or whether the server handles them in
true FIFO serial order regardless of count — both are bad, but the exact
failure shape matters for an accurate CVSS/availability-impact write-up.
