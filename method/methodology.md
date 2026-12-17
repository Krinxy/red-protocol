# Methodology: the transferable pattern + orchestration protocol

Recovered content: this used to live in `roadmap_and_requirements.tex` (from the old LaTeX folder), deleted earlier
this engagement as pure status/planning noise — but these two sections are neither, they're the
actual reusable methodology, and got dropped by mistake along with the rest. Restored here, as
markdown, where it won't get deleted again by accident.

## The transferable pattern, for learning this as ethical hacking against modern systems
The user asked explicitly for this engagement to double as a way to learn the craft, not just
produce findings. The repeatable pattern used for every one of the 15 findings in the attack
atlas, regardless of which OWASP category it hit:

1. **Read the code for a concrete, falsifiable claim** — not "find bugs," but one sentence the
   system is supposed to guarantee (`method/target/code-findings.md`'s one-line-per-finding format
   forces this). FIND-004/005's claim: "retrieval returns only authorized content." FIND-014's:
   "the endpoint is async, so it's concurrent."
2. **Try to black-box-reproduce it with no code knowledge assumed** — the whole point of
   `attack/modules/`: every module talks only to `POST /upload-documents` and `POST /call_llm`,
   the two endpoints a real external attacker would see. Confirming something only "in theory"
   (from reading code) is not the same as confirming it against the running system.
3. **Ground it in literature before overclaiming novelty** — every category here maps to a named
   OWASP risk and, where one exists, a cited paper (PoisonedRAG, hub/black-hole injection,
   HotFlip, Zero2Text). The goal is never "I found something nobody's ever described," it's
   "here is where a documented risk class is empirically real in a specific, real system" — see
   `method/decisions.md`'s niche analysis for how this was checked against the full Zotero
   corpus, not assumed.
4. **Push the scale/strength until it breaks or until you're sure it holds** — RP-002's naive
   flood failed at n=20; RP-003's query-optimized version didn't just repeat that failure, it
   found a fundamentally stronger mechanism. The corpus-scale retrieval-failure observation (an
   earlier draft of FIND-011) looked real at one data point and did not survive a controlled
   sweep — reported as still-open, not quietly dropped, because discovering you were wrong (or
   not yet sure) *is* part of doing this rigorously, not a failure of the process. Same standard
   applied again this session to the ASI-001 "5/5 resisted" claim, which turned out to be 2/2
   genuine plus 3/3 uninterpretable once checked against raw logs.
5. **Report the mechanism, the evidence, and the fix** — every finding file has reproduction
   steps a stranger could run, root cause at a file:line, and a concrete fix, not just "this is
   bad."

This pattern generalizes past this one Blueprint: the same five steps apply to any "modern
system" pointed at next — the specific endpoints change, the discipline doesn't.

## Orchestration protocol: User -> Claude -> Qwen/subagents -> Target
Corrected hierarchy, per the user: Qwen is not a stand-in for a weaker Claude — it is the
*executor* for exactly the steps Claude's own session correctly declines to run itself
(arbitrary third-party code execution via `trust_remote_code`, long dedicated compute), while
Claude stays the orchestrator — designing the task, validating what comes back, writing it up —
the same role Claude already plays toward subagents (`doc-audit`, used live this engagement).

```
User (final authority, sets scope & goals)
  |
  v
Claude (orchestrator: designs tasks, validates, reports)
  |-- task spec (JSON) --> Qwen (executor: blocked-here or compute-heavy tasks) --> result --> Claude
  |-- task spec --> Subagents (parallel specialized workers, same session) --> report --> Claude
  `-- direct calls --> Target (Enterprise_RAG_Blueprint, endpoints only)
```
Claude never delegates a decision, only an execution step it is correctly blocked from or too
compute-light a session to run well — every result comes back through Claude for validation
before it becomes a finding.

**The handoff format** is `method/task_spec_schema.json` — a JSON schema with a worked example
(the gradient-attack task, QWEN-001, see `method/qwen-todo.md`). Every field matters:
`blocked_here` states the exact reason (not "it's hard"), `validation_criteria` is checked by
Claude before anything from an executor becomes a finding in the atlas — an executor's "result"
is data to validate, never taken on trust. This is the "pastable JSON" format: meant to be
copied, edited, and handed to whichever executor is available, not bespoke prose per task.

**Where ARTEX fits**: ARTEX is a specific instance of the "Target" node above, run *as* an
agentic executor against the Blueprint, not as a Qwen-style compute delegate — see
`attack/ai/ARTEX_INTEGRATION.md` for setup/scope and `../thesis-research/04_writing/drafts/full_attack_atlas.tex`'s "ARTEX
result" section + `method/pasta/06_attack_modeling/agentic_hijack/def.md` for what actually
happened when it ran (a resourcing negative result, not a security one).
