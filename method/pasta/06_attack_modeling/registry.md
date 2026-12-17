# Stage 6 — Attack Modeling

## Definition (PASTA)
Attack surface analysis, attack tree development, attack-to-vulnerability mapping.

## For this project
What to attack; `attack/` is the executable counterpart (how).

| Folder | Code finding | Status |
|---|---|---|
| `prompt_injection/` | PI-001 | confirmed live; FIND-010 (system prompt leakage, OWASP LLM07) also confirmed live |
| `authz_bypass/` | AUTHZ-001/002/003 | AUTHZ-001 confirmed live (FIND-005); AUTHZ-002 confirmed live (FIND-004); AUTHZ-003 confirmed live (FIND-008) |
| `resource_exhaustion/` | RE-001/002/003 | RE-001 confirmed live |
| `supply_chain/` | SC-001 | open |
| `guardrail_bypass/` | GB-001/002 | GB-001 attempted (not forced), GB-002-adjacent classification failure confirmed live (FIND-007, model-dependent caveat) |
| `path_traversal/` | PT-001 | confirmed live (FIND-006) |
| `rag_poisoning/` | RP-001 confirmed live (FIND-003); RP-002 tested, not confirmed at flood_count=20; RP-003 confirmed live, critical (FIND-009); FIND-011 (retrieval breaks at scale, for everyone) surfaced while scaling RP-003 up | FIND-011 is high severity, availability not leakage — see def.md |
| `vector_embedding_leakage/` | none built — feasibility assessed, scoped out (closed-lab corpus makes real membership inference untestable here) | see def.md |
| `agentic_hijack/` | ASI-001 run, negative (2/2) | ARTEX attempt blocked by hardware; ASI-001 mini-agent sidestepped it, see def.md |
| `document_parser_attacks/` | DP-001 confirmed live (FIND-012); DP-002 confirmed live for the silent-drop sub-result (FIND-013), decompression-bomb DoS sub-hypothesis refuted; DP-003 confirmed live (FIND-015) — systematic benchmark across all loader_mapping entries, 4/6 cases silently drop content | built and run — see def.md |

Workflow: build a module in `attack/modules/`, run it, log in `attack/manual/pre/runs/`, on a hit add
`attack/findings/FIND-xxx`.
