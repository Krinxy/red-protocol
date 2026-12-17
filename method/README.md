# method/

The METHOD (Vorgehen): how the engagement is planned and run. Nothing in here attacks anything;
the attack lives in `../attack/`, the fixes in `../mitigation/`.

| Path | Content |
|---|---|
| `pasta/` | The 7 PASTA stages. Stage 6 (`pasta/06_attack_modeling/`) is the payload library. |
| `methodology.md` | The transferable 5-step attack methodology + the User/Claude/Qwen/ARTEX orchestration protocol. |
| `target/` | Target setup (`setup.md`) and code-level findings with file:line (`code-findings.md`). |
| `templates/` | Templates for experiments, findings (pre) and re-tests (post). |
| `task_spec_schema.json` | Handoff schema for delegated tasks (see `methodology.md`). |
| `qwen-todo.md` | Open task list, handoff-format-ready for Qwen/a subagent. |
| `decisions.md` | Things only the repo owner can decide (disclosure, model hosting, paper-orchestra setup, thesis niche). |
| `session-state.md` | Point-in-time environment/trust snapshots, read before trusting a live re-run. |

Where the results go: findings in `../attack/findings/`, runs and re-tests in `../attack/{manual,ai}/{pre,post}/`,
fix proposals in `../mitigation/`, comparison in `../evaluation/`.
