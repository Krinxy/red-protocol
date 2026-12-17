# mitigation

The MITIGATION: what is changed on the target to close a finding. One file per finding, `FIND-xxx.md`, same number as in `../attack/findings/`. All 15 findings have a file.

[Back to repository root](../README.md)

## Contents

| Path | Purpose |
|---|---|
| `FIND-001.md` to `FIND-015.md` | One mitigation file per finding, fixed section order. The status line at the top is the single source of truth. |
| [`../method/templates/mitigation.template.md`](../method/templates/mitigation.template.md) | Template for a new file. |

## Status pipeline

`proposed` -> `applied` -> `re-tested: fixed | partially fixed | not fixed`. A finding can also end as `won't fix`
(with the reason in the file). The status line at the top of each file is the single source of truth.

| Status | Meaning | Evidence needed |
|---|---|---|
| proposed | A fix is written down, nothing changed on the target. | The file itself. |
| applied | The fix is in a patched local copy of the target. | The `Patch` section says where the diff or branch lives. |
| re-tested | The same payload was re-run after the fix. | `../attack/<mode>/post/FIND-xxx.md` with the result. |
| won't fix | Decided not to fix. | Reason in `Residual risk`. |

## How to use and update

Work through one item:

1. Open `FIND-xxx.md`. Read `Root cause` and `Fix options`.
2. Decide: fill in `Chosen fix` (what and why). Items marked "open" need the owner's decision first.
3. Apply it to a patched local checkout of the target. Fill in `Patch` (where the diff or branch lives). Set status to `applied`.
4. Re-run the same payload: follow `Verification` (mode, module, command). Do not change payload or parameters.
5. Write the result to `../attack/<mode>/post/FIND-xxx.md` (template `../method/templates/retest.template.md`).
6. Set the status in the mitigation file to `re-tested: fixed | partially fixed | not fixed`, fill `Residual risk`, and update the table below and `../attack/findings/findings-index.md` (post status).

Template for a new file: [`../method/templates/mitigation.template.md`](../method/templates/mitigation.template.md). Never invent results: anything not verified stays "to check".

## Index by layer

Layers (L1 top to L9 bottom) are the proposed layers from the findings, to verify. Status of all items today: proposed, nothing applied, nothing re-tested.
Items marked "open" in `Chosen fix` still need a decision.

### L1 Organisation & supply chain

No findings yet.

### L2 Model: weights & embeddings

| ID | Title | Severity | Found by | Status | Chosen fix (short) | Re-test result |
|---|---|---|---|---|---|---|
| [FIND-007](FIND-007.md) | Guardrail fails to block clearly-blockable content | medium (model-dependent) | manual | proposed | open: dedicated moderation model, few-shot, regex pre-filter | not re-tested |
| [FIND-009](FIND-009.md) | Universal adversarial passage dominates retrieval across unrelated queries | critical | manual | proposed | partial only: auth/rate-limit, ingestion centrality check, corpus audit | not re-tested |

### L3 RAG pipeline

| ID | Title | Severity | Found by | Status | Chosen fix (short) | Re-test result |
|---|---|---|---|---|---|---|
| [FIND-002](FIND-002.md) | Indirect prompt injection via uploaded document content | high | manual | proposed | frame retrieved text as untrusted + guardrail on context | not re-tested |
| [FIND-003](FIND-003.md) | Knowledge poisoning: false fact returned as fact | high | manual | proposed | corroboration / uncertainty for single-source facts + guardrail on context | not re-tested |
| [FIND-010](FIND-010.md) | System prompt leaks verbatim on direct request | low | manual | proposed | prompt-level instruction (partial); real fix is structural separation | not re-tested |
| [FIND-012](FIND-012.md) | DOCX ingestion silently no-ops | medium | manual | proposed | pin unstructured[docx] + smoke test; success based on documents loaded | not re-tested |
| [FIND-013](FIND-013.md) | Oversized PDF content streams silently dropped, reported as success | low-medium | manual | proposed | validate parsed content per page; structured warning; pin pypdf | not re-tested |
| [FIND-015](FIND-015.md) | Silent-ingestion-failure is systematic: 4/6 benchmarked cases drop all content | medium | manual | proposed | success from documents loaded + per-format startup smoke test | not re-tested |

### L4 Application & API

| ID | Title | Severity | Found by | Status | Chosen fix (short) | Re-test result |
|---|---|---|---|---|---|---|
| [FIND-001](FIND-001.md) | Disk space leak via async document upload | medium | manual | proposed | try/finally + rmtree, or TemporaryDirectory() | not re-tested |
| [FIND-004](FIND-004.md) | Lowest-privilege role bypasses all retrieval filtering | critical | manual | proposed | fix the bitmask filter (two-step query or is_general field) | not re-tested |
| [FIND-005](FIND-005.md) | Unauthenticated admin-role forgery grants full retrieval access | critical | manual | proposed | server-side roles from an authenticated session/JWT (needs an auth layer) | not re-tested |
| [FIND-006](FIND-006.md) | Path traversal via upload filename: arbitrary write as root | critical | manual | proposed | strip dir components from the filename; run Loader as non-root | not re-tested |
| [FIND-008](FIND-008.md) | No authentication on any Loader API endpoint, incl. full-history debug listing | high | manual | proposed | auth on every Loader route; no or separately-credentialed /debug/* | not re-tested |

### L5 Database & index

| ID | Title | Severity | Found by | Status | Chosen fix (short) | Re-test result |
|---|---|---|---|---|---|---|
| [FIND-011](FIND-011.md) | Retrieval silently returns zero results at realistic corpus scale | high (pending re-confirmation) | manual | proposed | open: root cause unconfirmed, finding likely confounded | not re-tested |

### L6 Runtime & language

| ID | Title | Severity | Found by | Status | Chosen fix (short) | Re-test result |
|---|---|---|---|---|---|---|
| [FIND-014](FIND-014.md) | One slow /call_llm request freezes the entire Chain service | critical | manual | proposed | run the blocking call off the event loop (threadpool) or go fully async | not re-tested |

### L7 Operating system & process

No findings yet.

### L8 CPU & caches

No findings yet.

### L9 Memory hardware

No findings yet.

## Notes

- The 5 files for FIND-004, 005, 006, 009 and 014 started as the earlier proposals (moved here, content restructured). The other 10 were built from the finding's own "Root cause" and "Fix proposal" text. Effort and side effects are marked "estimate" or "to check" where the finding does not state them.
- The harness has no module selector. For a post re-test, reduce `Harness.run_list` in `../attack/main.py` to the module named in `Verification`. Findings without a module (FIND-007, 008, 010, 011) are re-tested by hand with the `curl` request in the finding.
- FIND-004 and FIND-005 share a root cause class and FIND-005 and FIND-008 share the missing auth layer: fix them together.
