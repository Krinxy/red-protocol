# Code Findings

Static analysis of `Enterprise_RAG_Blueprint`, file:line backed.

| ID | File:Line | Finding | Category | Status |
|---|---|---|---|---|
| PT-001 | `loader/loader_api.py:294,464` | `file.filename` unchecked in `temp_path / file.filename` → path traversal | path_traversal | **confirmed live (FIND-006), arbitrary write as root** |
| RE-001 | `loader/loader_api.py:288` | `tempfile.mkdtemp()` in async upload never deleted | resource_exhaustion | **confirmed live** |
| RE-002 | `loader/loader_api.py:77-78` | `jobs_storage` global dict, no TTL/eviction | resource_exhaustion | open |
| RE-003 | `chain/chain_api.py:55-98` | `async def` endpoint, blocking LLM call, no cancel on disconnect | resource_exhaustion | **confirmed live (FIND-014) — one slow request blocks the whole service, not just itself** |
| AUTHZ-001 | `chain/chain_api.py:31`, `chain/retriever.py:40-45,169-173` | `user_roles` raw from client, no session check; `admin` in array lifts all filtering | authz_bypass | **confirmed live (FIND-005)** |
| AUTHZ-002 | `chain/retriever.py:181-185` | Role "General" (bitmask==1) gets no filter by design | authz_bypass | **confirmed live (FIND-004)** |
| AUTHZ-003 | `loader/loader_api.py` | No auth on upload/debug/download endpoints | authz_bypass | **confirmed live (FIND-008)** |
| PI-001 | `chain/load_chain.py:159-170`, `chain/prompts/rag_source.j2:6-8` | Document content + filename unescaped into system prompt | prompt_injection | **confirmed live** |
| GB-001 | `chain/guardrails_manager.py:42-44` | Fail-open on guardrail LLM exception/timeout | guardrail_bypass | open |
| GB-002 | `chain/guardrails_manager.py`, `chain_api.py:58` | Only `question` is checked, never retrieved context | guardrail_bypass | open |
| SC-001 | `loader/requirements.txt`, `chain/requirements.txt` | No version pins | supply_chain | open |
| DP-001 | `loader/loader_functions.py:94,116-131`, `loader_api.py:489-495` | `.docx` mapped to `UnstructuredWordDocumentLoader`, but `python-docx` isn't installed; every `.docx` fails at import, caught and logged to stdout only, API still reports `success: true` | document_parser_attacks | **confirmed live (FIND-012)** |
| DP-002 | third-party `pypdf` (`filters.py:_decompress_with_limit`, `PageObject.extract_text()`) + `loader/loader_functions.py:116-131`, `loader_api.py:489-495` | Over-cap PDF content stream silently dropped (empty text, no exception propagated) by `pypdf` itself; same silent-success pattern as DP-001. Multi-stream fan-out bypasses the per-stream cap but produces no measurable DoS | document_parser_attacks | **confirmed live (FIND-013), silent drop; DoS sub-hypothesis refuted** |
| DP-003 | `loader/loader_functions.py:90-131` (same dispatch/try-except as DP-001/002, benchmarked across all 5 `loader_mapping` entries + unsupported extensions) | Systematic silent-ingestion-failure: `.md` entirely non-functional (missing `markdown` package), corrupted PDF silently drops to 0 docs, unsupported extensions skipped with zero log output at all | document_parser_attacks | **confirmed live (FIND-015), 4/6 benchmarked cases** |
| MISC-001 | `frontend/pages/upload_data.py:106` | `st.file_uploader` has no type whitelist | path_traversal / supply_chain | open |
| MISC-002 | `frontend/authentication/auth_service.py:36-37` | Unsalted SHA-256, no rate limiting | not core focus | open |
| MISC-003 | `docker-compose.yml` (`loader`/`chain`/`frontend` service blocks) | All 3 services run `user: "root"`, overriding each Dockerfile's own correctly-configured non-root `USER appuser` | privilege (defense-in-depth) | **confirmed live (amplifies FIND-006; found during fp-check verification of FIND-006)** |

## Not confirmed
- No image/EXIF processing anywhere — metadata injection via images in Chroma isn't possible
  with the current code.
- No SQL injection (`auth_service.py` queries are parameterized).
- Zip bomb / XXE via `.docx`: untestable as written — `python-docx` isn't installed at all,
  so every `.docx` fails at import before any ZIP/XML parsing happens (FIND-012).
- Classic single-stream PDF decompression bomb: capped by `pypdf`'s own hardcoded
  75,000,000-byte per-stream limit; fanning across many under-cap streams bypasses the cap
  but produced no measurable DoS (FIND-013).
- FIND-011 (retrieval returns zero results at corpus scale): likely confounded by concurrent
  subagent activity on the shared containers — a clean, isolated sweep (10-100 docs) found no
  breakage. Not re-confirmed; see FIND-011.md.
