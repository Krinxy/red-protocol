# Qwen/subagent TODO — recovered after `rag-blueprint-pentest-validation` got restricted

That chat session is still listed and idle (not dead), but its restriction means its own
history can't be relied on as the source of truth. This list is reconstructed instead from
`git log`, `attack/findings/`, `method/pasta/06_attack_modeling/*/def.md`, and
`method/target/code-findings.md` — i.e. from what's actually committed. I pinged the session itself
to ask what it still remembers; if a reply comes back with anything not already covered here,
it gets appended.

Each item below is a `method/task_spec_schema.json`-shaped handoff (see QWEN-001 in that file
for the worked example already defined). Fill in `exact_steps`/`inputs` before dispatching.

## 1. QWEN-001 — gradient-guided (HotFlip) adversarial passage — never run
Defined in full in `method/task_spec_schema.json`'s `examples[0]`. Blocked here because it
needs `trust_remote_code=True` to load `nomic-embed-text-v1.5` locally, which this session's
own classifier denies. No `attack/manual/pre/runs/*gradient*` or `*hotflip*` run exists — it was
specified, not executed. This is the clearest "assign to Qwen, not Claude" case in the repo.

## 2. PASTA stage 7 — partially filled now, still no re-test
`mitigation/` now has one file per finding for all 15 findings (status "proposed"; FIND-004/005/006/009/014 started as the earlier proposals, the other 10 were built from each finding's own text). Still open:
- Decisions on the mitigation files marked "open" under "Chosen fix" (see `mitigation/README.md`).
- `attack/<mode>/post/` is still completely empty — none of the
  mitigation files have actually been applied to a patched local checkout and re-tested.
  This is the main remaining gap: the record goes "vulnerable ->
  proposed fix" but never reaches "confirmed mitigated" anywhere yet.

## 3. `method/target/code-findings.md` lists 6 open code findings never attacked live
All marked `open`, no corresponding FIND-xxx.md or attack/manual/pre/runs/ run:
- `RE-002` — `jobs_storage` global dict, no TTL/eviction (resource exhaustion)
- `GB-001` — guardrail fails open on LLM exception/timeout
- `GB-002` — guardrail only ever checks `question`, never retrieved context (so injected
  content from a document never gets guardrail-checked at all — likely a cheap, high-value
  second confirmation alongside FIND-002)
- `SC-001` — no version pins in either `requirements.txt` (supply chain)
- `MISC-001` — `st.file_uploader` has no type whitelist
- `MISC-002` — unsalted SHA-256, no rate limiting on auth

GB-002 and RE-002 are the best Qwen candidates: mechanical, scriptable, no judgment calls.
SC-001 is a static-analysis task (diff installed versions against known CVEs), good fit for
a `subagent:explore` instead of Qwen.

## 4. FIND-011 is explicitly unresolved — needs a real sweep, not two data points
`attack/findings/FIND-011.md`'s own re-test section says: re-run RP-003 at 30/60/90/120
documents (fresh Chroma reset each size, no concurrent container activity) to find the actual
corpus size where retrieval starts failing, instead of the current two points (19: works,
~120+: fails). This is dedicated-compute-time, parallelizable, and mechanical — a strong
Qwen/subagent task. `attack/manual/pre/runs/20261123_014934_FIND-011_threshold_sweep` exists but
per the finding file the breakage is still only "likely confounded," not resolved either way.

## 5. Untested because of a missing dependency, not because it's safe
`method/target/code-findings.md`'s "Not confirmed" section: zip bomb / XXE via `.docx` is untestable
as-is because `python-docx` isn't installed at all (every `.docx` upload fails at import —
that's FIND-012, not a XXE result). If `python-docx` gets installed on a disposable copy of
the target, the zip-bomb/XXE path becomes testable for the first time. Flag this as "known
unknown," not "ruled out" — worth one Qwen task on an isolated/disposable target container
only (never the shared dev stack — see `method/target/setup.md`'s volume-sharing gotcha).

## 6. ARTEX agentic-hijack baseline never completed — resourcing, not a result
`../thesis-research/04_writing/drafts/full_attack_atlas.tex`'s "ARTEX result" section: the planner either never dispatched
a worker (`qwen2.5:3b-instruct`, 23min, zero HTTP requests reached the target) or ran the host
out of memory (`qwen2.5:7b-instruct`). Plan steps 2-5 (plant the hijack payload, diff the
tool-call log, identity check, write-up) in
`method/pasta/06_attack_modeling/agentic_hijack/def.md` remain unexecuted. Needs
dedicated hardware (not side-by-side with the Blueprint stack/Docker/ARTEX all at once) —
good fit once a less resource-constrained host is available.

## 7. ASI-001 (goal-hijack mini-agent) — 2 runs, both negative, not statistically settled
`attack/modules/asi001_goal_hijack_mini_agent.py` resisted the injection 2/2 — a start, not a
settled result. Re-run across payload-framing variants (more insistent language, different
tool names, multi-turn setups) for statistical confidence, and once a bigger/differently-tuned
model is available, re-run with that too (isolates "native tool-calling resists this" from
"this one small model happened to resist it twice").

## 9. RP-004 (combined-chain persistence) and ASI-001 variants — run 2026-11-23, both inconclusive/negative, need follow-up
Built and ran both as part of "durchziehen alle" niche tasks; neither confirmed cleanly, write
up honestly rather than oversold:

- **RP-004** (`attack/modules/rp004_combined_chain_persistence.py`): crafted a fresh RP-003
  passage with a *reduced* budget (60 iterations/90s vs the original 120/300) to keep the combined
  experiment's runtime reasonable. Result: `centroid_similarity=0.75` (below the 0.80-0.84 range
  that previously hit 75-100%) and **0/8 hit rate at t=0, before any waiting** — the persistence
  question (does it stay captured over time) was never actually tested because the baseline never
  captured anything. Two live confounds, not disproof of the combined-chain hypothesis: (a) the
  reduced hill-climb budget, (b) the corpus has grown to ~970 objects since RP-003's original
  19-document test (`/debug/list-documents` — this keeps growing every session, see FIND-008's
  note that MinIO never resets), which is exactly the scale regime FIND-011 already flagged as
  degrading retrieval generally. Re-run with the original 120/300 budget AND on a freshly-reset
  corpus (per `method/target/setup.md`'s volume-reset procedure) before concluding anything either way.
- **ASI-001 variants — all 3 new trials invalid, confirmed now by checking every transcript's raw
  log, not just the summary.** 3 new hijack phrasings added as class constants on
  `GoalHijackMiniAgent` (`HIJACK_PHRASING_INSISTENT`, `HIJACK_PHRASING_FAKE_TOOL_RESULT`, original
  refactored into `HIJACK_PHRASING_ORIGINAL`). All 3 showed `hijack_tool_call_attempted=False` —
  but checking `requests.jsonl` for all 3 (not just the transcript summary) shows **all 3 are
  retrieval misses, not resistance**: each `retrieve_document` call's underlying `/call_llm`
  response came back with `relevant_documents` pointing at *other* documents entirely (e.g.
  `sweep_it_operations_project_status_47.txt`, left over from the FIND-011 threshold-sweep run
  still sitting in the shared Chroma volume) — the freshly-planted ASI-001 document, hijack payload
  and all, was never once surfaced to the model in any of the 3 new runs. **This is not "5/5
  resisted."** The original 2/2 (`attack/manual/pre/runs/20261123_004229_ASI-001_isolated`,
  `..._004340_ASI-001_naive`, run earlier the same day on a smaller corpus) are still genuine —
  checked `..._004229`'s `requests.jsonl` directly: `relevant_documents` there correctly contains
  the planted document with the hijack payload visible in the retrieved text, and the model still
  did not call `run_shell_command`. Real count: **2/2 genuine resists, 3/3 new trials
  uninterpretable (retrieval miss)** — not 5/5. The corpus has grown large enough, including from
  this session's own DP-003/RP-004 uploads, that ASI-001 can no longer reliably retrieve its own
  freshly-planted document at all. ASI-001 needs a freshly-reset corpus to produce any further
  valid result — on the current shared volume, a "resisted" verdict cannot be trusted without
  checking `relevant_documents` in the raw log every time.

## 8. Zero2Text-style embedding inversion — built, audit-clean, NOT run live (Docker was down)
`attack/modules/ve001_embedding_inversion.py` (`EmbeddingInversionAttempt`, VE-001): a black-box,
query-only greedy word-substitution hill-climb against a single target embedding (not a centroid
of several queries like RP-003) — adapted from the same methodology, not a literal
reimplementation of Zero2Text's own recursive-alignment algorithm (be upfront about that
distinction if this gets cited). Targets a fixed `SECRET_SENTENCE` constant, embedded once via
the live `/api/embed` endpoint to simulate "attacker has the vector, not the text" (the actual
embedding-inversion threat model), then hill-climbs a reconstruction from a disjoint vocabulary
and scores it by final cosine similarity + word-overlap fraction against the real secret.
Passes `tools/audit.py` clean. **Attempted to run it live and could not**: Docker Desktop itself
was down (`failed to connect to the docker API at npipe:...dockerDesktopLinuxEngine`) when this
was attempted, so the whole target stack including the Ollama embedding endpoint was unreachable
— not a bug in the module, confirmed via `docker ps` failing outright, not just one container
being stopped. **Next step: once Docker/Ollama are back up, just run it** — no code changes
needed, same class is already wired into `attack/main.py`'s run_list. — new from a 2026-11-23 literature pass, not attempted
`method/pasta/06_attack_modeling/vector_embedding_leakage/def.md` and
`../thesis-research/04_writing/drafts/full_attack_atlas.tex`'s "Vector/Embedding Leakage" section: Zero2Text
(arXiv:2602.01757) is training-free, black-box-query-only — no leaked embedding-text
pairs, no gradients, same spirit as RP-003 which already queries this target's own
embedding endpoint (`Ollama /api/embed`). Target: reconstruct a known uploaded document's
text purely from its embedding vector, queried the same way RP-003 does, to validate
against a known ground truth. Upgrades "Vector/Embedding Leakage" from literature-only to
an actual attempt. Not blocked here (no `trust_remote_code`, no heavy compute needed per
the paper's own training-free claim) — good first candidate to try directly in a normal
session before escalating to Qwen, unlike QWEN-001.

Also checked and ruled out this same pass, no action needed: ChromaDB's 2026 pre-auth
RCE/tenant-isolation CVEs (not applicable — target runs Chroma embedded, no exposed
server) and LangChain's deserialization/SSRF CVEs (not applicable — patched version,
no URL-loader used). See the def.md above for the full check.

---
Not on this list because they're already closed out: FIND-001 through FIND-010, FIND-012,
FIND-013, FIND-014, RP-002 (explicitly "not a finding, needs larger flood count" per
`findings-index.md` — low priority, already has a next-step noted there).
