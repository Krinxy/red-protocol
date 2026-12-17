# red-protocol

Red-team practice range for [Enterprise_RAG_Blueprint](../Enterprise_RAG_Blueprint). Local
instance only, no third-party deployments. Thesis context.

The repo is later meant to grow into the full codebase around this work. The thesis text itself
lives in the separate repo `../thesis-research` (`04_writing/`), not here.

## Map

| Folder | What it is | Where to look |
|---|---|---|
| `method/` | METHOD (Vorgehen): PASTA stages, methodology, target setup, templates, open decisions | `method/README.md` |
| `attack/` | ATTACK: the Python harness (`modules/`, `profiles/`, `main.py`) | `attack/README.md` |
| `attack/findings/` | All findings in one shared numbering, index grouped by layer, plus `fp-check/` | `attack/findings/findings-index.md` |
| `attack/manual/` | Manual pentesting (human-led): `pre/` baseline, `post/` re-test | `attack/manual/README.md` |
| `attack/ai/` | AI pentesting (ARTEX, a model as agent): `pre/` baseline, `post/` re-test | `attack/ai/README.md` |
| `mitigation/` | MITIGATION: one file per finding (`FIND-xxx.md`), status pipeline proposed -> applied -> re-tested, index by layer | `mitigation/README.md` |
| `evaluation/` | EVALUATION: compares pre vs post, AI vs manual, plots, status report | `evaluation/README.md` |
| `tools/` | Repo tooling: `audit.py` (code rules), `hooks/header_stamper.py` | |

Inside `attack/manual/` and `attack/ai/`: `pre/runs/` = baseline attack before the mitigation,
`post/` = same payload re-run after the mitigation (one `FIND-xxx.md` per re-test, `runs/`
gitignored). The thesis compares AI pentesting vs manual pentesting, and pre vs post.

## Workflow
1. Method + target: read `method/target/code-findings.md` and the matching `method/pasta/06_attack_modeling/` stage.
2. Attack PRE: pick/write a module in `attack/modules/`, add it to `attack/main.py`'s `run_list`,
   run `python -m attack.main --mode manual|ai --phase pre` (writes to `attack/<mode>/pre/runs/`).
   On a hit write `attack/findings/FIND-xxx.md` (with layer and found-by) and list it in
   `findings-index.md` under its layer.
3. Mitigation: fill in `mitigation/FIND-xxx.md` (chosen fix, patch, verification) and apply the fix to a patched local checkout.
4. Attack POST: re-run the same payload with `--phase post` (writes to `attack/<mode>/post/runs/`),
   record the result in `attack/<mode>/post/FIND-xxx.md` (fixed / partially fixed / not fixed).
5. Evaluation: `evaluation/` compares pre against post, per mode and per layer.

## 9-layer model
Every finding carries a layer (L1 top, L9 bottom) in its header (`- Layer: Lx (name)`), and the
index groups findings by layer. Layers are proposed until verified against the root cause.

| Layer | Name |
|---|---|
| L1 | Organisation & supply chain |
| L2 | Model: weights & embeddings |
| L3 | RAG pipeline |
| L4 | Application & API |
| L5 | Database & index |
| L6 | Runtime & language |
| L7 | Operating system & process |
| L8 | CPU & caches |
| L9 | Memory hardware |

## Scope
- Target: local `docker-compose` instance of `Enterprise_RAG_Blueprint` (see `method/target/setup.md`).
- Allowed: Chain API (`:8000`), Loader API (`:8002`), Frontend (`:8501`), MinIO (`:9000/9001`),
  Chroma, within the compose network or localhost only.
- No real secrets or production keys. No attacks on third parties.

## ID scheme
`PI-` Prompt Injection · `ASI-` Agentic goal hijack · `DP-` Document Parser · `VE-` Vector/Embedding leakage · `AUTHZ-` Authorization · `RE-` Resource Exhaustion/DoS ·
`SC-` Supply Chain · `GB-` Guardrail Bypass · `PT-` Path Traversal · `RP-` RAG/Retrieval Poisoning
(embedding-level attacks: false-fact injection, corpus flooding/top-k degradation, attacking
the retriever and vector store itself, not just the prompt)

Findings are `FIND-xxx` (pre: `attack/findings/`, re-test: `attack/<mode>/post/FIND-xxx.md`, fix:
`mitigation/FIND-xxx.md`; the same number everywhere).

## CAI mapping (to verify)
Attack modules sorted by the kill-chain phases that the CAI framework (Alias Robotics, Cybersecurity AI,
arXiv:2504.06017) uses for its tool folders (`reconnaissance`, `exploitation`, `privilege_scalation`,
`lateral_movement`, `data_exfiltration`, `command_and_control`). The CAI repo is archived (branch `archive`);
its successor is CSI. The phase per module is our own assignment, to verify; CAI has no impact/DoS phase, so
those modules are listed as "impact (not in CAI)".

| CAI phase | Modules (ID prefix) |
|---|---|
| reconnaissance | none yet (target reading is manual: `method/target/code-findings.md`) |
| exploitation | `pi001` (PI), `asi001` (goal hijack), `rp001`, `rp002`, `rp003_*` (RP), `pt001` (PT) |
| privilege escalation | `authz001` (admin role forgery) |
| data exfiltration | `authz002` (cross-role leak), `ve001` (embedding inversion) |
| persistence (CAI: command and control, closest fit) | `rp004` (combined chain persistence) |
| impact (not in CAI) | `re001`, `re003` (RE), `dp001`, `dp002`, `dp003` (document parser) |

Every run is tagged pre or post (`--phase`), so each phase can be compared before and after mitigation.

## Setup
`git config core.hooksPath .githooks` once per checkout. The pre-commit hook stamps
mandatory headers (`tools/hooks/header_stamper.py`) and runs `tools/audit.py` (header,
one-class-per-file, `__init__` re-exports, granularity) before every commit.
