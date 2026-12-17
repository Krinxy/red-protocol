# Mitigation FIND-014: One slow /call_llm request freezes the entire Chain service

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-014.md](../attack/findings/FIND-014.md)
- Layer: L6 (Runtime & language, proposed, to verify)
- Severity: critical
- Related: FIND-001 (same family: resource exhaustion)

## Root cause
`chain/chain_api.py:55-98`: `call_llm_endpoint` is declared `async def` but calls `call_llm(...)` synchronously, never awaited and never off-loaded, with no disconnect handling. It gets neither async's benefits nor a plain sync route's automatic thread-pool handling.

## Fix options
- **Make the route genuinely async: an async LLM client and async Chroma calls throughout the call chain**
  - Where: `chain/chain_api.py:55-98` and the whole call chain
  - Effort: high, to check (touches the whole chain)
  - Side effects: larger refactor, to check
- **Keep the call synchronous but run it off the event loop: `await run_in_threadpool(call_llm, ...)` (Starlette helper) or `await asyncio.to_thread(call_llm, ...)`**
  - Where: `chain/chain_api.py:55-98`
  - Effort: estimate: low, to check
  - Side effects: thread-pool size now bounds concurrency, to check

## Chosen fix
open: the finding offers both without ranking them. Owner to decide.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/re003_event_loop_blocking.py` (`EventLoopBlockingDos`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: direct timed concurrent-request test (one slow `/call_llm`, a concurrent `GET /health` started 0.3 s later); module run `attack/manual/pre/runs/20261123_015528_RE-003_isolated`
- Expected observation that proves fixed: The `/health` latency no longer tracks the slow request's duration (pre: 79-98% of it).
- Result goes to: `attack/<mode>/post/FIND-014.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Whether N concurrent slow requests compound additively or queue strictly FIFO is not characterized (finding's re-test note); both are bad. Test it to size the availability impact.

## References
`method/pasta/05_vulnerability_analysis/owasp.md` (pre-test estimate for RE-003): CWE-400, OWASP LLM04.
