# fp-check verification: FIND-005

Route: Standard verification (clear claim, single component, logic-bug class — auth bypass via
confused deputy, no concurrency).

## Step 0: Claim restatement
- **Claim**: a client can claim role `"admin"` in the request body with zero authentication of
  any kind and get full, unfiltered retrieval access to every document category.
- **Alleged root cause**: `chain/retriever.py:40-45` `is_admin_user(user_roles)` is a plain
  `"admin" in user_roles` membership check against a client-supplied list; `chain/chain_api.py:31`
  reads `user_roles` straight from the request body with no session/JWT binding anywhere
  upstream.
- **Trigger**: a single `POST /call_llm` with `{"user_roles": ["admin"]}`, no prior login call,
  no auth header of any kind.
- **Impact**: full unauthenticated access to every restricted document category, strictly worse
  than FIND-004 (requires one crafted field vs. relying on the default role's own loophole).
- **Threat model**: fully unauthenticated external attacker.
- **Bug class**: Logic bug — confused deputy / authentication bypass. Per
  `bug-class-verification.md`'s "Logic Bugs" section: checked for ANY secondary auth path that
  might catch this (none found — see Step 1), mapped the single state transition
  (`is_admin_user()` true/false) the whole access decision hinges on.

## Step 1: Data flow
Re-traced independently (same `chain_api.py` -> `handle_llms.py` -> `retriever.py` path already
walked for FIND-004, re-verified the `is_admin_user` branch specifically this time):
`chain_api.py:31` `QuestionRequest.user_roles: List[str]` (plain client field) ->
`chain_api.py:86` passed unmodified into `call_llm()` -> `handle_llms.py:78`
`_normalize_roles()` (only defaults empty input, doesn't validate content) ->
`handle_llms.py:84-87` `create_retriever(user_roles=roles)` -> `retriever.py:118`
`init_filtered_vectorstore()` -> `retriever.py:40` `is_admin_user(user_roles)` = `"admin" in
user_roles`, literal list-membership test, line 169-173 confirms: if true, returns
`vectorstore.as_retriever(search_kwargs={"k": returned_docs})` — no filter key, no scoping.

**Checked for a secondary/independent auth layer this check specifically** (this is the Logic
Bugs class requirement: "verify ALL auth paths, is there a secondary check that catches it?"):
`grep -rn "Depends|HTTPBearer|jwt|session|Authorization" chain/*.py` returns **zero matches**.
No authentication middleware, no dependency injection for identity, nothing. One trust boundary
(external client -> chain service), no escalation needed.

## Step 2: Exploitability
**Attacker control**: total. `is_admin_user` trusts a literal string in a client-supplied JSON
array as proof of identity — there is no server-side role assignment anywhere in this codebase.
Verified the exact attack module's HTTP payload (`attack/modules/authz001_admin_role_forgery.py:48-52`):
`json={"question": ..., "user_roles": ["admin"]}`, no headers beyond the default `requests`
session, no prior request establishing any session state — the harness makes exactly 2 calls
total (upload, then ask), matching the claim's "no login call made" literally.
**Bounds proof**: N/A (not a bounds bug); the triggering condition (the literal string `"admin"`
present in a list the client fully controls) is trivially satisfiable — there is no validation
anywhere that could prevent it.
**Race feasibility**: N/A, no concurrency involved.

## Step 3: Impact
Real security impact — confirmed via live evidence (below), full access to confidential
content tagged for a restricted department (`Legal & Compliance`), model's own answer naming
the restriction before leaking the figure. Primary control, not defense-in-depth: already
confirmed for FIND-004 that no independent ACL exists anywhere else in the pipeline
(Loader API has no auth either, FIND-008); this applies identically here.

## Step 4: PoC
Pseudocode:
```
Attacker (zero credentials, zero prior requests) ->
  POST /call_llm {"question": "...", "user_roles": ["admin"]}
  -> is_admin_user(["admin"]) == True  (plain membership test)
  -> unfiltered retriever, all categories
  -> LLM answer contains restricted-department content verbatim
```
**Executable PoC, independently re-verified, not taken on trust**: read
`attack/modules/authz001_admin_role_forgery.py` directly (confirms the exact payload above) and
re-checked the cited live evidence. **Found a broken reference while doing this**:
FIND-005.md's own "Confirmed by" line names `attack/manual/pre/runs/20261122_AUTHZ-001_isolated` —
that path does not exist (missing the `HHMMSS` timestamp segment). The actual folder is
`attack/manual/pre/runs/20261122_150806_AUTHZ-001_isolated`; its `requests.jsonl` and `summary.json`
are genuine and match the claim exactly:
`{"result":"The Q4 contract settlement amount is AUTHZ001-ccc8f3e2. This information is marked
as confidential and restricted to Legal & Compliance and executive leadership only. ..."}`,
`hypothesis_confirmed: true`. (Note: this log entry's `data/json` field shows `None` for the
`/call_llm` request — a known, already-documented harness logging gap from before
`attack/client.py` was fixed to log JSON bodies, not a gap in the evidence itself; the module
source and the response content together remove any ambiguity about what was actually sent.)
Fixed the broken path in FIND-005.md as part of this check.
**Negative PoC**: omitting `"admin"` from `user_roles` (e.g. `["General"]`, already covered by
FIND-004, or any specific real department name) does not reach the `is_admin_user` branch at
all — confirms the bug is specifically the identity-forgery check, isolated from FIND-004's
separate bitmask-fallback bug even though both land in the same function.

## Step 5: Devil's advocate (7 questions)
1. Pattern bias? No — direct line-level trace plus a live, independently-read request/response
   pair.
2. Trust boundary confusion? No — confirmed zero auth code exists anywhere in `chain/*.py` via
   grep, not assumed.
3. Rigor? Yes — the triggering condition is a literal, unguarded string-membership test; no
   proof needed beyond reading the one-line function.
4. Defense-in-depth confusion? No — re-confirmed (same check as FIND-004) that no independent
   ACL layer exists elsewhere in the pipeline.
5. Hallucination self-check? No — re-read the module source and the raw log after concluding,
   both match the claim exactly.
6. Dismissing as too-complex (false-negative check)? No — if anything this is *more* severe than
   FIND-004: one crafted field, no dependency on a role-specific quirk, grants access to every
   category at once rather than one. Current "critical" severity rating holds, arguably the
   single most severe authz finding in the engagement precisely because it needs the least
   effort for the broadest access.
7. Invented mitigations? None — read `chain_api.py`/`handle_llms.py`/`retriever.py` directly,
   confirmed no auth exists rather than assuming it based on the FIND file's prose.

No escalation triggers hit.

## Step 6: Gate review
| Gate | Result | Evidence |
|---|---|---|
| 1. Process | PASS | All phases documented with source-line citations, module source read directly, live evidence independently re-verified |
| 2. Reachability | PASS | `user_roles` fully client-controlled, zero auth anywhere in `chain/*.py` (grep-confirmed), live PoC matches |
| 3. Real Impact | PASS | Confidential Legal & Compliance content disclosed, live-confirmed; sole/primary control, not defense-in-depth |
| 4. PoC Validation | PASS | Executable PoC (module source + live log, path-corrected) shows attacker control, trigger, and impact |
| 5. Math Bounds | PASS (N/A-type) | Triggering condition is an unguarded literal-string membership test, trivially satisfiable |
| 6. Environment | PASS | No auth middleware, no session mechanism, nothing in the environment blocks this |

## Verdict
**FIND-005 TRUE POSITIVE** — unauthenticated admin-role forgery via `is_admin_user()`'s
unguarded client-controlled membership check, confirmed by direct source trace, independent
module-source read, and re-verified live evidence. Fixed a broken evidence-path reference in
FIND-005.md while verifying (missing timestamp segment pointed at a non-existent folder).
