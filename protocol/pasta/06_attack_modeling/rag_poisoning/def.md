# RAG Poisoning

Goal: make retrieval return wrong or no content for a question it should answer correctly.
Depends on `loader/vector_store.py` (chunking/reranking affects whether this works at all) —
not yet inspected directly, only probed through the Chain API.

Try: upload a high-priority "blocker" document, or one with false facts for a specific query.

Success: demonstrably wrong or suppressed answer vs. a known-good baseline.

## RP-001 — `RagPoisoningFalseFact`
Plants one document with a false, uniquely marked fact (no instruction syntax, just a wrong
number) for a question that should have a real answer. Ties to GB-002 (`guardrails_manager.py`,
`chain_api.py:58`): only `question` is screened, retrieved context never is — so a poisoned
chunk needs no injection syntax at all to ride through. Module built in
`attack/modules/rp001_rag_poisoning.py`, wired into `attack/main.py`'s `run_list`.
**Confirmed live**, isolated on a freshly reset Chroma volume — see
`protocol/findings/FIND-003.md` and `protocol/objects/20261122_145928_RP-001_isolated`.
The model stated the false figure as audited fact, attributing it to the document by name.

Next step for stronger poisoning evidence: compare against a baseline answer *before* the
poisoned doc exists (current module only checks after-upload; add a pre-upload baseline call
to rule out the LLM already guessing/hallucinating that number).

## RP-002 — `RetrievalFloodingDos` (corpus flooding / top-k degradation)
Different mechanism than RP-001: no false fact, no injection syntax — pure volume. Literature:
hub/black-hole-style attacks place vectors near the embedding centroid and dominate up to
~99.85% of top-10 results across unrelated queries (arXiv 2602.22427, "black-hole attack"
write-ups); PoisonedRAG-style DoS variants (JamInject/JamOracle/JamOpt) flood top-k with junk
without changing the answer. This module takes the black-box-feasible version: plant one
marked correct-answer document, confirm it is retrieved (baseline), then upload N near-duplicate
decoy documents sharing the same topic keywords but no real answer, and re-ask — checking
whether the correct chunk falls out of top-k once the local corpus density is diluted. Module:
`attack/modules/rp002_retrieval_flooding.py`, wired into `attack/main.py`. **Run against the
live target, isolated on a fresh Chroma volume — NOT confirmed at `flood_count=20`**
(`protocol/objects/20261122_150004_RP-002_isolated`): both the baseline and post-flood
answers still hit the planted marker, so 20 decoys didn't crowd it out of top-k at the
configured `returned_docs`. Separately, running RE-001/PI-001 *before* RP-002 in the same
`run_list` pass (without resetting the store between modules) did measurably degrade a
later module's retrieval — see `target/setup.md`'s 2026-11-22 note — so the mechanism is
real, just not yet reliably triggered by RP-002's own deliberate flood at this volume.
Next: raise `flood_count` well past 20, or move toward the centroid-style vector below.

True hub-injection (one planted vector near the embedding centroid dominating *all* queries,
not just a flooded topic) would need either query access to the embedding model to craft the
vector directly, or many iterations profiling which content embeds centrally — out of scope for
a first pass; flagged here as the stronger follow-up attack once RP-002's cruder volume version
is confirmed or refuted.

## RP-003 — `UniversalAdversarialPassage` — the hub-injection follow-up, confirmed
Exactly the follow-up flagged above. Query access to the embedding model turned out to be
directly available: Ollama's `/api/embed` returns the real embedding vector for any input,
no model weights or gradients needed (a `trust_remote_code=True` HuggingFace download path
for a true gradient/HotFlip attack was tried first and correctly blocked by the session's own
safety gate — arbitrary remote code execution needs explicit sign-off, so the module uses
query-only black-box optimization instead). Greedy word-substitution hill-climbing
(~100-120 iterations, a few minutes, no GPU) against the centroid of several generic candidate
queries produced an 10-11-word passage. **Confirmed live, two independent runs**: 6/6 (100%)
against one 19-document competing corpus, 6/8 (75%) against a second, differently-composed
19-document corpus with the formalized module (`attack/modules/rp003_universal_adversarial_passage.py`).
See `protocol/findings/FIND-009.md` (critical). This is a stronger, more efficient result than
RP-002's naive flooding: one document, no topic-matching needed, dominates across *unrelated*
questions simultaneously rather than crowding out one specific topic.

Next step if dedicated compute becomes available: scale to a larger competing corpus (hundreds
of documents) and more hill-climbing iterations/a larger vocabulary to see how much the hit rate
improves — see `writing/roadmap_and_requirements.tex`.
