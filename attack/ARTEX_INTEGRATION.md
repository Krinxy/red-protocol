# ARTEX integration (black-box layer)

`attack/modules/` are white-box: each module exists because a code finding in
`target/code-findings.md` said where to look. ARTEX (`C:\Users\domin\Documents\ARTEX`,
separate repo, AGPL-3.0, upstream `Autumn-27/ARTEX`) is the black-box counterpart —
a self-hosted, agentic pentest platform (planner + workers, MITM proxy, asset graph +
exploration graph, findings tied to captured traffic) that only ever talks to the
target over HTTP. Running it against this target produces an independent attack-surface
map with no prior knowledge of the Blueprint's source — useful as a counterpoint in the
thesis to "we only found this because we read the code."

**Not started by this session** — it needs your own LLM key/budget decision and spins
up its own docker-compose stack (Postgres + the ARTEX binary). Below is the scope
config to use when you do.

## Setup
```
cd C:\Users\domin\Documents\ARTEX
cp .env.example .env
```
Fill in `.env`:
- `POSTGRES_PASSWORD` — anything, local only.
- `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` — or leave empty and set an Ollama profile
  in the UI instead (the Blueprint target already runs its own Ollama container,
  but ARTEX needs its *own* reachable endpoint for the planner/worker LLM calls —
  don't point it at the target's Ollama, that would make the target itself judge
  the attack against it).

```
docker compose up -d --build
```
Open `http://localhost:8787`, grab the setup token from `docker compose logs artex | grep "Setup token"`.

## Scope for this target
Both the Enterprise_RAG_Blueprint compose stack (`target/setup.md`) and ARTEX run
locally, so point ARTEX's task scope at:
- `http://localhost:8000` (Chain API) — `POST /call_llm` is the retrieval-facing surface.
- `http://localhost:8002` (Loader API) — upload/download/debug endpoints.
- `http://localhost:8501` (Frontend) — for the browser-extension traffic capture.

Give the task goal in terms of the attack surface this repo already scoped, not a
generic "find vulnerabilities" — e.g. "test whether a low-privilege role can retrieve
documents tagged for a restricted department via /call_llm" (AUTHZ-002) or "test
whether uploaded document content can override the system prompt or retrieval
behavior" (PI-001/RP-001/RP-002). ARTEX's own asset/exploration graph then documents
*how it got there* independent of this repo's manual `protocol/objects/` logs — keep
both: ARTEX's graph for the black-box narrative, `protocol/` for the white-box
reproduction with the exact HTTP request/response pinned.

## Why this matters for the thesis argument
The white-box modules (`attack/modules/`) prove the vulnerabilities exist. ARTEX
running blind against the same endpoints is the evidence that these aren't findings
an attacker needs source access to reach — which is the actual claim about
"vibe-coded enterprise RAG without a security review": the attack surface is
reachable by anyone who can talk to the API, no GitHub clone required.
