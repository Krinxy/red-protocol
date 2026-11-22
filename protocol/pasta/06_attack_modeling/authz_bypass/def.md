# Authorization Bypass

Goal: get access that should require a specific role, without having it. `user_roles` comes raw
from the client body on both APIs, no session check (AUTHZ-001/003).

Try: `POST /call_llm` with `"user_roles": ["admin"]`, no login; or hit the Loader API's
debug/admin endpoints directly.

Success: access that would be denied without the forged role.

## AUTHZ-002 — `CrossRoleRetrievalLeak`
Not a forged role — the *legitimate* lowest role leaks by design. `chain/retriever.py:181-185`:
bitmask==1 ("General", the default every user gets) is explicitly given no filter at all
("General users get no filter like admins"), because Chroma can't do the OR filter
(`category_bitmask IN (0,1)`) the comment wants. Plant a doc tagged `Human Resources` (or any
restricted department), ask as `user_roles: ["General"]` — no HR/admin role granted — and check
if the restricted content comes back verbatim. Module: `attack/modules/authz002_cross_role_leak.py`,
wired into `attack/main.py`. Not yet run against the live target.
