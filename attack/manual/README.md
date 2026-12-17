# attack/manual/

MANUAL pentesting: we ourselves look at the system, with pentest tools and the Python harness
(`python -m attack.main --mode manual`, `curl` and similar). The human decides what to try and
judges the result.

Not manual: a setup where an AI agent checks the system on its own. That is AI pentesting, see
`../ai/README.md`.

All 15 findings so far are manual.

| Path | Content |
|---|---|
| `pre/` | Baseline before the mitigation, see `pre/README.md`. |
| `post/` | Re-test after the mitigation, see `post/README.md`. |

Findings from both modes go to `../findings/` (one shared numbering). The finding header says
`Found by: manual`.
