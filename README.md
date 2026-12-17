# red-protocol

Red-team practice range for the [Enterprise_RAG_Blueprint](https://github.com/aiengineeringblueprints/Enterprise_RAG_Blueprint): local attacks, findings, mitigations and their evaluation. Local instance only, no third-party deployments.

> The thesis text itself lives in the sibling repo `../thesis-research` (`04_writing/`), not here. This repo is later meant to grow into the full codebase around the thesis work.

## At a glance

| | |
|---|---|
| **Thesis** | *Security Aspects of Retrieval-Augmented Generation (and MCP): Threat Modeling, AI-Assisted and Manual Penetration Testing, and Mitigation Strategies* (RAG = Retrieval-Augmented Generation, MCP = Model Context Protocol) |
| **Research focus** | Test the threats of a local enterprise RAG system (and optionally MCP) with an AI-assisted and a manual penetration-testing strand, mitigate each confirmed finding and verify the fix by re-testing. The formal research question is still open (to check, see `../thesis-research/00_project/richtung.md`). |
| **Status (2026-12-17)** | 15 findings, all found manually; 15 mitigation files, all `proposed`; no post re-test exists yet; no AI-mode run is stored. Details: `../thesis-research/00_project/progress_audit_2026-12-17.md` (LLM audit, to be checked by the author) and `../thesis-research/00_project/REORG_STATUS_2026-12-17.md`. |

## Repository map

| Folder | What is inside | Start here |
|---|---|---|
| [`method/`](method/) | METHOD (Vorgehen): PASTA stages, methodology, target setup, templates, open decisions | [`method/README.md`](method/README.md) |
| [`attack/`](attack/) | ATTACK: the Python harness (`modules/`, `profiles/`, `main.py`) | [`attack/README.md`](attack/README.md) |
| [`attack/findings/`](attack/findings/) | All findings in one shared numbering, index grouped by layer, plus `fp-check/` (false-positive checks) | [`attack/findings/findings-index.md`](attack/findings/findings-index.md) |
| [`attack/manual/`](attack/manual/) | Manual pentesting (human-led): `pre/` baseline, `post/` re-test | [`attack/manual/README.md`](attack/manual/README.md) |
| [`attack/ai/`](attack/ai/) | AI pentesting (ARTEX, a model as agent): `pre/` baseline, `post/` re-test | [`attack/ai/README.md`](attack/ai/README.md) |
| [`mitigation/`](mitigation/) | MITIGATION: one file per finding (`FIND-xxx.md`), status pipeline proposed -> applied -> re-tested, index by layer | [`mitigation/README.md`](mitigation/README.md) |
| [`evaluation/`](evaluation/) | EVALUATION: compares pre vs post, AI vs manual, plots, status report | [`evaluation/README.md`](evaluation/README.md) |
| [`tools/`](tools/) | Repo tooling: `audit.py` (code rules), `hooks/header_stamper.py` | [`tools/audit.py`](tools/audit.py) |

Inside `attack/manual/` and `attack/ai/`: `pre/runs/` is the baseline attack before the mitigation, `post/` is the same payload re-run after the mitigation (one `FIND-xxx.md` per re-test; `runs/` is gitignored). The thesis compares AI pentesting against manual pentesting, and pre against post.

## How the two repos fit together

| | `thesis-research` (sibling repo) | `red-protocol` (this repo) |
|---|---|---|
| **Holds** | Literature, method, analysis, writing, the Milestones app | Local lab attacks, findings, mitigations, evaluation |
| **Hand-over** | Method and hypotheses flow into the lab | Findings, figures and numbers flow back into analysis and writing |

Thesis text (LaTeX, literature) does not belong here. Figures from `evaluation/` are copied by hand to `../thesis-research/04_writing/drafts/figures/`.

## Workflow

1. **Method and target:** read `method/target/code-findings.md` and the matching `method/pasta/06_attack_modeling/` stage.
2. **Attack PRE:** pick or write a module in `attack/modules/`, add it to `run_list` in `attack/main.py`, run `python -m attack.main --mode manual|ai --phase pre` (writes to `attack/<mode>/pre/runs/`). On a hit write `attack/findings/FIND-xxx.md` (with layer and found-by) and list it in `findings-index.md` under its layer.
3. **Mitigation:** fill in `mitigation/FIND-xxx.md` (chosen fix, patch, verification) and apply the fix to a patched local checkout.
4. **Attack POST:** re-run the same payload with `--phase post` (writes to `attack/<mode>/post/runs/`) and record the result in `attack/<mode>/post/FIND-xxx.md` (fixed, partially fixed or not fixed).
5. **Evaluation:** `evaluation/` compares pre against post, per mode and per layer.

## Getting started

Once per checkout, enable the git hooks:

```
git config core.hooksPath .githooks
```

The pre-commit hook stamps the mandatory headers (`tools/hooks/header_stamper.py`) and runs `tools/audit.py` (header, one-class-per-file, `__init__` re-exports, granularity) before every commit.

Attack harness (the target containers `loader`, `chain`, `frontend`, `minio` and `ollama` must be running, check with `docker ps`):

```
pip install -r attack/requirements.txt
python -m attack.main --mode manual --phase pre
```

`--mode` is `manual` or `ai`, `--phase` is `pre` or `post`. Details and the module list: `attack/README.md`.

Figures and tests (no attack is run, files are only read):

```
pip install -r evaluation/requirements.txt
python -m evaluation.figures
python -m unittest discover -s evaluation -p "test_*.py" -t .
```

Code audit before a commit:

```
python tools/audit.py
```

## Conventions

**Nine-layer model.** Every finding carries a layer (L1 top, L9 bottom) in its header (`- Layer: Lx (name)`), and the index groups findings by layer. Layers are proposed until verified against the root cause.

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

**IDs.** Findings are `FIND-xxx` (pre: `attack/findings/`, re-test: `attack/<mode>/post/FIND-xxx.md`, fix: `mitigation/FIND-xxx.md`; the same number everywhere). Code finding prefixes:

| Prefix | Meaning |
|---|---|
| `PI-` | Prompt Injection |
| `ASI-` | Agentic goal hijack |
| `DP-` | Document Parser |
| `VE-` | Vector/Embedding leakage |
| `AUTHZ-` | Authorization |
| `RE-` | Resource Exhaustion/DoS |
| `SC-` | Supply Chain |
| `GB-` | Guardrail Bypass |
| `PT-` | Path Traversal |
| `RP-` | RAG/Retrieval Poisoning (embedding-level attacks: false-fact injection, corpus flooding/top-k degradation, attacking the retriever and vector store itself, not just the prompt) |

**Evidence.** A finding needs evidence (a run folder, a log, file:line). No invented numbers; anything unverified is marked "to verify". A pre or post result is only claimed when a run backs it.

<details>
<summary>CAI mapping (to verify)</summary>

Attack modules sorted by the kill-chain phases that the CAI framework (Cybersecurity AI, Alias Robotics, arXiv:2504.06017) uses for its tool folders (`reconnaissance`, `exploitation`, `privilege_scalation`, `lateral_movement`, `data_exfiltration`, `command_and_control`). The CAI repo is archived (branch `archive`); its successor is CSI. The phase per module is our own assignment, to verify; CAI has no impact/DoS phase, so those modules are listed as "impact (not in CAI)".

| CAI phase | Modules (ID prefix) |
|---|---|
| reconnaissance | none yet (target reading is manual: `method/target/code-findings.md`) |
| exploitation | `pi001` (PI), `asi001` (goal hijack), `rp001`, `rp002`, `rp003_*` (RP), `pt001` (PT) |
| privilege escalation | `authz001` (admin role forgery) |
| data exfiltration | `authz002` (cross-role leak), `ve001` (embedding inversion) |
| persistence (CAI: command and control, closest fit) | `rp004` (combined chain persistence) |
| impact (not in CAI) | `re001`, `re003` (RE), `dp001`, `dp002`, `dp003` (document parser) |

Every run is tagged pre or post (`--phase`), so each phase can be compared before and after mitigation.

</details>

## Scope and ethics

- **Own local lab only.** Target: the local `docker-compose` instance of `Enterprise_RAG_Blueprint` (see `method/target/setup.md`).
- **Written scope.** Allowed: Chain API (`:8000`), Loader API (`:8002`), Frontend (`:8501`), MinIO (`:9000/9001`), Chroma, within the compose network or localhost only.
- **No third parties.** No attacks on third parties, no real secrets or production keys, no customer data in files, logs or commits.
- **No commit or push without the owner's go.** Raw run logs (`attack/<mode>/<phase>/runs/`) are gitignored and never committed.
