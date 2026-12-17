# Experiment <EXP-id>: <short name>

One file per run, kept next to the raw evidence as `attack/<mode>/<phase>/runs/<run-folder>/experiment.md`.
It is a lab-notebook record: write the hypothesis BEFORE the run, fill the rest right after it, never edit an
observation afterwards (add a dated correction line instead). Keep the `- Field: value` lines machine-readable.

- ID: <run-folder name verbatim, e.g. 20261122_150806_AUTHZ-001_isolated> (`<YYYYMMDD_HHMMSS>_<attack-id>_<name>`)
- Date and time: <YYYY-MM-DD HH:MM, timezone>
- Mode: manual | ai (who attacked: a human, or an AI agent such as ARTEX; for ai name the agent and its model)
- Phase: pre | post (post = same payload after the mitigation was applied)
- Layer: L<x> (<name>) (9-layer model, see root README; mark "(proposed, to verify)" if unsure)
- Attack ID / module: <e.g. AUTHZ-001> / `attack/modules/<file>.py`
- Linked finding: `attack/findings/FIND-<nnn>.md` (or "none yet")
- Linked mitigation: `mitigation/FIND-<nnn>.md` (or "none yet")
- Paired record: <EXP-id of the pre run if phase is post, else "none">

## Hypothesis
What exactly should happen if the weakness exists, and what would refute it. Written before the run.
Expected observation that counts as confirmed: <...>. Expected observation that counts as refuted: <...>.

## Setup
- Target: Enterprise_RAG_Blueprint, commit `<hash>` (patched checkout for post: `<hash>` plus patch `<ref>`)
- Versions: Python <x>, harness commit `<hash>`, key dependencies (e.g. chromadb, pypdf) <x>
- Model(s): chat `<name:tag>`, embedding `<name:tag>`, temperature/seed if set
- Config: guardrails on/off, roles, corpus state (fresh reset yes/no, document count), concurrent activity on the
  target (must be "none", otherwise name it, see FIND-011 for why)
- Harness command and parameters: `python -m attack.main --mode <mode> --phase <phase>`, run_list entry <...>

## Exact payload / command
The literal request, document, prompt or command, copied verbatim (no paraphrase). Secrets and tokens redacted.
```
<payload or curl command>
```

## Raw evidence
- Run folder: `attack/<mode>/<phase>/runs/<run-folder>/` (gitignored, never committed)
- Files: `requests.jsonl`, `summary.json`, <other>
- Checksum or line reference of the decisive request/response: <...>

## Observation
What was measured, as numbers and short verbatim quotes. No interpretation here. Mark anything not verified as
"to verify".

## Result
confirmed | refuted | partial | invalid (state why)
Metric: <name> = <value> (n = <trials>, interval or repeat count if any). For post: fixed | partially fixed | not fixed.

## Threats to validity
- Internal: confounders (concurrent runs, stale corpus, model non-determinism, lucky seed), n too small.
- Construct: does the metric measure the weakness, or something near it?
- External: what this does and does not say beyond this model, corpus size and deployment.
- What was NOT tested.

## Next step
Follow-up run, finding to write, or mitigation to start. If a finding exists or is created, its Severity, Layer and
Found by lines must agree with this record (Mode above).
