# attack/manual/pre/

PRE (manual): the baseline attack, run against the target BEFORE any mitigation is applied. This
is the "before" side of the evaluation.

| Path | Content |
|---|---|
| `runs/` | One folder per run: request log + summary. Gitignored (raw logs can contain tokens/response content), only `.gitkeep` is tracked. Created by `python -m attack.main --mode manual --phase pre`. |

Confirmed findings are written to `../../findings/FIND-xxx.md` (shared numbering), not here.
The "Re-test" section inside a finding is only a pointer; the actual re-test result belongs in
`../post/FIND-xxx.md`.
