# writing/

Thesis write-up pieces (LaTeX), compiled with `tectonic` (not on `PATH` in this shell as of
2026-11-26 — not chased down, same call as earlier sessions; compile elsewhere or install it
before rebuilding).

## Build status (checked 2026-11-26)

| Source | PDF | Status |
|---|---|---|
| `full_attack_atlas.tex` | `full_attack_atlas.pdf` | **stale** — `.tex` last changed in commit `6e93177` (2026-11-23 03:25, the VE-001/vector-embedding-leakage research pass), PDF last built in `4490143` (before that commit). Rebuild with tectonic before citing the PDF. |
| `thesis_paper.tex` | `thesis_paper.pdf` | current as of its last build (2026-11-24 23:39), built after the `.tex`'s last edit. |
| `report_generator.py` | `status_report.pdf` | generated artifact of that script, not hand-edited; rebuild by re-running it. |

A one-off methodology write-up (not part of this LaTeX pipeline, not thesis content) lives in
`../docs/` instead of here — see `../docs/README.md`.

## Layout
- `*.tex` / `references.bib` — thesis/atlas sources.
- `report_generator.py`, `plots.py`, `bar_chart_spec.py`, `scientific_palette.py` — build the
  plots (`plots/*.png`) and `status_report.pdf` from `findings_export.json`.
- `findings_exporter.py` — exports `protocol/findings/` into `findings_export.json`.
- `task_spec_schema.json` — handoff schema for delegated tasks (see `protocol/methodology.md`).
