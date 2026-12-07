# protocol/

What actually happened, separate from the method (`pasta/`) and the code (`attack/`).

| Folder/file | Content |
|---|---|
| `pasta/` | 7 PASTA stages. |
| `objects/` | One folder per run (auto-generated): request log, summary, later an `experiment.md`. Not version-controlled — raw logs can contain tokens/response content. |
| `findings/` | Confirmed findings, one `FIND-xxx.md` each. |
| `mitigations/` | Countermeasures + re-test results. |
| `methodology.md` | The transferable 5-step attack methodology + the User/Claude/Qwen/ARTEX orchestration protocol. |
| `qwen-todo.md` | Open task list, handoff-format-ready for Qwen/a subagent. |
| `decisions.md` | Things only the repo owner can decide (disclosure, model hosting, paper-orchestra setup, thesis niche). |
| `session-state.md` | Point-in-time environment/trust snapshots — read before trusting a live re-run. |
| `roadmap.md` | Milestones for the supervisor: where we are, what is done, what comes (RAG, agentic, manual security), metrics plan. |
| `research/` | Background evidence that is not a finding — currently AI capability vs. cyber trends (sources, caveats, data). |
