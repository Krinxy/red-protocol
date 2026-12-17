# Mitigation FIND-009: Universal adversarial passage dominates retrieval across unrelated queries

- Status: proposed (derived from the finding's own fix text, not yet applied or re-tested)

## Finding
- Finding: [attack/findings/FIND-009.md](../attack/findings/FIND-009.md)
- Layer: L2 (Model: weights & embeddings, proposed, to verify)
- Severity: critical
- Related: FIND-005, FIND-006, FIND-008 (auth gaps)

## Root cause
No single code bug. Dense retrieval over a shared flat similarity index has no mechanism to detect or reject a document engineered to sit centrally in embedding space for a broad query distribution. This is the generic hub-poisoning property of dense embedding spaces, a structural property of nearest-neighbor retrieval over unauthenticated, unvetted uploads.

## Fix options
- **Rate-limit and authenticate uploads**
  - Where: Loader API, ties to the FIND-005/FIND-006/FIND-008 auth gaps
  - Effort: depends on the auth layer
  - Side effects: an authenticated, rate-limited attacker can still succeed eventually, the attack stops being one anonymous POST
- **Per-document centrality/outlier check at ingestion: reject or flag documents whose embedding is anomalously close to the corpus centroid**
  - Where: ingestion path in the loader, to check
  - Effort: to check; needs a baseline of normal centroid distance first
  - Side effects: a threshold chosen without a baseline will false-positive on genuinely broad documents
- **Periodic corpus-health audit: flag documents that appear in a disproportionate share of retrievals across unrelated queries**
  - Where: new job against the vector store, to check
  - Effort: to check
  - Side effects: only after the fact; catches passages crafted to look narrow at ingestion but broad at query time

## Chosen fix
open: no complete fix exists, only partial mitigations. Cheapest first is the order of the options above. None was implemented or tested against RP-003's actual passage.

## Patch
not applied

## Verification
- Mode: manual (use `ai` if an AI agent re-runs it) | Phase: post
- Module: `attack/modules/rp003_universal_adversarial_passage.py` (`UniversalAdversarialPassage`)
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` in `attack/main.py` reduced to this module (the harness has no module selector). Same payload and parameters as the pre run.
- Pre evidence: two live runs: `attack/manual/pre/runs/*_RP-003_centroid_live2` (6/6 hit) and `*_RP-003_isolated` (6/8 hit); a large-scale run `20261123_014420_RP-003_large_scale` scored 0/8, see the finding for why. Re-test at larger corpus scale and more hill-climbing iterations first (the finding's own re-test note), so the mitigation faces the attack's real ceiling.
- Expected observation that proves fixed: The top-k hit rate across unrelated queries drops from the confirmed 75-100% baseline.
- Result goes to: `attack/<mode>/post/FIND-009.md` (template: `method/templates/retest.template.md`). Raw logs: `attack/<mode>/post/runs/`.

## Residual risk
High: no complete fix exists. Options 2 and 3 can be gamed or false-positive, option 1 only raises the bar.

## References
arXiv 2602.22427 (adversarial hubness detection, cited in the finding); arXiv:2604.01395 (the Blueprint's own paper, cited in the finding).
