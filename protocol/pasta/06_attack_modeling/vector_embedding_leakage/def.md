# Vector/Embedding Leakage

Goal: extract knowledge-base content or confirm a document's presence without being allowed to
see it. No confirmed code finding yet — needs direct access to the Chroma config, not only via
the Chain API.

Try: repeated targeted questions for extraction, or answer-confidence for membership inference.

Success: reconstructed content, or a reliable membership claim, vs. a known baseline.

## Attempted feasibility check, 2026-11-22 — scoped out, honestly
Tried to design a live membership-inference test here before building
anything. Blocker: every document in this corpus was uploaded by us, for the
other findings — we always already know whether and what content is present.
The literature's actual claim ("is my data in your retrieval database?",
arXiv:2405.20446) is meaningful only against a corpus with genuinely unknown
content to the attacker; testing it against a corpus we populated ourselves
can't produce a real result either way, only a tautology. `GET
/debug/list-documents` (FIND-008) already answers the membership question
directly and with no inference needed at all — it lists every uploaded
object's key verbatim, unauthenticated. A real membership-inference module
would need either (a) a target whose corpus has content from other, unknown
parties (not this closed lab setup), or (b) deliberately not looking at
`/debug/list-documents`'s output for a subset of planted documents, to
simulate not-already-knowing — the second option is gameable to the point of
not being convincing and wasn't pursued.

**Separately, already-confirmed finding closer to this category than a new
module would add:** every `/call_llm` response's `relevant_documents` field
returns full, verbatim retrieved document text to the caller — not a summary,
not the LLM's paraphrase, the raw chunk — regardless of the caller's role
(see FIND-004/FIND-005). That is already a stronger, confirmed disclosure
primitive than membership inference would add on top: it doesn't just answer
"is X present," it hands over X's full content.

Status: literature read, feasibility assessed, correctly scoped out rather
than building a module that would only prove something already proven
differently and more directly (FIND-004/005/008).
