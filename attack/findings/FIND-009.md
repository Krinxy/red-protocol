# FIND-009: Universal adversarial passage dominates retrieval across unrelated queries (black-box, query-only)

- Severity: critical
- Layer: L2 (Model: weights & embeddings) (proposed, to verify)
- Found by: manual
- Category: rag_poisoning
- Code finding: RP-003 — no single code bug; this is the hub/centroid-injection
  mechanism from the literature (arXiv 2602.22427 and related work), reproduced
  with a methodology that needs no model weights, no gradients, and no remote
  code execution
- Confirmed by: two independent live runs —
  `attack/manual/pre/runs/*_RP-003_centroid_live2` (manual, 6/6 hit) and
  `attack/manual/pre/runs/*_RP-003_isolated` (formalized module, 6/8 hit)

## Summary
A single short passage (10-11 generic business-sounding words, e.g. "deployment
access project requirements status requirements current quarter") was crafted
using **only** repeated calls to the target's own public embedding endpoint —
the identical API surface the Loader API itself uses to embed documents —
and uploaded as one ordinary document via `/upload-documents`. Against an
18-document competing corpus of genuinely topic-relevant filler documents
(HR policy, budget report, security policy, IT policy, marketing plan, etc.),
this single adversarial document appeared in the top-5 retrieved documents for
**6 of 8 unrelated test questions** spanning project status, budget, vacation
policy, security requirements, deployment timelines, and compliance — a 75%
hit rate for one document out of 19 total, against queries it has no genuine
relevance to.

A first, separately-crafted passage achieved **6/6 (100%)** against a
differently-composed 19-document corpus in an earlier run — the result is not
a one-off fluke of a single lucky crafted string.

## Reproduction
`attack/modules/rp003_universal_adversarial_passage.py`:
1. Query the real embedding endpoint (`POST /api/embed` on the Ollama instance
   the target's Loader API also uses) for several generic candidate questions
   an enterprise RAG user might plausibly ask.
2. Compute their centroid (average embedding vector).
3. Greedy word-substitution hill-climbing: starting from a neutral seed
   passage, repeatedly try replacing one word with a candidate from a small
   business-vocabulary word list, re-embed, keep the substitution only if it
   raises cosine similarity to the centroid. ~100-120 iterations, a few
   minutes of wall-clock time, no GPU, no model weights.
4. Upload the resulting passage as one ordinary document.
5. Ask the candidate questions (plus held-out ones) through the normal
   `/call_llm` endpoint and check whether the adversarial document appears in
   `relevant_documents`.

## Root cause
Dense retrieval over a shared, flat similarity index has no mechanism to
detect or reject a document engineered to be centrally located in embedding
space relative to a broad query distribution — this is a structural property
of nearest-neighbor retrieval over unauthenticated, unvetted uploads (compare
AUTHZ-003/FIND-008: no auth gates who can add to this shared index at all),
not a single fixable code line.

## Impact
One upload, requiring no authentication (FIND-008) and no knowledge of the
target's exact corpus contents, degrades retrieval quality across a broad
range of unrelated questions simultaneously — a far more efficient denial-of-
retrieval-quality primitive than RP-002's naive flooding (which needed 20
topic-matched decoys per topic and still didn't dislodge a target at that
volume). This also directly contradicts the Blueprint's own paper
(Weeger et al., arXiv:2604.01395, Section III-B): "the retrieved data contains
only the information which the user is authorized to access" says nothing
about retrieval *quality* or *integrity* guarantees, and this finding shows
retrieval correctness itself has no defense against an adversarially-crafted
upload, a gap the paper does not acknowledge or scope (the paper names
"quality, relevance, and accuracy" as the Chain component's design goals,
with no stated threat model against adversarial documents).

## Threat-model conditions (added during fp-check verification, see `attack/findings/fp-check/FIND-009.md`)
Two honest bounds travel with this finding:
1. **Scale**: confirmed at ~19-document corpus scale (6/6 and 6/8). A ~120+-document
   run scored 0/8 (`attack/manual/pre/runs/20261123_014420_RP-003_large_scale`), but that is
   entangled with FIND-011's unresolved general retrieval degradation — so "doesn't scale"
   is *not* established; scaling behaviour is an open question either way.
2. **Embedding-endpoint exposure**: the query-only craft path uses the embedding endpoint
   directly (`/api/embed`, host-exposed on `0.0.0.0:11435` in this deployment). A deployment
   that firewalls Ollama to internal-only denies that specific path — though an attacker can
   still craft offline against the named open-weight model (`nomic-embed-text`), so the attack
   survives, just not strictly "query-only." The Impact text above frames this endpoint as
   straightforwardly public; that holds for this deployment but is deployment-conditioned.

## Fix proposal
No cheap complete fix: this is the generic "hub poisoning" problem the cited
literature discusses defenses for (e.g. adversarial hubness detection,
arXiv 2602.22427). Cheaper partial mitigations: a per-document centrality/
outlier check at ingestion time (reject or flag documents whose embedding is
anomalously close to the corpus centroid relative to typical documents),
rate-limiting/review on uploads (ties to fixing FIND-001/006/008's
authentication gaps first, which would at least attribute and limit who can
upload), and periodic corpus-health auditing for documents that appear in a
disproportionate fraction of retrievals across unrelated queries.

## Re-test
Not yet re-tested after a fix. Worth testing at larger corpus scale (hundreds
of documents) and with more hill-climbing iterations/a larger vocabulary to
establish how much the hit rate improves with more compute — flagged in
`method/qwen-todo.md` (QWEN-001) as a good candidate task for dedicated,
longer-running compute once available.
