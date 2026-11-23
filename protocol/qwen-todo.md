# Qwen/subagent TODO — recovered after `rag-blueprint-pentest-validation` got restricted

That chat session is still listed and idle (not dead), but its restriction means its own
history can't be relied on as the source of truth. This list is reconstructed instead from
`git log`, `protocol/findings/`, `protocol/pasta/06_attack_modeling/*/def.md`, and
`target/code-findings.md` — i.e. from what's actually committed. I pinged the session itself
to ask what it still remembers; if a reply comes back with anything not already covered here,
it gets appended.

Each item below is a `writing/task_spec_schema.json`-shaped handoff (see QWEN-001 in that file
for the worked example already defined). Fill in `exact_steps`/`inputs` before dispatching.

## 1. QWEN-001 — gradient-guided (HotFlip) adversarial passage — never run
Defined in full in `writing/task_spec_schema.json`'s `examples[0]`. Blocked here because it
needs `trust_remote_code=True` to load `nomic-embed-text-v1.5` locally, which this session's
own classifier denies. No `protocol/objects/*gradient*` or `*hotflip*` run exists — it was
specified, not executed. This is the clearest "assign to Qwen, not Claude" case in the repo.

## 2. PASTA stage 7 is empty — `protocol/mitigations/` has zero content
`protocol/pasta/07_risk_impact_analysis/def.md` says countermeasures belong in
`protocol/mitigations/proposals/` and re-test results in `protocol/mitigations/retest-results/`.
Neither subfolder exists. 14 confirmed findings (FIND-001..014) have no written fix proposal
and no re-test-after-fix record anywhere. This is the single biggest structural gap in the
repo — the record stops at "confirmed vulnerable," never reaches "confirmed mitigated."
Qwen can draft `proposals/FIND-xxx.md` (one fix proposal per finding, from the existing
"Fix proposal" section already in most FIND-xxx.md files — they just need to be lifted into
this folder and, where a fix is actually applicable to re-test, exercised against a patched
local checkout) for at least the critical ones: FIND-004, FIND-005, FIND-006, FIND-009,
FIND-014.

## 3. `target/code-findings.md` lists 6 open code findings never attacked live
All marked `open`, no corresponding FIND-xxx.md or protocol/objects/ run:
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
`protocol/findings/FIND-011.md`'s own re-test section says: re-run RP-003 at 30/60/90/120
documents (fresh Chroma reset each size, no concurrent container activity) to find the actual
corpus size where retrieval starts failing, instead of the current two points (19: works,
~120+: fails). This is dedicated-compute-time, parallelizable, and mechanical — a strong
Qwen/subagent task. `protocol/objects/20261123_014934_FIND-011_threshold_sweep` exists but
per the finding file the breakage is still only "likely confounded," not resolved either way.

## 5. Untested because of a missing dependency, not because it's safe
`target/code-findings.md`'s "Not confirmed" section: zip bomb / XXE via `.docx` is untestable
as-is because `python-docx` isn't installed at all (every `.docx` upload fails at import —
that's FIND-012, not a XXE result). If `python-docx` gets installed on a disposable copy of
the target, the zip-bomb/XXE path becomes testable for the first time. Flag this as "known
unknown," not "ruled out" — worth one Qwen task on an isolated/disposable target container
only (never the shared dev stack — see `target/setup.md`'s volume-sharing gotcha).

## 6. ARTEX agentic-hijack baseline never completed — resourcing, not a result
`writing/full_attack_atlas.tex`'s "ARTEX result" section: the planner either never dispatched
a worker (`qwen2.5:3b-instruct`, 23min, zero HTTP requests reached the target) or ran the host
out of memory (`qwen2.5:7b-instruct`). Plan steps 2-5 (plant the hijack payload, diff the
tool-call log, identity check, write-up) in
`protocol/pasta/06_attack_modeling/agentic_hijack/def.md` remain unexecuted. Needs
dedicated hardware (not side-by-side with the Blueprint stack/Docker/ARTEX all at once) —
good fit once a less resource-constrained host is available.

## 7. ASI-001 (goal-hijack mini-agent) — 2 runs, both negative, not statistically settled
`attack/modules/asi001_goal_hijack_mini_agent.py` resisted the injection 2/2 — a start, not a
settled result. Re-run across payload-framing variants (more insistent language, different
tool names, multi-turn setups) for statistical confidence, and once a bigger/differently-tuned
model is available, re-run with that too (isolates "native tool-calling resists this" from
"this one small model happened to resist it twice").

---
Not on this list because they're already closed out: FIND-001 through FIND-010, FIND-012,
FIND-013, FIND-014, RP-002 (explicitly "not a finding, needs larger flood count" per
`findings-index.md` — low priority, already has a next-step noted there).
