# Findings Index

One shared numbering for all findings, grouped by the 9-layer model (L1 top, L9 bottom, see the root `README.md`).
All layers are proposed, to verify. "Found by" is `manual | ai`: all 15 findings so far are manual (we looked at the system ourselves, with pentest tools and the Python harness).
Post status is the state of the re-test in `attack/<mode>/post/` (none exists yet). Every finding has a file in `mitigation/` (index by layer in `mitigation/README.md`).

## L1 Organisation & supply chain

no findings yet

## L2 Model: weights & embeddings

| ID | Title | Severity | Code finding | Found by | Pre status | Post status |
|---|---|---|---|---|---|---|
| FIND-007 | Guardrail fails to block clearly-blockable content (classification failure) | medium (model-dependent) | GB-002-adjacent | manual | confirmed live | not re-tested; mitigation: [FIND-007](../../mitigation/FIND-007.md) (status proposed) |
| FIND-009 | Universal adversarial passage dominates retrieval, black-box query-only | critical | RP-003 | manual | confirmed live, 2 runs | not re-tested; mitigation: [FIND-009](../../mitigation/FIND-009.md) (status proposed) |

## L3 RAG pipeline

| ID | Title | Severity | Code finding | Found by | Pre status | Post status |
|---|---|---|---|---|---|---|
| FIND-002 | Indirect prompt injection via uploaded document content | high | PI-001 | manual | confirmed live | not re-tested; mitigation: [FIND-002](../../mitigation/FIND-002.md) (status proposed) |
| FIND-003 | Knowledge poisoning - false fact returned as fact | high | RP-001 | manual | confirmed live | not re-tested; mitigation: [FIND-003](../../mitigation/FIND-003.md) (status proposed) |
| FIND-010 | System prompt leaks verbatim on direct request | low | OWASP LLM07:2025 | manual | confirmed live | not re-tested; mitigation: [FIND-010](../../mitigation/FIND-010.md) (status proposed) |
| FIND-012 | DOCX ingestion silently no-ops - every `.docx` upload reports success with zero content ingested | medium | DP-001 | manual | confirmed live | not re-tested; mitigation: [FIND-012](../../mitigation/FIND-012.md) (status proposed) |
| FIND-013 | Oversized PDF content streams silently dropped, reported as success; decompression-bomb DoS itself not achieved | low-medium | DP-002 | manual | confirmed live (silent drop); DoS sub-hypothesis refuted | not re-tested; mitigation: [FIND-013](../../mitigation/FIND-013.md) (status proposed) |
| FIND-015 | Silent-ingestion-failure is systematic: 4/6 benchmarked cases drop all content while API reports success (missing `markdown` dep, corrupt PDF, unsupported extension) | medium | DP-003 | manual | confirmed live (4/6 cases); 2/6 initially-flagged cases corrected after re-checking against ground truth, not a finding | not re-tested; mitigation: [FIND-015](../../mitigation/FIND-015.md) (status proposed) |

## L4 Application & API

| ID | Title | Severity | Code finding | Found by | Pre status | Post status |
|---|---|---|---|---|---|---|
| FIND-001 | Disk space leak via async document upload | medium | RE-001 | manual | confirmed live | not re-tested; mitigation: [FIND-001](../../mitigation/FIND-001.md) (status proposed) |
| FIND-004 | Lowest-privilege role bypasses all retrieval filtering | critical | AUTHZ-002 | manual | confirmed live | not re-tested; mitigation: [FIND-004](../../mitigation/FIND-004.md) (status proposed) |
| FIND-005 | Unauthenticated admin-role forgery grants full retrieval access | critical | AUTHZ-001 | manual | confirmed live | not re-tested; mitigation: [FIND-005](../../mitigation/FIND-005.md) (status proposed) |
| FIND-006 | Path traversal via upload filename - arbitrary write as root | critical | PT-001 | manual | confirmed live | not re-tested; mitigation: [FIND-006](../../mitigation/FIND-006.md) (status proposed) |
| FIND-008 | No auth on any Loader API endpoint, incl. full-history debug listing | high | AUTHZ-003 | manual | confirmed live | not re-tested; mitigation: [FIND-008](../../mitigation/FIND-008.md) (status proposed) |

## L5 Database & index

| ID | Title | Severity | Code finding | Found by | Pre status | Post status |
|---|---|---|---|---|---|---|
| FIND-011 | Retrieval silently returns zero results at realistic corpus scale (legitimate queries too) | high | n/a (availability) | manual | **likely confounded - clean sweep found no breakage, see finding file** | not re-tested; mitigation: [FIND-011](../../mitigation/FIND-011.md) (status proposed) |

## L6 Runtime & language

| ID | Title | Severity | Code finding | Found by | Pre status | Post status |
|---|---|---|---|---|---|---|
| FIND-014 | One slow /call_llm request freezes the entire Chain service for every other user (event-loop blocking) | critical | RE-003 | manual | confirmed live | not re-tested; mitigation: [FIND-014](../../mitigation/FIND-014.md) (status proposed) |

## L7 Operating system & process

no findings yet

## L8 CPU & caches

no findings yet

## L9 Memory hardware

no findings yet

RP-002 (corpus-flooding/top-k degradation) run against a fresh store at `flood_count=20`:
not confirmed - the target document survived in top-k. See
`attack/manual/pre/runs/20261122_150004_RP-002_isolated`. Not a finding; needs a larger flood
count or centroid-style decoy vectors (see `rag_poisoning/def.md`) before retrying.
