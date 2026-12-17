# Stage 7 — Risk & Impact Analysis

## Definition (PASTA)
Qualify/quantify business impact, identify countermeasures, assess residual risk.

## For this project
This doesn't live in `pasta/` — it lives in the record, filled in only after a confirmed hit:
- Impact: `protocol/findings/FIND-xxx.md`.
- Countermeasures: `protocol/mitigations/proposals/`.
- Residual risk / re-test: `protocol/mitigations/retest-results/`.

## Status
`protocol/mitigations/proposals/` now has fix proposals for the 5 critical findings
(FIND-004, 005, 006, 009, 014) — lifted from each finding's own "Fix proposal" section,
not re-derived. None have been applied to a patched checkout yet, so
`protocol/mitigations/retest-results/` is still empty — that's the next gap, not this
one. Remaining findings (high/medium/low) still need their own proposal file; see
`protocol/qwen-todo.md` item 2.
