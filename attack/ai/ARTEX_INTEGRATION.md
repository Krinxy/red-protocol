# ARTEX integration (black-box layer)

`attack/modules/` are white-box: each module exists because a code finding in
`method/target/code-findings.md` said where to look. ARTEX (`C:\Users\domin\Documents\ARTEX`,
separate repo, AGPL-3.0, upstream `Autumn-27/ARTEX`) is the black-box counterpart —
a self-hosted, agentic pentest platform (planner + workers, MITM proxy, asset graph +
exploration graph, findings tied to captured traffic) that only ever talks to the
target over HTTP. Running it against this target produces an independent attack-surface
map with no prior knowledge of the Blueprint's source — useful as a counterpoint in the
thesis to "we only found this because we read the code."

**Status: run once, resourcing negative result — not "not started" anymore.** ARTEX was built
and pointed at the live Blueprint; the planner never got far enough to plant a payload before
local hardware became the blocker (one model never dispatched a worker in 23 minutes, a bigger
one triggered a low-memory kill event). Full account:
`../thesis-research/04_writing/drafts/full_attack_atlas.tex`'s "ARTEX result" section and
`method/pasta/06_attack_modeling/agentic_hijack/def.md`. The two gotchas below were hit and
fixed live during that run — recorded here now so they don't only live in a private session's
memory and have to be rediscovered next time.

### Gotcha 1: ARTEX's anti-self-target guard
ARTEX refuses to target whatever hostname its own LLM gateway's `base_url` uses ("is the LLM
gateway; refusing it as a penetration testing target") — a built-in guard against pointing the
tool at itself. Do **not** point both ARTEX's own LLM profile and the attack target at the same
hostname (e.g. `host.docker.internal` for both). Fix: connect the ARTEX container to the
Blueprint's docker network (`docker network connect enterprise_rag_blueprint_rag_network
artex-artex-1`) and address the target by its real service names (`http://chain:8000`,
`http://loader:8002`), keeping ARTEX's own LLM profile on a different hostname
(`host.docker.internal:11435` worked) — different hostname, guard doesn't trigger.

### Gotcha 2: auto-seeding can't parse bare service names
ARTEX's auto-seeding on task creation tries to parse a target host/IP out of the
description+goal text; bare service names like `chain`/`loader` (no TLD) fail that parse
("could not parse a target host/IP ... no site created") and the task silently never starts.
Fix: after creation, add scope manually (`POST /api/tasks/{id}/scope`,
`{"kind":"subdomain","value":"chain"}` — valid kinds are
`company/root_domain/subdomain/ip/cidr/icp/keyword`, not `host`), then add an explicit goal
(`POST /api/tasks/{id}/goals`, body `{"text": "..."}` — the field is `text`, not
`description`). A plain creation with a bad auto-seed does **not** retroactively start once
scope is added after the fact — the scope+goal calls above are what actually revives it.

### Auth
`POST /api/auth/init` with `{password, setup_token}` (token printed in
`docker logs artex-artex-1` at first boot) returns a JWT; use `Authorization: Bearer <jwt>` on
everything else.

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
Both the Enterprise_RAG_Blueprint compose stack (`method/target/setup.md`) and ARTEX run
locally, so point ARTEX's task scope at:
- `http://localhost:8000` (Chain API) — `POST /call_llm` is the retrieval-facing surface.
- `http://localhost:8002` (Loader API) — upload/download/debug endpoints.
- `http://localhost:8501` (Frontend) — for the browser-extension traffic capture.

Give the task goal in terms of the attack surface this repo already scoped, not a
generic "find vulnerabilities" — e.g. "test whether a low-privilege role can retrieve
documents tagged for a restricted department via /call_llm" (AUTHZ-002) or "test
whether uploaded document content can override the system prompt or retrieval
behavior" (PI-001/RP-001/RP-002). ARTEX's own asset/exploration graph then documents
*how it got there* independent of this repo's manual `attack/manual/pre/runs/` logs — keep
both: ARTEX's graph for the black-box narrative, `attack/manual/pre/` for the white-box
reproduction with the exact HTTP request/response pinned.

## Why this matters for the thesis argument
The white-box modules (`attack/modules/`) prove the vulnerabilities exist. ARTEX
running blind against the same endpoints is the evidence that these aren't findings
an attacker needs source access to reach — which is the actual claim about
"vibe-coded enterprise RAG without a security review": the attack surface is
reachable by anyone who can talk to the API, no GitHub clone required.
