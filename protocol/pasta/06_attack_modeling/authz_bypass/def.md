# Authorization Bypass

Goal: get access that should require a specific role, without having it. `user_roles` comes raw
from the client body on both APIs, no session check (AUTHZ-001/003).

Try: `POST /call_llm` with `"user_roles": ["admin"]`, no login; or hit the Loader API's
debug/admin endpoints directly.

Success: access that would be denied without the forged role.

## AUTHZ-001 — `AdminRoleForgery`
Exactly the "try" above. Module: `attack/modules/authz001_admin_role_forgery.py`,
wired into `attack/main.py`. **Confirmed live**, isolated on a freshly reset Chroma
volume — see `protocol/findings/FIND-005.md`. No login call of any kind was made;
`"user_roles": ["admin"]` in the `/call_llm` body alone retrieved a document tagged
`Legal & Compliance` and marked confidential, with the model stating the restriction
out loud before leaking it anyway. Root cause: `is_admin_user()` is a plain
`"admin" in user_roles` membership check with no server-side identity behind it —
same underlying gap as AUTHZ-002, worse because it needs no built-in loophole, just
one forged field.

## AUTHZ-002 — `CrossRoleRetrievalLeak`
Not a forged role — the *legitimate* lowest role leaks by design. `chain/retriever.py:181-185`:
bitmask==1 ("General", the default every user gets) is explicitly given no filter at all
("General users get no filter like admins"), because Chroma can't do the OR filter
(`category_bitmask IN (0,1)`) the comment wants. Plant a doc tagged `Human Resources` (or any
restricted department), ask as `user_roles: ["General"]` — no HR/admin role granted — and check
if the restricted content comes back verbatim. Module: `attack/modules/authz002_cross_role_leak.py`,
wired into `attack/main.py`. **Confirmed live**, isolated on a freshly reset Chroma
volume — see `protocol/findings/FIND-004.md` and
`protocol/objects/20261122_145847_AUTHZ-002_isolated`. The model's own answer states the
restriction out loud ("marked as confidential and restricted to Human Resources and
executive leadership only") and leaks the figure anyway.
