# attack/manual/pre

PRE (manual): the baseline attack, run against the target BEFORE any mitigation is applied. This is the "before" side of the evaluation.

[Back to `attack/manual/`](../README.md) | [Back to repository root](../../../README.md)

## Contents

| Path | Purpose |
|---|---|
| [`runs/`](runs/) | One folder per run: request log plus summary. Gitignored (raw logs can contain tokens and response content), only `.gitkeep` is tracked. Created by `python -m attack.main --mode manual --phase pre`. |

## Where findings go

Confirmed findings are written to `../../findings/FIND-xxx.md` (shared numbering), not here. The "Re-test" section inside a finding is only a pointer; the actual re-test result belongs in `../post/FIND-xxx.md`.

## How to use and update

1. Run `python -m attack.main --mode manual --phase pre`.
2. Copy `method/templates/experiment.template.md` into the run folder as `experiment.md`.
3. Write a finding for every confirmed hit.
