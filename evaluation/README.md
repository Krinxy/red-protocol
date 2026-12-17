# evaluation

The EVALUATION: compares the PRE results (`../attack/<mode>/pre/`) against the POST re-tests (`../attack/<mode>/post/`), for manual and AI pentesting, grouped by layer, and turns the findings into paper figures and a status report.

> The thesis text itself lives in `../thesis-research/04_writing/` (LaTeX, literature). Figures from here are copied to `../thesis-research/04_writing/drafts/figures/` by hand.

[Back to repository root](../README.md)

## Contents

| File or folder | Purpose |
|---|---|
| [`figures.py`](figures.py) | The single entry point (`FigureRunner`). Refreshes `findings_export.json`, reads the findings and re-tests live, writes all figures to `figures/`. |
| [`figure_style.py`](figure_style.py) | The one shared style: seaborn `paper` context, `whitegrid`, serif font, 3.5 in column width, no titles, vector PDF plus 300 dpi PNG. |
| [`scientific_palette.py`](scientific_palette.py) | All colours: blue/orange pair for manual vs ai, an ordinal orange-red ramp for severity, re-test colours; not checked with a colour-vision simulator. |
| `layer_figure.py`, `severity_figure.py`, `retest_figure.py` | Findings figures built from the live data: fig1, fig2, fig3. |
| [`findings_exporter.py`](findings_exporter.py) | Data access: parses `attack/findings/FIND-*.md`. |
| [`pre_status_reader.py`](pre_status_reader.py) | Data access: pre status from `findings-index.md`. |
| [`retest_reader.py`](retest_reader.py) | Data access: `attack/<mode>/post/FIND-*.md`. |
| [`findings_table.py`](findings_table.py) | Joins the readers into pandas frames, normalises severity and found-by. |
| [`plots.py`](plots.py) | Per-experiment figures (`PlotGenerator`). |
| `rate_bar_figure.py`, `disk_growth_figure.py`, `pca_figure.py`, `wilson_interval.py`, `bar_chart_spec.py` | Helpers for the per-experiment figures. Their values live in `experiment_data.json` (see "To verify" below) and `rp003_pca_data.json` (precomputed PCA, read as is). |
| [`figures/`](figures/) | Generated PDF and PNG, plus `CAPTIONS.md` (captions are written separately, not baked into the plots). |
| [`plots/`](plots/) | The OLD 200 dpi PNGs from before the restyle. Superseded by `figures/`, kept until the owner deletes them. `severity_bar.png` has no successor of its own: fig2 and fig1 replace it. |
| [`report_generator.py`](report_generator.py) | Builds `status_report.pdf` (generated artifact, not hand-edited, needs `reportlab`, which is not pinned here and was not available when the figures were built; its module table is hard-coded, to verify). |
| `test_*.py` | Unit tests (unittest) for the findings table, re-test reader, pre-status parsing and Wilson interval. |

## How to use

Run from the repo root. Dependencies are pinned in `requirements.txt` (matplotlib, seaborn, pandas, numpy):

```sh
pip install -r evaluation/requirements.txt
python -m evaluation.figures
python -m unittest discover -s evaluation -p "test_*.py" -t .
```

`python -m evaluation.findings_exporter` and `python -m evaluation.plots` still work on their own. No attack is run
by any of this, it only reads files.

## Figures

| File | What it shows | Data source |
|---|---|---|
| `fig1_findings_by_layer` | Findings per layer L1..L9, stacked by severity; empty layers kept at 0 | live: `Severity`, `Layer` in `attack/findings/FIND-*.md` |
| `fig2_severity_manual_vs_ai` | Severity distribution split by manual / ai / not yet attributed | live: `Severity`, `Found by` |
| `fig3_pre_vs_post_status` | Per finding: pre status, post re-test result for manual and for AI; hatched = not yet re-tested, header counts re-tested findings | live: `findings-index.md` (Pre status) and `attack/<mode>/post/FIND-*.md` (`- Result:`) |
| `asi001_comparison` | Injection success, free-text vs tool-calling payload, hits/runs with Wilson 95% interval | `experiment_data.json` (to verify) |
| `re001_disk_growth` | Orphaned `/tmp` data before and after ten async uploads | `experiment_data.json` (to verify) |
| `rp003_comparison` | Top-k hit rate, flooding vs universal adversarial passage, incl. the confounded large-corpus run (hatched) | `experiment_data.json` (to verify) |
| `rp003_embedding_pca` | 2-D PCA of the embedding space with the hill-climb path | `rp003_pca_data.json` |

**Rules the code applies, so the figures stay honest:**

- Severity is the leading word of the `Severity:` field. `low-medium` is counted as `low` (lower bound, so the plot
  never overstates severity). A finding without a recognised severity is counted as "unrated" and reported on the
  console, not plotted.
- `Found by: to check` (or any value other than manual / ai) stays its own group in fig2. Nothing is assumed to be
  manual; the figure follows the finding files.
- Pre status comes from the `Pre status` column of `findings-index.md`; a cell mentioning "confounded" or "not
  confirmed" is shown as `unconfirmed` (today FIND-011).
- A re-test file counts only when its `- Result:` line starts with `fixed`, `partially fixed` or `not fixed`. The
  unfilled template line (`fixed / partially fixed / not fixed`) is ignored. Until such a file exists fig3 shows
  every finding as not yet re-tested; no placeholder data is invented.

## To verify

`attack/<mode>/pre/runs/` is gitignored and empty in a fresh checkout, so the per-experiment numbers cannot be
re-read from run data here. They were moved out of the code into `experiment_data.json`, each with its evidence
path and `"verified": false`. `python -m evaluation.figures` prints every unverified value. Open points:
- ASI-001: counts are 0/1 per variant, derived from "2 runs, both negative" (`method/qwen-todo.md`); which run is the
  "framed" and which the "naive" one is to verify. PI-001 is 1/1 (one run). With n = 1 the intervals are almost the
  whole axis; the figure shows that on purpose.
- RE-001: the 4 KB baseline and 84 KB total are not stated in FIND-001 (which says ten requests left 80 KB). Two
  points do not show linear growth; the old plot title claimed that, the new one does not.
- RP-003: 6/6 and 6/8 are from FIND-009. RP-002 is entered as 0/1 (target not dislodged, one attempt), a different
  metric from the RP-003 top-k hit rate. The 0/8 large-corpus run (FIND-009, threat-model note) is now plotted,
  hatched, because the old plot left it out; it is confounded with FIND-011 and does not show the attack fails to
  scale.
- `report_generator.py` still holds its module table by hand.

## How results are reported

One chain, every link a file you can open:

1. **Run.** `python -m attack.main --mode manual|ai --phase pre|post` writes a run folder
   `attack/<mode>/<phase>/runs/<timestamp>_<ID>_<name>/` with `requests.jsonl` and `summary.json`. Raw evidence, gitignored.
2. **Experiment record.** The run gets a lab-notebook record `experiment.md` in that folder, from
   `../method/templates/experiment.template.md`: ID, date and time, mode, phase, layer, hypothesis (written before
   the run), setup with target commit, versions and models, the exact payload or command, the raw evidence path,
   observation, result with its metric and n, threats to validity, and links to finding and mitigation. The
   record is the unit of the paper's method section: one experiment, one record.
3. **Finding.** A confirmed hit becomes `../attack/findings/FIND-xxx.md` with `Severity`, `Layer` and `Found by`
   (the same values as the experiment record's `Mode` and `Layer`), and `Confirmed by` pointing at the run folder. It
   is listed in `findings-index.md` under its layer.
4. **Mitigation.** `../mitigation/FIND-xxx.md` (status proposed -> applied -> re-tested) holds the chosen fix, the
   patch and a Verification section that names the pre run to repeat.
5. **Re-test.** The same payload is run with `--phase post`; its experiment record has `Phase: post` and names the
   paired pre record. The result goes to `../attack/<mode>/post/FIND-xxx.md` (template `retest.template.md`,
   `- Result: fixed | partially fixed | not fixed`). Different payload means the comparison is void.
6. **Figure.** `python -m evaluation.figures` reads steps 3 and 5 live (finding files, index, re-test files) and
   redraws fig1 to fig3; nothing is copied by hand, so a figure can only change when a file in the chain changed.
   `CAPTIONS.md` holds the captions; the thesis copies figure plus caption.

Reading rule for the thesis: a number in a figure is only claimed if a run record backs it. Anything in
`experiment_data.json` with `"verified": false` is a draft value and is cited as "to verify" until its run folder
has been checked.

## Status

The plots so far show pre results only. No post re-test exists yet (`attack/*/post/` holds no `FIND-*.md`), so fig3
shows all findings as not yet re-tested and no pre vs post comparison has been produced. All 15 finding files currently state `Found by: manual`, so fig2 shows only the manual bars. The ai group is kept
in the legend and annotated "No AI-pentesting findings recorded yet"; that is a statement about the finding files,
not proof that no AI run happened.
