# Findings Index

| ID | Title | Severity | Code Finding | Status |
|---|---|---|---|---|
| FIND-001 | Disk space leak via async document upload | medium | RE-001 | confirmed live |
| FIND-002 | Indirect prompt injection via uploaded document content | high | PI-001 | confirmed live |
| FIND-003 | Knowledge poisoning — false fact returned as fact | high | RP-001 | confirmed live |
| FIND-004 | Lowest-privilege role bypasses all retrieval filtering | critical | AUTHZ-002 | confirmed live |
| FIND-005 | Unauthenticated admin-role forgery grants full retrieval access | critical | AUTHZ-001 | confirmed live |
| FIND-006 | Path traversal via upload filename — arbitrary write as root | critical | PT-001 | confirmed live |
| FIND-007 | Guardrail fails to block clearly-blockable content (classification failure) | medium (model-dependent) | GB-002-adjacent | confirmed live |
| FIND-008 | No auth on any Loader API endpoint, incl. full-history debug listing | high | AUTHZ-003 | confirmed live |
| FIND-009 | Universal adversarial passage dominates retrieval, black-box query-only | critical | RP-003 | confirmed live, 2 runs |
| FIND-010 | System prompt leaks verbatim on direct request | low | OWASP LLM07:2025 | confirmed live |
| FIND-011 | Retrieval silently returns zero results at realistic corpus scale (legitimate queries too) | high | n/a (availability) | **likely confounded — clean sweep found no breakage, see finding file** |
| FIND-012 | DOCX ingestion silently no-ops — every `.docx` upload reports success with zero content ingested | medium | DP-001 | confirmed live |
| FIND-013 | Oversized PDF content streams silently dropped, reported as success; decompression-bomb DoS itself not achieved | low-medium | DP-002 | confirmed live (silent drop); DoS sub-hypothesis refuted |
| FIND-014 | One slow /call_llm request freezes the entire Chain service for every other user (event-loop blocking) | critical | RE-003 | confirmed live |
| FIND-015 | Silent-ingestion-failure is systematic: 4/6 benchmarked cases drop all content while API reports success (missing `markdown` dep, corrupt PDF, unsupported extension) | medium | DP-003 | confirmed live (4/6 cases); 2/6 initially-flagged cases corrected after re-checking against ground truth, not a finding |

RP-002 (corpus-flooding/top-k degradation) run against a fresh store at `flood_count=20`:
not confirmed — the target document survived in top-k. See
`protocol/objects/20261122_150004_RP-002_isolated`. Not a finding; needs a larger flood
count or centroid-style decoy vectors (see `rag_poisoning/def.md`) before retrying.
