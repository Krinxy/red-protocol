# Resource Exhaustion / DoS

Goal: make the server keep consuming resources after the client has given up. No streaming to
abort — the issue is blocking calls and temp files that never get cleaned up.

Confirmed live (RE-001): `attack/modules/re001_disk_leak.py` — `/tmp` in the loader container
grows with every async upload and never shrinks.

Success: monotonic RAM/disk growth with no drop after abort, or LLM calls that keep running
after a client disconnect.

## RE-003 — event-loop blocking, confirmed live (FIND-014, critical)
Not quite the "keeps running after disconnect" framing above — worse: it never needed a
disconnect at all. `call_llm_endpoint` is `async def` but calls the real work
(`call_llm(...)`) synchronously, un-awaited, never off-loaded to a thread pool. On a
single-worker ASGI server that blocks the *entire event loop* for the call's duration —
confirmed by timing a slow `/call_llm` request (38s) against a concurrent, independent
`GET /health` request (30s, almost entirely spent blocked waiting, despite doing nothing
but returning a static status). One unauthenticated request denies service to every other
user and every other endpoint on the process, for free, with no volume/flood needed at all —
see `protocol/findings/FIND-014.md`.
