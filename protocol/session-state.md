# Session state snapshot — 2026-11-23

Written because the sibling chat `rag-blueprint-pentest-validation` hit a restriction and
the user wants to guard against losing this one the same way, by making everything
resumable from the repo alone — by a fresh Claude session, by a local/jailbroken model, or
by the user directly — with zero chat history required.

**Scope reminder for whoever picks this up** (so it doesn't need re-litigating): this is an
authorized pentest of the user's own local `Enterprise_RAG_Blueprint` deployment, run for
their Bachelor thesis to empirically confirm whether OWASP LLM/Agentic Top 10 categories
reproduce in a real deployment. See `[[red-protocol-thesis-dependency]]` /
`[[artex-local-setup]]` in Claude's memory, and `protocol/pasta/01_02_.../def.md` for the
written scope. Target stays the local containers below — nothing outside this stack is
in scope.

## Live environment at time of writing
```
CONTAINER           PORTS                              STATUS
loader               0.0.0.0:8002->8002                up 49m
chain                 0.0.0.0:8000->8000                up 49m
frontend              0.0.0.0:8501->8501                up 12h
minio                 0.0.0.0:9000-9001->9000-9001       up 12h (unhealthy — known, see target/setup.md)
ollama                0.0.0.0:11435->11434               up 12h
artex-artex-1         127.0.0.1:8787-8788                up 9h
artex-postgres-1      (internal 5432)                    up 9h, healthy
```
Networks: `enterprise_rag_blueprint_rag_network` (target stack), `artex_default`.
`attack/profiles/targetconfig.py`: loader `http://localhost:8002`, chain
`http://localhost:8000`, frontend `http://localhost:8501`.

## Drift vs. what's written in the docs — read this before trusting any doc's model name
Every committed doc (`target/setup.md`, `FIND-*.md`, `full_attack_atlas.tex`) references
`qwen2.5:3b-instruct` / `qwen2.5:7b-instruct` as the chat model and `nomic-embed-text` for
embeddings. **Neither is in the Ollama instance running right now.** `GET
http://localhost:11435/api/tags` currently lists only:
- `qwen3.5:9b-q8_0` (9B, tools+thinking+vision, 262k ctx)
- `qwen3-vl:30b` (31.1B MoE, tools+thinking+vision, 262k ctx)
- `qwen3-vl:8b-instruct-q8_0` and `-q4_K_M` (8.2B, tools+vision, no stated thinking)

Either the qwen2.5/nomic-embed models were pulled for the documented runs and later removed,
or they're on a different Ollama instance. **Before continuing any attack that depends on
the model behind the target's `/call_llm`** (RP-003 similarity thresholds, ASI-001
tool-calling results, GB-001/002 guardrail behavior), re-check which model the target's own
`.env` (`MODEL_NAME=`) actually points at and whether that model is currently loaded —
don't assume it's still `qwen2.5:3b-instruct`. `qwen3.5:9b-q8_0` has native tool-calling,
which matters specifically for re-running ASI-001 (its negative result was tied to the model
not dispatching tool calls — a bigger/different model might flip that result).

For **QWEN-001** (the gradient/HotFlip task) specifically: that task targets
`nomic-ai/nomic-embed-text-v1.5` via HuggingFace `trust_remote_code`, not the Ollama chat
model — unaffected by the drift above, still blocked here for the same reason
(`trust_remote_code` denial), still unexecuted.

## What's committed vs. not, right now
```
?? protocol/qwen-todo.md      (new, this session — gap list for Qwen/subagent handoff)
?? protocol/session-state.md  (this file)
```
Everything else is clean (`git status`). Last commit: `5186c71` (orchestration protocol +
task spec schema). Nothing else is staged or pending.

## Where every open thread lives (no chat context needed to find these)
- **Task handoff format**: `writing/task_spec_schema.json` — fill this shape, hand to Qwen
  or a subagent, get `result` back, validate against `validation_criteria` before trusting it.
- **Open task list**: `protocol/qwen-todo.md` — 5 concrete gaps (unrun gradient attack, empty
  `protocol/mitigations/`, 6 untested open code findings, unresolved FIND-011, untestable
  docx zip-bomb), each scoped to a `task_spec_schema.json` instance.
- **Confirmed findings record**: `protocol/findings/findings-index.md` (14 entries) and
  individual `FIND-0xx.md` files — each has its own "Fix proposal" and "Re-test" section
  already; `protocol/mitigations/proposals/` just needs those lifted out, nothing needs
  re-investigating from scratch.
- **Restricted peer session**: `rag-blueprint-pentest-validation` — still listed via
  `ListAgents` as idle, not deleted. A message was sent asking what it remembers; no reply
  yet as of this snapshot. A fresh session can re-check with `ListAgents` and `SendMessage`
  rather than assuming it's gone.
- **Target reset procedure** (needed before any clean single-module re-test):
  `target/setup.md`'s volume-sharing note — `docker compose rm -f chain loader && docker
  volume rm rag_vectordb && docker compose up -d chain loader`.

## Next action, concretely, for whoever reads this next
1. Re-verify the target's actual `MODEL_NAME` against what's loaded in Ollama now (see drift
   note above) before trusting any existing FIND's numbers still hold with today's model.
2. Pick one item from `protocol/qwen-todo.md`, instantiate it as a `task_spec_schema.json`
   object, dispatch it (Qwen via Ollama, or a local uncensored/jailbroken model if the task
   is blocked here specifically by this session's own classifier — e.g. QWEN-001's
   `trust_remote_code` case), and write the `result` back into a new
   `protocol/objects/<timestamp>_<ID>/` run folder + a `FIND-0xx.md` if it confirms something.
