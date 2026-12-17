# CLAUDE.md: play rules for red-protocol

## Where each kind of file goes
- Method, PASTA, target notes, templates, decisions: `method/`.
- Attack code (modules, client, profiles): `attack/`.
- Findings (all modes, one shared numbering) and their false-positive checks: `attack/findings/`, `attack/findings/fp-check/`.
- Who attacks decides the folder. AI pentesting (`attack/ai/`) = human -> MCP -> ARTEX with an AI
  agent that checks the system on its own, and the attack is logged. Manual pentesting
  (`attack/manual/`) = we ourselves look at the system, with pentest tools and the Python harness.
  Each has `pre/` and `post/`.
- Raw run logs: `attack/<mode>/pre/runs/` and `attack/<mode>/post/runs/` (gitignored, never commit them).
- Re-tests after a mitigation: `attack/<mode>/post/FIND-xxx.md` (same payload as the pre run).
- Mitigations: `mitigation/FIND-xxx.md`, one file per finding, fixed section order (template `method/templates/mitigation.template.md`, workflow in `mitigation/README.md`). Status pipeline: proposed -> applied -> re-tested.
- Plots, exporter, status report: `evaluation/`.
- Thesis text (LaTeX, literature) does NOT belong here: it lives in `../thesis-research/04_writing/`.

## IDs
- Code finding IDs: `PI-`, `AUTHZ-`, `RE-`, `SC-`, `GB-`, `PT-`, `RP-` (see README).
- Findings: `FIND-xxx`, same number in the finding, the mitigation file and the post re-test.
- Every finding header has `- Layer: Lx (name)` (9-layer model, see README, mark unverified layers
  "(proposed, to verify)") and `- Found by: manual | ai`. All 15 existing findings are manual. List new findings in `attack/findings/findings-index.md` under their layer.

## Evidence
- A finding needs evidence (a run folder, a log, file:line). No invented numbers.
- Mark anything unverified as "prüfen" or "to verify". A pre or post result is only claimed
  when a run backs it.

## Security
- Security testing only against the local lab, inside the written scope (README, Scope).
- No real secrets, tokens or customer data in files, logs or commits.

## Git and style
- No commit and no push without the owner's explicit go.
- No worktrees.
- No Co-Authored-By lines in commit messages.
- Never use the long dash character (U+2014) anywhere.
- Every `.py` file needs the owner header, run `python tools/audit.py` before committing.
