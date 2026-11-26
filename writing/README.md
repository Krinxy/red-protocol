# writing/

Thesis write-up pieces (LaTeX), compiled with `tectonic`. Not on `PATH` by default in this
environment — grab the standalone Windows binary from the
[tectonic releases page](https://github.com/tectonic-typesetting/tectonic/releases) (no TeX
Live install needed, it fetches packages on demand) and run
`tectonic thesis_paper.tex --outdir .` from this folder.

## Build status (checked 2026-11-26)

| Source | PDF | Status |
|---|---|---|
| `full_attack_atlas.tex` | `full_attack_atlas.pdf` | **stale** — `.tex` last changed in commit `6e93177` (2026-11-23 03:25, the VE-001/vector-embedding-leakage research pass), PDF last built in `4490143` (before that commit). Rebuild with tectonic before citing the PDF. |
| `thesis_paper.tex` | `thesis_paper.pdf` | current — rebuilt 2026-11-26 after adding Section 6 (second-model role split, the ARTEX tool-vs-model clarification, and the CVE-attribution check). |
| `report_generator.py` | `status_report.pdf` | generated artifact of that script, not hand-edited; rebuild by re-running it. |

Any new methodology content (roles, blocked-vs-delegated tasks, attack examples, CVE research)
belongs in `thesis_paper.tex`/`full_attack_atlas.tex` as real LaTeX sections, not as a
separately-styled page rendered to PDF — that's the one pipeline for this content.

## Layout
- `*.tex` / `references.bib` — thesis/atlas sources.
- `report_generator.py`, `plots.py`, `bar_chart_spec.py`, `scientific_palette.py` — build the
  plots (`plots/*.png`) and `status_report.pdf` from `findings_export.json`.
- `findings_exporter.py` — exports `protocol/findings/` into `findings_export.json`.
- `task_spec_schema.json` — handoff schema for delegated tasks (see `protocol/methodology.md`).
