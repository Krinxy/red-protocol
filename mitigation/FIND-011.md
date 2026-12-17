# Mitigation FIND-011: Retrieval silently returns zero results at realistic corpus scale

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-011.md](../attack/findings/FIND-011.md)
- Layer: L5 (Database & index, proposed, to verify)
- Severity: high (pending re-confirmation)
- Related: FIND-009 (RP-003 corpus effects)

## Root cause
Not yet isolated. `chain/handle_llms.py` passes a `similarity_threshold` (env `RETRIEVER_SIMILARITY_THRESHOLD`, default 0.5) into retrieval; the working hypothesis is that at this corpus size no document's score clears the threshold. Not confirmed at code level. A later clean sweep (10 to 100 documents) found no breakage, so the original observation is likely confounded by concurrent subagent activity.

## Fix options
- **Investigate whether `similarity_threshold=0.5` is appropriate at all; scale it with corpus size or replace the absolute cosine floor with a relative top-k cutoff (best match unless nothing beats a much lower floor)**
  - Where: `chain/handle_llms.py`, env `RETRIEVER_SIMILARITY_THRESHOLD`
  - Effort: to check
  - Side effects: to check

## Chosen fix
open: do not fix before the problem is re-confirmed. First re-run the isolated sweep (see Verification).

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: no dedicated module. The finding's re-test suggests re-running RP-003 at several corpus sizes (30, 60, 90, 120) to find where retrieval starts failing (module: `attack/modules/rp003_universal_adversarial_passage.py`, to check whether it is the right tool).
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: live `/call_llm` calls against a ~120+ document corpus (no run folder); isolated sweep: `attack/manual/pre/runs/20261123_014934_FIND-011_threshold_sweep` (to check)
- Expected observation that proves fixed: to check: first decide whether the pre observation is real. If it is, retrieval returns the matching document at the corpus size where it failed before.
- Result goes to: `attack/<mode>/post/FIND-011.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
Unknown until the finding is re-confirmed or dropped.

## References
none cited in the finding.
