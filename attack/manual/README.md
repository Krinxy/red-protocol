# attack/manual

MANUAL pentesting: we ourselves look at the system, with pentest tools and the Python harness (`python -m attack.main --mode manual`, `curl` and similar). The human decides what to try and judges the result.

> Not manual: a setup where an AI agent checks the system on its own. That is AI pentesting, see [`../ai/README.md`](../ai/README.md).

[Back to `attack/`](../README.md) | [Back to repository root](../../README.md)

**Status:** all 15 findings so far are manual.

## Contents

| Path | Purpose |
|---|---|
| [`pre/`](pre/) | Baseline before the mitigation, see [`pre/README.md`](pre/README.md). |
| [`post/`](post/) | Re-test after the mitigation, see [`post/README.md`](post/README.md). |

Findings from both modes go to `../findings/` (one shared numbering). The finding header says `Found by: manual`.

## How to use and update

1. Run the harness with `python -m attack.main --mode manual --phase pre`.
2. On a confirmed hit write `../findings/FIND-xxx.md` with `Found by: manual`.
3. After the mitigation re-run with `--phase post` and record the result in `post/FIND-xxx.md`.
