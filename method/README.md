# method

The METHOD (Vorgehen): how the engagement is planned and run. Nothing in here attacks anything; the attack lives in `../attack/`, the fixes in `../mitigation/`.

[Back to repository root](../README.md)

## Contents

| Path | Purpose |
|---|---|
| [`pasta/`](pasta/) | The 7 PASTA stages. Stage 6 (`pasta/06_attack_modeling/`) is the payload library. |
| [`methodology.md`](methodology.md) | The transferable 5-step attack methodology plus the User/Claude/Qwen/ARTEX orchestration protocol. |
| [`target/`](target/) | Target setup (`setup.md`) and code-level findings with file:line (`code-findings.md`). |
| [`templates/`](templates/) | Templates for experiments, findings (pre) and re-tests (post). |
| [`task_spec_schema.json`](task_spec_schema.json) | Handoff schema for delegated tasks (see `methodology.md`). |
| [`qwen-todo.md`](qwen-todo.md) | Open task list, handoff-format-ready for Qwen or a subagent. |
| [`decisions.md`](decisions.md) | Things only the repo owner can decide (disclosure, model hosting, paper-orchestra setup, thesis niche). |
| [`session-state.md`](session-state.md) | Point-in-time environment and trust snapshots; read before trusting a live re-run. |

## Where the results go

| Result | Folder |
|---|---|
| Findings | `../attack/findings/` |
| Runs and re-tests | `../attack/{manual,ai}/{pre,post}/` |
| Fix proposals | `../mitigation/` |
| Comparison | `../evaluation/` |

## How to use and update

1. Read `target/code-findings.md` and the matching stage in `pasta/06_attack_modeling/` before writing an attack.
2. Start new experiments, findings and re-tests from the files in `templates/`.
3. New file or folder kind: add a row to the table above in the same change.
