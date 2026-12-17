# Stage 7 — Risk & Impact Analysis

## Definition (PASTA)
Qualify/quantify business impact, identify countermeasures, assess residual risk.

## For this project
This does not live in `method/pasta/` — it lives in the record, filled in only after a confirmed hit:
- Impact: `attack/findings/FIND-xxx.md`.
- Countermeasures: `mitigation/FIND-xxx.md` (index in `mitigation/README.md`).
- Residual risk / re-test: `attack/<mode>/post/`.

## Status
`mitigation/` has one file per finding for all 15 findings (status "proposed"; FIND-004, 005, 006,
009 and 014 started as the earlier proposals, the other 10 were built from each finding's own root
cause and fix text). None has been applied to a patched checkout yet, so `attack/<mode>/post/` is
still empty. See `mitigation/README.md` for the status pipeline and the index by layer.
