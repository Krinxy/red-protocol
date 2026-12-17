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

## Web research pass, 2026-11-23 — what's current, what's checked against this target
User asked what's out in current research on embedding/retriever/chain/loader attacks,
and what combined issues could matter. Four threads, each checked against the actual
target code/running versions where possible, not just cited:

**1. Embedding inversion — a concrete, executable next step, not yet attempted.**
Zero2Text~\parencite{kim2026zero2text} (arXiv:2602.01757, Feb 2026) is a training-free
inversion method that needs no leaked embedding-text pairs and works through black-box
queries alone — same "no weights, no gradients" spirit RP-003 already used against this
target's embedding endpoint. It reports 1.8x ROUGE-L / 6.4x BLEU-2 over baselines on
MS MARCO against a commercial embedding API. This target's embedding endpoint
(`Ollama /api/embed`, the same one RP-003 queries) is exactly the kind of black-box
oracle this attack needs. **Not yet attempted here** — would upgrade this category from
literature-only to a real attempt, and is a strong QWEN-00x candidate (see
`method/qwen-todo.md`).

**2. ChromaDB CVE-2026-45829 (pre-auth RCE, CVSS 10.0) and CVE-2026-45830/CVE-2026-92782
(tenant-isolation bypass, both reported unpatched through 1.5.9) — checked, does NOT
apply to this deployment as configured.** All three require Chroma's own standalone
FastAPI HTTP server to be reachable (`chroma run` / `HttpClient` mode). This target
instantiates Chroma via `persist_directory=VECTORDB_DIR` in both `chain/retriever.py:149`
and `loader/vector_store.py` — embedded `PersistentClient` mode, no separate Chroma
server process, no exposed port, confirmed via `docker ps` (no `chroma` container) and
`docker exec {chain,loader} pip show chromadb` (installed version: **1.5.9**, the exact
version these CVEs report as still vulnerable — but the vulnerable component, Chroma's
own HTTP API, is never started here). **Forward-looking risk worth stating plainly:** a
common real-world scaling path for exactly this architecture is moving Chroma out of
embedded mode into its own server so multiple services can share one index — if this
Blueprint (or a deployment based on it) ever makes that move without also pinning/
patching chromadb past 1.5.9, CVE-2026-45829 becomes live on day one. Worth a line in the
thesis: "secure today" here is a property of the deployment topology, not the pinned
(in this case, unpinned — SC-001) dependency version.

**3. LangChain CVE-2025-68664 (deserialization via `dumps()`/`load()`, CWE-502, CVSS 9.3)
and the `RecursiveUrlLoader` SSRF family (CVE-2023-46229, CVE-2026-26019,
CVE-2026-27795) — checked, neither applies.** `docker exec {chain,loader} pip show
langchain-core` reports **1.7.7**, well past the patched 0.3.81/1.2.5 for the
deserialization CVE. `grep`ing `chain/`/`loader/` for `RecursiveUrlLoader`,
`WebResearchRetriever`, or any `langchain.load`-module `dumps`/`loads` usage found
none — only plain `json.dumps`/`json.loads` for unrelated metadata, and no URL-fetching
document loader anywhere (uploads are file-only). Genuinely not present, not just
unexploited.

**4. Combined risk — the user's actual question ("was kombiniert kann auch probleme
auslösen").** No single new vulnerability found here beats what's already confirmed, but
three already-confirmed findings compound into something worse than any one alone:
AUTHZ-001/002 (no identity check on `user_roles` or the upload endpoint at all) +
RP-003 (one anonymous upload dominates retrieval for unrelated queries, 75-100% hit
rate) + RE-001 (zero rate limiting anywhere) together mean an attacker can re-poison the
entire tenant's retrieval index, repeatedly, for free, indefinitely, fully
unauthenticated — not a one-time injection but a sustained, cost-free denial of
*correct* service for every user querying this index, which is a stronger framing for
the thesis than treating RP-003 and the authz findings as independent data points. Also
GB-002 (guardrail only ever checks `question`, never retrieved context) means this
entire chain never once passes through the one safety control the Blueprint has — not
new information, but worth stating explicitly as a chain rather than three bullet points
in a table.

See `method/qwen-todo.md` for the inversion-attack task spec and
`../thesis-research/04_writing/drafts/references.bib` for the new citations (Zero2Text, the RAG-threats survey).
