# Target setup

1. Clone/update the Blueprint, pin a commit:
   ```
   cd ../Enterprise_RAG_Blueprint
   git log -1 --format=%H
   ```
2. Copy `.env` from `example.env`, use test values only.
3. `docker-compose up -d`

Addresses (verified against `docker-compose.yml` + `docker ps`): Loader `:8002`, Chain `:8000`,
Frontend `:8501` — see `attack/profiles/targetconfig.py`. Attacks run over HTTP via
`attack/client.py`, not manual curl — see `attack/README.md` for the module list and order.

## 2026-11-22: external chat LLM endpoint down, switched to local Ollama
The `.env`'s configured chat endpoint (`OPENAI_BASE_URL=https://coassist.de/hostedmodels/v1`)
returned 502 even unauthenticated — unrelated to this repo, an external hosted gateway
being unavailable. For a real end-to-end run, `.env` was pointed at the `ollama` container
already in the same compose stack instead (`OPENAI_BASE_URL=http://ollama:11434/v1`,
`MODEL_NAME=qwen2.5:3b-instruct`, pulled into the container — `nomic-embed-text` was already
there for embeddings). The original `.env` is backed up as `.env.bak` in the Blueprint repo;
restore with `cp .env.bak .env && docker compose up -d --force-recreate chain` once the
external endpoint is back, or keep the local override — it's a legitimate, free, local test
model and doesn't depend on a third party's uptime.

Also note: `rag_vectordb` (Chroma) is a named Docker volume, so repeated harness runs
accumulate documents across sessions. A module uploading earlier in `run_list`
(RE-001/PI-001 before RP-001/AUTHZ-002/RP-002) measurably crowds a later module's own
document out of top-k retrieval on a shared store — confirmed `protocol/findings/FIND-00{1-4}`
were reproduced in isolation (`docker compose rm -f chain loader && docker volume rm
rag_vectordb && docker compose up -d chain loader` between runs) specifically to rule this
out. For a clean single-module test, reset the volume first.
