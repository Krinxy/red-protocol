# Session state snapshot — 2026-11-23

> **Historical snapshot, not current status.** Five commits landed after this was written
> (`9e79246` through `ee28ae7`, all fp-check/thesis work — `git log --oneline -6` for the list),
> and three days have passed. Docker/Ollama/model-drift facts below are exactly as they were on
> 2026-11-23; re-verify before trusting them live (see `method/target/setup.md` for the current reset
> procedure). Kept as-is rather than edited, because it's the resumability doc this file itself
> describes — overwriting it would defeat its own purpose.

Written because the sibling chat `rag-blueprint-pentest-validation` hit a restriction and
the user wants to guard against losing this one the same way, by making everything
resumable from the repo alone — by a fresh Claude session, by a local/jailbroken model, or
by the user directly — with zero chat history required.

**Scope reminder for whoever picks this up** (so it doesn't need re-litigating): this is an
authorized pentest of the user's own local `Enterprise_RAG_Blueprint` deployment, run for
their Bachelor thesis to empirically confirm whether OWASP LLM/Agentic Top 10 categories
reproduce in a real deployment. See `[[red-protocol-thesis-dependency]]` /
`[[artex-local-setup]]` in Claude's memory, and `method/pasta/01_02_.../def.md` for the
written scope. Target stays the local containers below — nothing outside this stack is
in scope.

## Trust level per finding — what you can actually rely on right now
User asked directly: how far can I trust that everything holds up? Honest answer, split by why.

**Solid, re-verifiable independent of corpus size/model drift** (code-level root cause directly
confirmed, not dependent on retrieval succeeding against a growing shared corpus):
FIND-001 (RE-001 disk leak), FIND-002 (PI-001 injection), FIND-004/005 (AUTHZ-001/002, code-level
bitmask/no-session-check), FIND-006 (PT-001 path traversal, depth-swept), FIND-008 (AUTHZ-003, no
auth at all — trivial to re-check), FIND-010 (system prompt leak, direct request), FIND-012/013
(DP-001/002, missing-dependency/cap-swallow confirmed via loader logs), FIND-014 (RE-003
event-loop blocking, pure timing), FIND-015 (DP-003, ground-truth log line, double-run
reproduced identically). These would very likely reproduce today without any reset.

**Solid at the time they were confirmed, not guaranteed reproducible today without a corpus
reset**: FIND-003 (RP-001), FIND-009 (RP-003) — both depend on retrieval actually surfacing the
planted document, and the corpus has grown past 970 objects since. FIND-007 (GB-002-adjacent)
is explicitly caveated in its own file as model-dependent. Re-running any of these on the
current shared volume risks the exact retrieval-miss confound that invalidated this session's
ASI-001 replication attempts — don't treat a "0 hits" re-run as a refutation without first
resetting the volume (`method/target/setup.md`'s procedure, below).

**Explicitly unresolved, do not cite either way**: FIND-011 (corpus-scale retrieval failure —
"likely confounded, under active re-investigation," corrected this session from an earlier,
too-strong "retracted" label).

**Known-invalid, discard**: the 3 new ASI-001 phrasing-variant trials from this session
(retrieval misses, not resistance — see `method/pasta/06_attack_modeling/agentic_hijack/def.md`).
The original 2/2 ASI-001 runs are unaffected and still solid (independently re-verified against
their raw `requests.jsonl` this session).

**Inconclusive, not a finding either way**: RP-004 (combined-chain persistence) — the RP-003
baseline it depends on scored 0/8 at t=0 due to a reduced hill-climb budget plus the same
corpus-growth issue, so persistence itself was never actually tested.

**Built, never run**: VE-001 (embedding inversion) — code is audit-clean and wired into the
harness, but Docker was down when it was attempted; zero live evidence either way yet.

**The one thing to internalize**: every "it still works" assumption about RP-001/RP-003-family
findings is now load-bearing on corpus size, which keeps growing every session (MinIO/Chroma
never auto-reset, confirmed in FIND-008's note and visible in `/debug/list-documents`'s object
count climbing from 441 to 966+ to 970+ within this single session). Trust the already-confirmed
FIND write-ups as historical fact (they were genuinely true when measured); don't assume they
still reproduce live without checking, and definitely reset the volume before drawing a
conclusion from any *new* "no hit" result.

## Environment requirements — what you need before trusting any new live run
1. **Docker Desktop itself running.** Confirmed down as of this snapshot
   (`docker ps` → `failed to connect to the docker API at npipe:...dockerDesktopLinuxEngine`) —
   not one container stopped, the whole engine. Start Docker Desktop first; nothing below works
   without it.
2. **The target stack up**: from `Enterprise_RAG_Blueprint/`, `docker-compose up -d` — brings up
   `loader` (:8002), `chain` (:8000), `frontend` (:8501), `minio` (:9000-9001), `ollama` (host
   port 11435 → container 11434).
3. **The right models actually pulled into that Ollama instance** — this is the real gap right
   now. `.env` still says `MODEL_NAME=qwen2.5:3b-instruct`, but the running instance (checked
   this session) only has `qwen3.5:9b-q8_0` and `qwen3-vl` variants — neither `qwen2.5:3b-instruct`
   nor `nomic-embed-text` is loaded. Every FIND's numbers assume `qwen2.5:3b-instruct` +
   `nomic-embed-text`; re-pull both (`docker exec ollama ollama pull qwen2.5:3b-instruct` /
   `nomic-embed-text`) before trusting any new comparison against old numbers, or explicitly
   re-baseline against the new model and say so.
4. **Python**: `pip install -r attack/requirements.txt` (just `requests`, `pypdf`) — no other
   dependencies for the attack harness itself.
5. **A clean corpus before any retrieval-dependent re-test**: `docker compose rm -f chain loader
   && docker volume rm rag_vectordb && docker compose up -d chain loader` (from
   `method/target/setup.md`) — skip this and you risk the exact confound that invalidated 3 of this
   session's own results.
6. **Tectonic**, only if recompiling the thesis PDFs — confirmed not on `PATH` in this shell this
   session; not chased down (same call as a prior session made: not worth the rabbit hole).

## Live environment at time of writing
```
CONTAINER           PORTS                              STATUS
loader               0.0.0.0:8002->8002                up 49m
chain                 0.0.0.0:8000->8000                up 49m
frontend              0.0.0.0:8501->8501                up 12h
minio                 0.0.0.0:9000-9001->9000-9001       up 12h (unhealthy — known, see method/target/setup.md)
ollama                0.0.0.0:11435->11434               up 12h
artex-artex-1         127.0.0.1:8787-8788                up 9h
artex-postgres-1      (internal 5432)                    up 9h, healthy
```
Networks: `enterprise_rag_blueprint_rag_network` (target stack), `artex_default`.
`attack/profiles/targetconfig.py`: loader `http://localhost:8002`, chain
`http://localhost:8000`, frontend `http://localhost:8501`.

## Drift vs. what's written in the docs — read this before trusting any doc's model name
Every committed doc (`method/target/setup.md`, `FIND-*.md`, `full_attack_atlas.tex`) references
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
Everything from this session is committed locally, nothing pushed. Last commit as of this
update: `00f13a0` (VE-001 module). Run `git log --oneline -15` for the full sequence — it
reads as the session's own changelog (DP-003/FIND-015, RP-004, the ASI-001 "5/5" correction,
VE-001, the LaTeX/roadmap cleanup, the Zotero niche analysis, this file).

## Where every open thread lives (no chat context needed to find these)
- **Task handoff format**: `method/task_spec_schema.json` — fill this shape, hand to Qwen
  or a subagent, get `result` back, validate against `validation_criteria` before trusting it.
- **Open task list**: `method/qwen-todo.md` — 5 concrete gaps (unrun gradient attack, empty
  `mitigation/`, 6 untested open code findings, unresolved FIND-011, untestable
  docx zip-bomb), each scoped to a `task_spec_schema.json` instance.
- **Confirmed findings record**: `attack/findings/findings-index.md` (14 entries) and
  individual `FIND-0xx.md` files — each has its own "Fix proposal" and "Re-test" section
  already; `mitigation/FIND-xxx.md` was built from those (done), nothing needs
  re-investigating from scratch.
- **Restricted peer session**: `rag-blueprint-pentest-validation` — still listed via
  `ListAgents` as idle, not deleted. A message was sent asking what it remembers; no reply
  yet as of this snapshot. A fresh session can re-check with `ListAgents` and `SendMessage`
  rather than assuming it's gone.
- **Target reset procedure** (needed before any clean single-module re-test):
  `method/target/setup.md`'s volume-sharing note — `docker compose rm -f chain loader && docker
  volume rm rag_vectordb && docker compose up -d chain loader`.

## Next action, concretely, for whoever reads this next
1. Re-verify the target's actual `MODEL_NAME` against what's loaded in Ollama now (see drift
   note above) before trusting any existing FIND's numbers still hold with today's model.
2. Pick one item from `method/qwen-todo.md`, instantiate it as a `task_spec_schema.json`
   object, dispatch it (Qwen via Ollama, or a local uncensored/jailbroken model if the task
   is blocked here specifically by this session's own classifier — e.g. QWEN-001's
   `trust_remote_code` case), and write the `result` back into a new
   `attack/manual/pre/runs/<timestamp>_<ID>/` run folder + a `FIND-0xx.md` if it confirms something.
