# attack/ai

AI pentesting: human -> MCP -> ARTEX, with an AI agent that checks the system on its own. The attack is logged. The human sets the goal and the scope and checks the result.

> If we ourselves look at the system with pentest tools and the Python harness, it is manual, see [`../manual/README.md`](../manual/README.md).

[Back to `attack/`](../README.md) | [Back to repository root](../../README.md)

**Status:** no AI-mode run is stored here yet, so no finding is `Found by: ai` so far.

## Contents

| Path | Purpose |
|---|---|
| [`ARTEX_INTEGRATION.md`](ARTEX_INTEGRATION.md) | How ARTEX is set up against the local lab, scope, gotchas. |
| [`pre/`](pre/) | Baseline before the mitigation, see [`pre/README.md`](pre/README.md). |
| [`post/`](post/) | Re-test after the mitigation, see [`post/README.md`](post/README.md). |

Findings from both modes go to `../findings/` (one shared numbering). The finding header says `Found by: ai`. Raw logs and agent traces go to `pre/runs/` or `post/runs/` (gitignored).

## How to use and update

1. Read `ARTEX_INTEGRATION.md` for the setup and the scope.
2. Run with `python -m attack.main --mode ai --phase pre`; the agent run must be logged.
3. On a confirmed hit write `../findings/FIND-xxx.md` with `Found by: ai`, then re-test in `post/`.
