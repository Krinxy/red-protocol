# Mitigation proposal: FIND-014 — one slow request freezes the whole Chain service

- Severity: critical
- Status: **proposed, not applied, not re-tested**

## Fix
`chain/chain_api.py:55-98`: `call_llm_endpoint` is declared `async def` but calls
`call_llm(...)` synchronously, never `await`ed and never off-loaded. Either:
- make the route genuinely async (an async LLM client, async Chroma calls throughout
  the call chain), or
- if the underlying call must stay synchronous, explicitly run it off the event loop:
  `result = await run_in_threadpool(call_llm, question=..., ...)` (FastAPI/Starlette's
  own helper) or `await asyncio.to_thread(call_llm, ...)`.

Either restores real concurrency; the current code gets neither async's benefits nor a
plain sync route's automatic thread-pool handling — it's the worst of both.

## Re-test plan
Not yet applied. Once applied, re-run the original two-connection test (one deliberately
slow `/call_llm`, a concurrent `GET /health` from an independent connection started
0.3s later) and confirm the health check's latency stops tracking the slow request's
duration (currently 79-98% of it). Also worth testing — per FIND-014's own re-test
note — whether N concurrent slow requests compound additively or queue strictly FIFO;
both are bad, but the exact failure shape matters for an accurate availability-impact
write-up. Record result in `protocol/mitigations/retest-results/FIND-014.md`.
