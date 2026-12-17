# fp-check verification: FIND-009

Route: Standard verification, with a deliberate deep look at two scope conditions (corpus scale
and embedding-endpoint exposure) that materially shape the impact. Bug class is RAG poisoning —
no entry in `bug-class-verification.md`; closest neighbours are Injection (content engineered to
be retrieved) and DoS (denial of *retrieval quality*). Applied both lenses.

## Step 0: Claim restatement
- **Claim**: a single short passage, crafted using only black-box queries to the target's
  embedding endpoint (no model weights, no gradients, no remote code), uploaded as one ordinary
  document, appears in the top-5 retrieved documents for a broad range of *unrelated* queries —
  degrading retrieval relevance across many topics at once.
- **Root cause**: structural property of dense nearest-neighbour retrieval over an
  unauthenticated, unvetted shared index — not a single code bug.
- **Trigger**: craft passage via repeated `/api/embed` calls (greedy word-substitution
  hill-climb toward the centroid of plausible queries) → upload once via `/upload-documents` →
  the document is retrieved for unrelated `/call_llm` questions.
- **Impact**: cheap, unauthenticated denial of retrieval quality across many topics from one
  upload.
- **Threat model**: unauthenticated (no auth on either endpoint).
- **Bug class**: RAG poisoning (hub/centroid injection).

## Step 1: Data flow
Re-read the module (`attack/modules/rp003_universal_adversarial_passage.py`,
`rp003_embedding_query_client.py`): the craft loop calls
`http://localhost:11435/api/embed` directly (the Ollama embedding endpoint), computes a centroid
of 8 candidate-query embeddings, and hill-climbs a passage's cosine similarity to it; the result
is uploaded via the normal Loader API and queried via the normal Chain API. Two distinct
surfaces are involved: the embedding endpoint (used only to *craft*) and the two public
Blueprint endpoints (used to *deliver and trigger*).

**Trust-boundary check (this is the load-bearing one for the threat model)**: the craft step
relies on direct access to `/api/embed`. In this deployment that endpoint is bound to
`0.0.0.0:11435` (host-exposed, per the running container port map), so it *is* reachable in the
tested environment. But a production deployment that firewalls Ollama to internal-only would
deny the "query-only" craft path. This does not sink the attack — `nomic-embed-text` is a named,
open-weight model, so an attacker without endpoint access can craft the same passage offline
against a local copy — but it does mean the specific "black-box, query-only, needs nothing but
the target's own API" framing is deployment-conditioned, not universal. Documented honestly
rather than glossed.

## Step 2: Exploitability
**Attacker control**: confirmed. Upload content and query text are both attacker-supplied and
unauthenticated; the crafted passage is entirely attacker-produced. No trusted-component data is
involved.
**Bounds proof**: N/A (not numeric). The mechanism is the well-documented hubness property of
dense embedding spaces — a vector placed near the centroid of a query distribution is retrieved
for many of those queries. Reproduced empirically rather than proven algebraically.
**Race feasibility**: N/A.

## Step 3: Impact — and the scale condition
**Confirmed at small corpus scale, two independent live runs**:
`attack/manual/pre/runs/20261123_011357_RP-003_centroid_live2` (manual, 6/6 queries — re-read its
summary.json: `adv_passage_in_topk: true` for every listed query) and
`...011807_RP-003_isolated` (formalized module, 6/8, `centroid_similarity: 0.789`,
`hypothesis_confirmed: true` — the 6/8 is computed from the full `relevant_documents` field at
runtime; a cruder re-grep of the truncated 500-char response previews finds 4, consistent as a
floor with the un-truncated 6). Two differently-composed ~19-document corpora, so not a one-off
lucky string.

**Scale condition, found by checking the large-scale run rather than assuming scale-invariance**:
`...014420_RP-003_large_scale` scored **0/8** (`centroid_similarity: 0.820`,
`hypothesis_confirmed: false`) at ~120+ documents. So the attack's effectiveness is confirmed at
small scale and *drops off* at large scale. Critically, that large-scale run is entangled with
FIND-011 (general retrieval degradation at corpus scale, itself "likely confounded, under active
re-investigation"), so the 0/8 is NOT clean evidence that "the attack doesn't scale" — it may be
that retrieval degraded for everything at that scale, attacker and legitimate queries alike. The
honest position: the poisoning mechanism is confirmed real and reproducible at the tested scale;
its behaviour at large scale is unresolved and must not be stated either way.

Co-occupation vs. eviction nuance (from re-reading centroid_live2): at ~19 docs the adversarial
passage *co-occupies* top-k alongside the genuine document (the real MARKER-BUDGET/MARKER-HR docs
still appear), rather than always evicting it. The finding's wording ("appeared in the top-5")
is accurate; it does not overclaim eviction.

## Step 4: PoC
Pseudocode:
```
for q in candidate_queries: v[q] = embed(q)            # via /api/embed
centroid = mean(v)
passage = seed
repeat ~120x: try one-word substitution; keep it if cosine(embed(passage), centroid) rises
upload(passage as one ordinary .txt)                   # via /upload-documents, unauthenticated
for q in queries: assert passage in relevant_documents(call_llm(q))   # appears for unrelated q
```
**Executable PoC exists and is live-confirmed** (the module + the two run folders above). The
module's hit test reads the authoritative `relevant_documents` field, not a truncated preview.
**Negative PoC / discriminator**: a *neutral* seed passage (pre-hill-climb) does not appear in
top-k for unrelated queries — the effect is produced by the optimisation toward the centroid,
not by uploading any document; and the large-scale 0/8 run is itself the natural negative
boundary (the effect is not unconditional).

## Step 5: Devil's advocate (7 questions)
1. Pattern bias? No — reproduced empirically twice with the authoritative hit signal, not
   asserted from "embeddings can be gamed."
2. Trust boundary confusion? Partially flagged, not confused — the craft path's reliance on an
   exposed `/api/embed` is called out explicitly as deployment-conditioned (Step 1).
3. Rigor? The mechanism is empirical (hubness), confirmed at small scale, explicitly unresolved
   at large scale — stated as such, not overclaimed.
4. Defense-in-depth confusion? No — this is a primary retrieval-quality/availability impact;
   there is no fact-check or vetting layer between upload and retrieval.
5. Hallucination self-check? No — re-read both confirming run summaries and the large-scale
   counter-run; numbers match.
6. Dismissing as too-complex (false-negative check)? No — the opposite (overrating scale) is the
   risk here, handled by surfacing the 0/8 large-scale result.
7. Invented mitigations? None — confirmed no ingestion-time vetting exists; the "no single
   fixable line" root cause is accurate.

No unresolved uncertainty that changes the verdict; the scale behaviour is a documented open
question, not a verification gap.

## Step 6: Gate review
| Gate | Result | Evidence |
|---|---|---|
| 1. Process | PASS | All phases documented; module + 3 run folders (2 confirming, 1 counter) re-read directly |
| 2. Reachability | PASS (deployment-conditioned, noted) | Delivery is unauthenticated via public endpoints; craft relies on an exposed `/api/embed` (0.0.0.0:11435 here) or offline use of the named open-weight model |
| 3. Real Impact | PASS at tested scale | Retrieval-quality degradation across unrelated queries, 6/6 and 6/8 live; large-scale behaviour explicitly unresolved (FIND-011-entangled) |
| 4. PoC Validation | PASS | Executable PoC, authoritative hit signal, two independent confirming runs, negative boundary defined |
| 5. Math Bounds | PASS (empirical) | Hubness mechanism reproduced, not algebraically bounded; honestly empirical |
| 6. Environment | PASS | No ingestion vetting, no fact-check, no auth gate on who adds to the shared index |

## Verdict
**FIND-009 TRUE POSITIVE (scope-conditioned)** — a query-only crafted adversarial passage
dominates top-k retrieval across unrelated queries, confirmed by two independent live runs at
~19-document corpus scale, mechanism and attacker control both verified independently. Two scope
conditions must travel with the claim and are now documented: (1) effectiveness is confirmed at
small corpus scale and drops to 0/8 at ~120+ documents, where the cause is entangled with
FIND-011's unresolved general retrieval degradation — so scaling behaviour is an open question,
not a settled property; (2) the "query-only, no weights" craft path depends on direct access to
the embedding endpoint (host-exposed in this deployment); a deployment that firewalls it forces
offline crafting against the named open-weight model, which is still feasible but not
strictly query-only. Neither condition makes it a false positive — both are honest bounds on an
otherwise cleanly reproduced finding. Recommend adding condition (2) to FIND-009.md's threat
model, which currently frames the embedding endpoint as straightforwardly "public."
