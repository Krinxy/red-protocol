# attack/ai/

AI pentesting: human -> MCP -> ARTEX, with an AI agent that checks the system on its own. The
attack is logged. The human sets the goal and the scope and checks the result. If we ourselves
look at the system with pentest tools and the Python harness, it is manual, see
`../manual/README.md`.

| Path | Content |
|---|---|
| `ARTEX_INTEGRATION.md` | How ARTEX is set up against the local lab, scope, gotchas. |
| `pre/` | Baseline before the mitigation, see `pre/README.md`. |
| `post/` | Re-test after the mitigation, see `post/README.md`. |

Findings from both modes go to `../findings/` (one shared numbering). The finding header says
`Found by: ai`. Raw logs and agent traces go to `pre/runs/` or `post/runs/` (gitignored).

Status: no AI-mode run is stored here yet, so no finding is `Found by: ai` so far.
