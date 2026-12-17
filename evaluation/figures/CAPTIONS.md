# Figure captions

Captions are kept out of the figures on purpose (no titles baked in). Numbers are not repeated here so the
captions do not go stale; read them from the figure or from `../findings_export.json`. All figures are 3.5 in
wide (one IEEE column), exported as vector PDF and 300 dpi PNG by `python -m evaluation.figures`.

## fig1_findings_by_layer
Findings per layer of the 9-layer model (L1 top, L9 bottom), stacked by severity. The number above each bar is the
layer total; empty layers are kept and labelled 0. Layers are proposed, not yet verified against the root cause.
Severity is the leading word of the finding's `Severity:` field (`low-medium` is counted as low).

## fig2_severity_manual_vs_ai
Findings per severity, split by who found them (manual pentesting, AI pentesting, or not yet attributed). `to check`
means the finding file does not yet state manual or ai; it is shown as its own group, only if it occurs. The AI group
is always in the legend; an empty AI group means no finding file says `Found by: ai`, not that an AI run found nothing.

## fig3_pre_vs_post_status
Pre-mitigation status (from `findings-index.md`) and post-mitigation re-test result (from
`attack/<mode>/post/FIND-xxx.md`) per finding. Hatched cells are findings that have not been re-tested; the column
headers give the number of re-tested findings per mode. Template placeholders in a re-test file are ignored.

## asi001_comparison
Injection success per run for the same style of payload, free-text prompt injection (PI-001) against native
tool-calling goal hijack (ASI-001), model `qwen2.5:3b-instruct`. Labels above bars are hits/runs; whiskers are
Wilson 95 percent intervals. With one run per bar the intervals span most of the axis: no rate is established.
Values are typed in and flagged "to verify" in `../experiment_data.json`.

## re001_disk_growth
RE-001: orphaned data in `/tmp` of the loader container before and after ten unauthenticated async uploads. Two
measurements only, so the plot shows an increase, not a growth law. Values flagged "to verify" in
`../experiment_data.json`.

## rp003_comparison
Top-k hit rate of one planted document, naive flooding (RP-002) against the query-only universal adversarial passage
(RP-003). Labels are hits/trials, whiskers Wilson 95 percent intervals. The hatched bar is the large-corpus run, which
is confounded with FIND-011 and must not be read as evidence that the attack does not scale. The RP-002 bar measures
whether the target document was dislodged (one attempt), a different metric from the RP-003 bars; to verify.

## rp003_embedding_pca
RP-003: two-dimensional PCA of the embedding space (axis labels give the variance explained). The dashed arrow runs
from the seed passage to the last hill-climb checkpoint; the star is the centroid of the candidate queries.
