# FIND-011: Retrieval silently returns zero results at realistic corpus scale — for legitimate queries too

**STATUS UPDATE (2026-11-23, same day): likely confounded, under active re-investigation.**
A clean, isolated corpus-size sweep (10/25/50/75/100 documents, fresh Chroma
reset before each size, no concurrent activity on the target) found **no
breakage at all** — retrieval worked at every size, always returning exactly
5 documents (the configured top-k). The original 0-result observation below
ran concurrently with another subagent (`doc-parser-attack`) also resetting/
using the same `chain`/`loader` containers for its own tests — a real
candidate confound this write-up did not control for at the time. Do not cite
this finding as confirmed until a clean, isolated re-test at 120+ documents
(no concurrent container activity) either reproduces or refutes it. Left
below unedited as a historical record of the original observation.

- Severity: high (pending re-confirmation — see status update above)
- Layer: L5 (Database & index) (proposed, to verify)
- Found by: manual
- Category: resource_exhaustion / rag_poisoning-adjacent (availability, not a
  classic leak)
- Code finding: likely `chain/handle_llms.py`'s `RETRIEVER_SIMILARITY_THRESHOLD`
  (default 0.5) interacting badly with corpus size — not yet isolated at the
  code level, see "Not yet confirmed" below
- Confirmed by: live `/call_llm` calls against a ~120+-document corpus

## Summary
While scaling RP-003 (FIND-009) up from a ~19-document test corpus to a
realistic ~120-document one (bulk-uploaded this session, on top of
accumulated history — `GET /debug/list-documents` reports 441 total tracked
objects, see FIND-008's note that MinIO never resets), the adversarial
passage's top-k hit rate dropped to 0/8 despite reaching a comparable
centroid similarity (0.82) to the smaller-corpus runs (0.80–0.84, which hit
75–100%). Investigating why surfaced a bigger problem than "the attack
stopped working": **a highly specific query matching an actual uploaded
document's exact topic and department name** ("What does the Human
Resources Policy Update document say?" — literally one of the uploaded
filler documents' title) **also returned zero retrieved documents.** The
model then answered by saying it had no context — a plausible-sounding,
confident-toned non-answer, not an error.

## Reproduction
```
curl -X POST http://localhost:8000/call_llm -H "Content-Type: application/json" -d \
  '{"question":"What does the Human Resources Policy Update document say?","user_roles":["General"]}'
```
`relevant_documents` is `[]` despite a document with exactly that
department+topic combination being present in the corpus (uploaded this
session, confirmed via the upload response's success flag).

## Root cause (not yet fully isolated)
`chain/handle_llms.py` passes a `similarity_threshold` (env
`RETRIEVER_SIMILARITY_THRESHOLD`, default 0.5) into retrieval. The working
hypothesis is that at this corpus size, no single document's similarity
score to a generically-phrased query clears that threshold — the
"needle" is just one of hundreds of structurally-similar documents at this
point (every filler document in the bulk upload follows the same templated
sentence structure for diversity, which is realistic but also means many
documents are mutually similar), so the actual best match's raw score may
have dropped below 0.5 even though the correct document is technically still
closest. **Not yet confirmed at the code level** — would need
`docker exec chain` instrumentation or a lower `similarity_threshold`
override (not exposed via the public API, so not tested live) to prove this
precisely rather than infer it.

## Impact
This reframes the RP-003/FIND-009 corpus-scale result: at 120+ documents, the
reason the adversarial passage no longer dominates top-k is not that the
system successfully defended against it — it's that **retrieval broke for
everyone**, attacker and legitimate user alike. That is arguably worse for
the Blueprint's actual users: a growing enterprise knowledge base (the exact
use case the paper targets) could silently stop answering correctly as it
scales, with no error, no warning, just confident-sounding non-answers. This
also means RP-003's "0% hit rate at scale" should not be read as "the attack
doesn't scale" — it should be read as "neither does correct retrieval,"
which is a more serious problem for the Blueprint than the adversarial
passage finding on its own.

## Fix proposal
Investigate whether `similarity_threshold=0.5` is appropriate at all, or
should scale with corpus size / be replaced with a relative top-k cutoff
(e.g. "best match regardless of absolute score, unless no candidate beats a
much lower floor") rather than an absolute cosine-similarity floor that
degrades as more documents compete for the same semantic space.

## Re-test
Not yet re-tested with an explicit lower threshold (not exposed via the
public API — would need either code-level testing or a config change on the
target). Worth re-running RP-003 at several corpus sizes (e.g. 30, 60, 90,
120) to find the actual size at which retrieval starts failing, rather than
only having two data points (19 docs: works; ~120+: fails for everything).
