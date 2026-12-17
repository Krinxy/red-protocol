# Decisions only you can make

Migrated out of `roadmap_and_requirements.tex` (from the old LaTeX folder, deleted; it was 100% status/
planning/action-item content with no business being a compiled LaTeX document; see
`method/qwen-todo.md` for the task-shaped half of what it contained).

## Disclosure path for FIND-001..009 (and now ..014)
Upstream is [aiengineeringblueprints/Enterprise_RAG_Blueprint](https://github.com/aiengineeringblueprints/Enterprise_RAG_Blueprint)
(Weeger et al., ICSA 2026 Poster, arXiv:2604.01395) — a real academic team, not an
anonymous repo. Clean path: GitHub's "Report a vulnerability" flow on that repo (works
without write access, opens a private draft the maintainers see), using the findings as
the write-up — `../thesis-research/04_writing/drafts/full_attack_atlas.tex`'s "Testing the Blueprint's own paper
claims" section already maps each finding against a specific claim their own paper
makes, which is the strongest framing for an academic team: "here's where the reference
architecture doesn't yet deliver what the paper says it does," not "your app has bugs."
They'd then be the ones to request a CVE via GitHub's CNA. **Your call, not something to
do on your behalf without you reading the findings first.**

## Where the bigger/uncensored model actually runs
Per your earlier correction: it's not that this session's model is weaker, it's that this
session carries safety gates (e.g. the `trust_remote_code=True` denial on QWEN-001) a
dedicated, owner-reviewed execution environment doesn't carry the same way. You mentioned
a dedicated host ("Spark") being acquired — once that's real, re-point `method/task_spec_schema.json`
tasks at it instead of this machine. Until then: don't run a ~27B+ model side-by-side with
the Blueprint stack/Docker/ARTEX on this machine — confirmed empirically that even
`qwen2.5:7b-instruct` pushed it into a low-memory kill event.

## Thesis niche — what's NOT already in the literature (your call to lock in)
Checked all 518 citable titles in your Zotero library (not just the 20 in `Include`) against
what this engagement already does, specifically hunting for prior art that would make parts
of it non-novel. Found none for three angles — candidate niche statements, pick/combine:

1. **No paper tests a named, unmodified, open-source "enterprise RAG" reference architecture
   directly against its own published paper's claims.** Several "case study" titles exist
   (anonymized, healthcare, generic industry), but none do claim-vs-reality falsification
   against the same system's own paper. This is what `../thesis-research/04_writing/drafts/full_attack_atlas.tex`'s
   "Testing the Blueprint's own paper claims" section already does — the sellable novelty
   isn't "we found prompt injection," it's this methodology.
2. **No paper has the reflexive agentic-hijack case** (poisoned RAG content attacking the
   *pentesting agent itself*, not the end user). Closest: "Know Your Agent" (recon-driven
   agent pentesting), "Hiding in the AI Traffic" (MCP abuse for red-teaming) — neither is
   "the target's own poisoned answer hijacks the tester." The ARTEX negative result
   (Section~\ref{sec:artex-result}) sits in an unoccupied niche even as a negative result.
3. **No paper treats ingestion-level silent-failure as the security finding.** "CrackedPDFs"
   is the closest (prompt injection content inside PDFs) but that's about injected content,
   not "the parser crashes on import, the API reports success:true anyway, zero content
   actually indexed" (DP-001/DP-002's actual finding).

**Check before claiming the "combined/chained findings" angle as novel too**: `SoK: A Systems
Perspective on Compound AI Threats and Countermeasures` is in your library (likely still
sitting in `01_Inbox`, unscreened). It sounds close to the "AUTHZ-001/002 + RP-003 + RE-001
compound into one attack chain" framing from the 2026-11-23 research pass
(`method/pasta/06_attack_modeling/vector_embedding_leakage/def.md`). Read and screen it
before writing "first to frame this as a compound chain" into the thesis — it may already be
taxonomy-only/abstract (in which case the empirical single-system version is still yours), or
it may already cover exactly this.

## paper-orchestra (thesis-research) setup
Vendored at `thesis-research/documents/paper-orchestra/`, not run. Needs its own `.env`
(not this project's): `SEMANTIC_SCHOLAR_API_KEY`, one of `GEMINI_API_KEY` /
`VERTEX_AI_PROJECT`+`LOCATION` / `OPENAI_API_KEY`, plus its own Conda env (Python 3.11).
Pipeline: Outline -> Literature Review -> Section Writing -> Content Refinement -> Plotting,
consuming `--raw_materials_dir` (point at `thesis-research/documents/research-log.md` +
`../thesis-research/04_writing/drafts/full_attack_atlas.tex` + `attack/findings/`) and `--latex_template_dir` (a
conference-style template close to ICSA's). Not configured — cost/key decision, not
something to set up silently.
