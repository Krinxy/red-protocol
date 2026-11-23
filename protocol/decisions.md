# Decisions only you can make

Migrated out of `writing/roadmap_and_requirements.tex` (deleted — it was 100% status/
planning/action-item content with no business being a compiled LaTeX document; see
`protocol/qwen-todo.md` for the task-shaped half of what it contained).

## Disclosure path for FIND-001..009 (and now ..014)
Upstream is [aiengineeringblueprints/Enterprise_RAG_Blueprint](https://github.com/aiengineeringblueprints/Enterprise_RAG_Blueprint)
(Weeger et al., ICSA 2026 Poster, arXiv:2604.01395) — a real academic team, not an
anonymous repo. Clean path: GitHub's "Report a vulnerability" flow on that repo (works
without write access, opens a private draft the maintainers see), using the findings as
the write-up — `writing/full_attack_atlas.tex`'s "Testing the Blueprint's own paper
claims" section already maps each finding against a specific claim their own paper
makes, which is the strongest framing for an academic team: "here's where the reference
architecture doesn't yet deliver what the paper says it does," not "your app has bugs."
They'd then be the ones to request a CVE via GitHub's CNA. **Your call, not something to
do on your behalf without you reading the findings first.**

## Where the bigger/uncensored model actually runs
Per your earlier correction: it's not that this session's model is weaker, it's that this
session carries safety gates (e.g. the `trust_remote_code=True` denial on QWEN-001) a
dedicated, owner-reviewed execution environment doesn't carry the same way. You mentioned
a dedicated host ("Spark") being acquired — once that's real, re-point `writing/task_spec_schema.json`
tasks at it instead of this machine. Until then: don't run a ~27B+ model side-by-side with
the Blueprint stack/Docker/ARTEX on this machine — confirmed empirically that even
`qwen2.5:7b-instruct` pushed it into a low-memory kill event.

## paper-orchestra (thesis-research) setup
Vendored at `thesis-research/documents/paper-orchestra/`, not run. Needs its own `.env`
(not this project's): `SEMANTIC_SCHOLAR_API_KEY`, one of `GEMINI_API_KEY` /
`VERTEX_AI_PROJECT`+`LOCATION` / `OPENAI_API_KEY`, plus its own Conda env (Python 3.11).
Pipeline: Outline -> Literature Review -> Section Writing -> Content Refinement -> Plotting,
consuming `--raw_materials_dir` (point at `thesis-research/documents/research-log.md` +
`writing/full_attack_atlas.tex` + `protocol/findings/`) and `--latex_template_dir` (a
conference-style template close to ICSA's). Not configured — cost/key decision, not
something to set up silently.
