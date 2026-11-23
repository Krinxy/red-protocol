# Mitigation proposal: FIND-009 — universal adversarial passage dominates retrieval

- Severity: critical
- Status: **proposed, not applied, not re-tested** — no complete fix exists, partial
  mitigations only (see below)

## Why there's no single fixable line
This isn't a code defect like FIND-004/005/006 — it's the generic "hub poisoning"
property of dense embedding spaces the cited literature (adversarial hubness detection,
arXiv 2602.22427) studies as an open problem, not something one `if` statement closes.

## Partial mitigations, cheapest first
1. **Rate-limit/authenticate uploads** — ties directly to fixing FIND-005/FIND-006's
   authentication gaps first. An attacker who must authenticate and is rate-limited can
   still eventually succeed, but the attack stops being "one anonymous POST."
2. **Per-document centrality/outlier check at ingestion** — reject or flag documents
   whose embedding sits anomalously close to the corpus centroid relative to typical
   documents (a hub-injection signature). Needs a baseline of "normal" centroid
   distance for this corpus first — a threshold picked without one will false-positive
   on genuinely broad/general documents.
3. **Periodic corpus-health auditing** — flag documents that appear in a
   disproportionate fraction of retrievals across topically-unrelated queries, after
   the fact, since (2) can be gamed by a passage crafted to look topically narrow at
   ingestion time but broad at query time.

None of these were implemented or tested against RP-003's actual passage — this is a
proposal, not a verified fix.

## Re-test plan
Not yet applied. Once any mitigation above is in place: re-run RP-003
(`attack/modules/rp003_universal_adversarial_passage.py`) against the patched target
and confirm the top-k hit rate drops from the confirmed 75-100% baseline. Also worth testing at larger corpus scale and more hill-climbing iterations first (per
FIND-009's own re-test note) to know the mitigation is being tested against the attack's
actual ceiling, not just its first confirmed strength. Record result in
`protocol/mitigations/retest-results/FIND-009.md`.
