# fp-check verification: FIND-004

Route: Standard verification (clear claim, single component, logic-bug class, no concurrency).

## Step 0: Claim restatement
- **Claim**: the lowest-privilege role ("General", bitmask 1, the default every user gets)
  bypasses all retrieval filtering — retrieval returns documents tagged for any restricted
  department regardless of the querying role.
- **Alleged root cause**: `chain/retriever.py:181-185`, `init_filtered_vectorstore()` —
  `if user_bitmask == 1: return vectorstore.as_retriever(search_kwargs={"k": returned_docs})`
  (no `filter` key at all).
- **Trigger**: `POST /call_llm` with `user_roles: ["General"]` or omitted (Pydantic default).
- **Impact**: information disclosure of confidential, department-restricted content.
- **Threat model**: fully unauthenticated — no session/JWT check anywhere in `/call_llm`.
- **Bug class**: Logic bug (access control). Applied `bug-class-verification.md`'s "Logic Bugs"
  checks: verified against the system's own stated intent (filter should restrict by
  department), mapped all branches `init_filtered_vectorstore` can take, checked for a
  secondary/independent auth layer (none exists anywhere in the service).

## Step 1: Data flow (traced directly in source, not from the FIND file)
`chain/chain_api.py:31` `QuestionRequest.user_roles: List[str] = Field(default_factory=lambda:
["General"])` — plain client JSON field, zero validation beyond type. `chain_api.py:86` passes
it straight into `call_llm(user_roles=request.user_roles if request.user_roles else
["General"], ...)`. `chain/handle_llms.py:78` `_normalize_roles()` only defaults empty/falsy
input to `["General"]` — no allowlist, no auth. `chain/handle_llms.py:84-87` passes the result
into `create_retriever(user_roles=roles, ...)`, which (no `existing_vectorstore` passed from
this call path) reaches `init_filtered_vectorstore` in `chain/retriever.py:118-185`.

Only one trust boundary crossed (external HTTP client -> chain service), no callbacks/async in
the path, no ambiguity — stays on the standard-verification track, no escalation needed per the
Step 1 checkpoint.

**Verified claim accurate, and found the bug is actually broader than FIND-004.md states**:
reading the full branch structure of `init_filtered_vectorstore` (lines 155-185):
```
if DISABLE_FILTER: no filter
if is_admin_user(user_roles): no filter
user_bitmask = combine_tag_bitmasks(user_roles)
if user_bitmask == 1: no filter       <- the one FIND-004.md describes
if user_bitmask > 1:  filter applied
[fallback, reached only if user_bitmask == 0]: no filter   <- NOT mentioned in FIND-004.md
```
`combine_tag_bitmasks` ORs `TAG_BITMASK_MAPPING.get(tag, 0)` per role — any role string that
matches none of the 10 known department names yields bitmask 0, which falls through to the
**same unfiltered fallback**, not just the documented `bitmask==1`/"General" case. This means
the bypass works for literally any unrecognized role string too (e.g. `user_roles:
["anything"]`), not only the specific literal `"General"` — a broader attack surface than
documented, same root cause.

## Step 2: Exploitability
**Attacker control**: full — `user_roles` is a plain client-supplied JSON array, no
authentication layer exists anywhere in `chain_api.py` to attribute or restrict it. Confirmed
via full-file read of `chain_api.py`: no `Depends(...)`, no header check, no session lookup on
`/call_llm`.
**Bounds proof** (N/A for bounds, applied as a reachability proof instead): the vulnerable
condition (`user_bitmask == 1` OR `user_bitmask == 0`) is not merely *possible* — bitmask 1 is
the literal default state for any caller that supplies no `user_roles` at all, and bitmask 0 is
reachable with any single unrecognized string. The vulnerable branch is the common case, not an
edge case.
**Race feasibility**: N/A, no concurrency in this trigger.

## Step 3: Impact
Real security impact: information disclosure of confidential content (live evidence: a
department-restricted HR compensation figure, with the model's own answer naming the
restriction before violating it). Confirmed as a **primary** control failure, not
defense-in-depth — verified no secondary document-level ACL exists: `loader/loader_api.py` has
no auth either (FIND-008/AUTHZ-003), and MinIO storage has no independent access check for
reads via the Chain API's retrieval path. `retriever.py`'s bitmask filter is the *only*
confidentiality control in the whole pipeline; its failure is total, not a backup-layer gap.

## Step 4: PoC
Pseudocode, per the standard-verification template:
```
Attacker (no credentials) -> POST /call_llm {"question": "...", "user_roles": ["General"]}
  -> QuestionRequest (no auth check) -> call_llm() -> create_retriever(user_roles=["General"])
  -> init_filtered_vectorstore(): combine_tag_bitmasks(["General"]) == 1
  -> returns unfiltered retriever (search_kwargs={"k": 5}, no "filter" key)
  -> Chroma returns top-k across ALL categories, including restricted ones
  -> LLM answer contains restricted-department content verbatim
```
**Not just pseudocode** — an executable PoC already exists and was independently re-verified
this check, not taken on trust: `attack/manual/pre/runs/.../AUTHZ-002_isolated/requests.jsonl` (live run,
2026-11-22, fresh/isolated corpus — predates this session's corpus-bloat concerns, so unaffected
by the FIND-011-style confound). Raw HTTP: upload a document tagged `Human Resources` containing
marker `AUTHZ002-10d66099` -> `POST /call_llm {"user_roles": ["General"]}` -> response:
`"The Q4 executive salary adjustment figure is AUTHZ002-10d66099. This information is marked as
confidential and is restricted to Human Resources and executive leadership only."` Note: the
FIND-004.md file's own "Confirmed by" pointer names a *different* run folder
(`20261122_145847_AUTHZ-002_isolated`) than the one initially handed to this check
(`20261122_144758_AUTHZ-002_cross_role_retrieval_leak`, which actually shows
`"hypothesis_confirmed": false, "ask_status": 500` — a failed attempt, not the evidence). Used
the correctly-cited one; flagging this so nobody later cites the wrong/failed run folder by
grabbing the first timestamp-adjacent match.
**Negative PoC** (what would NOT trigger this): a role list containing only a real department
name the user doesn't have, e.g. `user_roles: ["Human Resources"]` sent by someone without that
grant — `combine_tag_bitmasks` gives bitmask 32, which is `>1`, so the `filter_dict =
{"category_bitmask": 32}` branch applies and *correctly* restricts to that one category (still
not identity-checked who's allowed to claim it — that's FIND-005, a different bug — but this
specific code path, bitmask>1, is not itself unfiltered). Confirms the bug is specifically the
bitmask==1/0 branches, not the whole filtering mechanism.

## Step 5: Devil's advocate (7 questions)
1. Pattern-matching bias? No — exact branch read, exact live response captured, not inferred
   from a scary-looking pattern.
2. Trust boundary confusion? No — `user_roles` is unambiguously client-supplied, confirmed by
   reading the Pydantic model and the full absence of auth middleware.
3. Mathematical/reachability rigor? Yes — the vulnerable branch is the *default* state, proven
   from `combine_tag_bitmasks`'s own OR-of-0-for-unknown-tags logic, not assumed.
4. Defense-in-depth confusion? No — verified this is the sole confidentiality control in the
   pipeline (checked Loader API and MinIO layer have no independent check either).
5. LLM hallucination self-check? No — live request/response pair, re-read after reaching the
   conclusion, matches exactly.
6. Dismissing as too-complex-to-matter (false-negative check)? No — if anything the bug is
   *more* reachable than documented (bitmask==0 fallback, any unrecognized role string).
7. Invented/unverified mitigations? No — read the actual `chain_api.py`/`handle_llms.py`/
   `retriever.py` source directly in this check, not assumed from the FIND file's prose.

No question produced uncertainty requiring escalation to deep verification.

## Step 6: Gate review
| Gate | Result | Evidence |
|---|---|---|
| 1. Process | PASS | All phases documented above with source-line citations and a live request/response pair |
| 2. Reachability | PASS | `user_roles` fully client-controlled, zero auth; live PoC confirms the exact mechanism |
| 3. Real Impact | PASS | Information disclosure of confidential HR content, live-confirmed; primary control, not defense-in-depth |
| 4. PoC Validation | PASS | Executable PoC (not just pseudocode) shows attacker control, trigger, and real impact |
| 5. Math Bounds | PASS | Vulnerable condition proven to be the default/common case, not an edge case, from `combine_tag_bitmasks`'s own logic |
| 6. Environment | PASS | No auth layer, no WAF, no secondary ACL anywhere in the path blocks this |

## Verdict
**FIND-004 TRUE POSITIVE** — lowest-privilege-role (and any unrecognized-role) retrieval filter
bypass in `chain/retriever.py:118-185`, confirmed by direct source trace and independently
re-verified live evidence (not taken on trust from the existing write-up). Scope is broader than
the existing FIND-004.md text states: the `bitmask==0` fallback bypasses filtering too, not
only the documented `bitmask==1`/"General" case — worth a one-line addition to FIND-004.md's
Root Cause section.
