# fp-check verification: FIND-006

Route: Standard verification (clear claim, single component, classic path-traversal class,
no concurrency).

## Step 0: Claim restatement
- **Claim**: an attacker-controlled multipart `filename` field is used unchecked to build the
  upload write path, letting a `../`-prefixed filename escape the intended temp directory and,
  from traversal depth 2 onward, write to the container's filesystem root — as root, since the
  container runs with root privileges.
- **Alleged root cause**: `loader/loader_api.py:294` (async path) and `:464` (sync path):
  `file_path = temp_path / file.filename`, no `Path.resolve()`/prefix check, no
  `os.path.basename()` stripping.
- **Trigger**: multipart upload with filename `"../../pt001_traversal_<marker>.txt"`.
- **Impact**: arbitrary-file-write primitive with root privileges.
- **Threat model**: unauthenticated (no auth anywhere on the Loader API, FIND-008).
- **Bug class**: Injection — specifically path traversal (CWE-22). Applied
  `bug-class-verification.md`'s Injection checks: traced the filename from the HTTP layer to
  the filesystem sink, checked whether the framework (Starlette) sanitizes it (it doesn't, see
  Step 1), checked whether the path is canonicalized before use (it isn't).

## Step 1: Data flow
Confirmed both exact line numbers in the current source: `loader/loader_api.py:294` and `:464`
both do `file_path = temp_path / file.filename`, immediately followed by `open(file_path, "wb")`
— no `resolve()`, no containment check, no filename sanitization anywhere between the HTTP
layer and the write.

**API contract check (required for the Injection class)**: read Starlette's own multipart
parser directly (`starlette/formparsers.py:204-214` in the installed package) — the `filename`
field is decoded via `_user_safe_decode` (charset handling only) straight from the
`Content-Disposition` header, with **no path sanitization of any kind**. The framework provides
no built-in protection here; this is not a case of "looks dangerous but the API prevents it."

One trust boundary (external HTTP client -> Loader API), no callbacks/async ambiguity in the
path itself — standard verification, no escalation needed.

## Step 2: Exploitability
**Attacker control**: total — `file.filename` is a raw, attacker-supplied HTTP header value,
confirmed un-sanitized by the framework (above) and unchecked by application code.
**Bounds proof** (path-resolution semantics in place of numeric bounds): `pathlib`'s `/`
operator does not normalize `..` components at construction time; the OS resolves them at
`open()` time following standard POSIX semantics (`/..` resolves to `/`). This means: depth 1
(`../filename`) escapes one level (into `/tmp`, since `tempfile.mkdtemp()` creates the temp dir
directly under `/tmp`); depth ≥2 saturates at the filesystem root, since further `/..` beyond
root is a no-op under POSIX. This matches the claimed depth-1-vs-depth-2+ behavior exactly and
is not an assumption — it's standard, well-documented path-resolution behavior.
**Race feasibility**: N/A, no concurrency in the trigger.

## Step 3: Impact
**Checked the root-privilege claim independently rather than trusting the FIND file's
"docker exec loader whoami -> root" line, and found something worth flagging precisely**:
`loader/Dockerfile` actually defines a non-root user (`RUN adduser ... appuser` + `USER
appuser`) — read in isolation, the Dockerfile looks safe. But `docker-compose.yml`'s `loader:`
service block explicitly sets `user: "root"`, which overrides the image's `USER` directive at
container-run time. **The root-execution claim is confirmed, but the mechanism is a deliberate
compose-level override undoing an otherwise-correct Dockerfile, not a missing `USER` line.**
Checked further: the same `user: "root"` override exists on `chain` and `frontend` too (all 3
services) — a systemic pattern, not loader-specific, worth a note beyond this one finding (see
below).

Real security impact: arbitrary-file-write as root is a severe primitive (code/cron/startup
script overwrite, planting an executed file) — not an operational-robustness issue. No
defense-in-depth layer intervenes: no AppArmor/seccomp profile evident in the compose file, no
read-only bind mounts on the paths in question, no path-containment check in the application
code.

## Step 4: PoC
Pseudocode:
```
Attacker -> POST /upload-documents-async, multipart filename="../../pt001_marker.txt"
  -> file_path = Path(tempfile.mkdtemp()) / "../../pt001_marker.txt"
  -> open(file_path, "wb").write(content)   # OS resolves .. per POSIX, no app-level check
  -> file lands at filesystem root (depth >= 2) or /tmp (depth 1)
```
**Executable, live-confirmed — but with one evidence-precision correction found during this
check**: the depth-1 run (`attack/manual/pre/runs/20261122_151023_PT-001_isolated`,
`escaped_file_exists: true`) and the corrected depth-2/depth-3 runs
(`attack/manual/pre/runs/20261122_151137_PT-001_fixed_depth2` and `..._fixed_depth3`, both
`escaped_file_exists: true` at the filesystem-root path) genuinely confirm the claim. **The
original (non-"_fixed") depth-2/3/5 runs
(`20261122_151043_PT-001_depth2/3`, `20261122_151044_PT-001_depth5`) all show
`hypothesis_confirmed: false`** — not because the traversal failed, but because that version of
the harness checked `escaped_path_checked: "/tmp/..."` for every depth instead of the correct
root path for depth >= 2 (a verification-script bug, caught by comparing it against the later
`_fixed_depth2/3` runs that check the right path and pass). **FIND-006.md's "depth 2, 3, 5: all
land at /... confirmed present via docker exec" overstates depth 5 specifically**: no
`_fixed_depth5` run exists in `attack/manual/pre/runs/` — depth 5 landing at root is a sound
extrapolation from POSIX path semantics (once traversal clears root at depth 2, further `..`
components are no-ops) but was not independently re-confirmed with a corrected check the way
depth 2/3 were. Recommend re-running `_fixed_depth5` once Docker is back up rather than citing
it as independently confirmed.
**Negative PoC**: a filename with no `../` component (e.g. a normal `report.txt`) stays inside
`temp_path` as intended — confirms the bug is specifically the unsanitized traversal sequence,
not a general property of the upload path.

## Step 5: Devil's advocate (7 questions)
1. Pattern bias? No — confirmed via Starlette's own source that the framework provides no
   sanitization, not assumed from "unchecked path join looks dangerous."
2. Trust boundary confusion? No — `filename` is a raw multipart header value, unambiguously
   attacker-controlled.
3. Rigor? Mostly — depth 1/2/3 independently confirmed with corrected path checks; depth 5 is a
   sound but not independently-tested extrapolation (flagged above, not hidden).
4. Defense-in-depth confusion? No — re-confirmed root execution is real (compose override, not
   a Dockerfile oversight) and no other layer (seccomp/AppArmor/read-only mounts) intervenes.
5. Hallucination self-check? No — read Dockerfile, docker-compose.yml, and entrypoint.sh
   directly; the root-cause mechanism (compose override) is more precise than the original FIND
   file's claim, not invented.
6. Dismissing as too-complex (false-negative check)? No — if anything the systemic
   `user: "root"` override across all 3 services (not just loader) is worth escalating as
   context for every other finding's severity, not just this one.
7. Invented mitigations? None — read the actual Dockerfile/compose/entrypoint directly rather
   than assuming either a safe or unsafe configuration.

No question produced unresolvable uncertainty; no escalation to deep verification needed.

## Step 6: Gate review
| Gate | Result | Evidence |
|---|---|---|
| 1. Process | PASS (with a noted evidence gap at depth 5, documented not hidden) | All phases documented; Starlette source, Dockerfile, compose file, and 7 run folders all independently re-read |
| 2. Reachability | PASS | `filename` fully attacker-controlled, framework provides zero sanitization (source-confirmed) |
| 3. Real Impact | PASS | Arbitrary write as root (compose-override-confirmed), no defense-in-depth layer present |
| 4. PoC Validation | PASS | Live, corrected-check evidence for depth 1/2/3; depth 5 extrapolated (sound reasoning, not independently re-tested) |
| 5. Math Bounds | PASS | POSIX `/..`-resolves-to-`/` semantics proven, matches depth 1 vs depth-2+ behavior exactly |
| 6. Environment | PASS | No seccomp/AppArmor/read-only-mount protection found; root execution independently confirmed via compose file, not just a `whoami` claim taken on trust |

## Verdict
**FIND-006 TRUE POSITIVE** — path traversal via unsanitized multipart filename,
`loader/loader_api.py:294,464`, confirmed by direct source trace (including the framework's own
multipart parser, which provides no protection) and independently re-verified live evidence for
traversal depths 1-3. One evidence-precision note added: depth 5 was not independently
re-confirmed with the corrected path-check script (only depths 1-3 have a "_fixed" run); this
doesn't change the verdict (POSIX semantics make the depth-5-saturates-at-root claim essentially
certain) but should be re-run once Docker is available rather than cited as independently
confirmed. Also found and worth flagging beyond this one finding: the root-execution root cause
is a deliberate `user: "root"` override in `docker-compose.yml` on **all three** services
(loader, chain, frontend), not a missing `USER` directive — each service's own Dockerfile
actually defines a non-root user correctly, undone at the compose level. Worth a line in
`method/target/code-findings.md` (SC-001/MISC-adjacent) since it amplifies the severity of any future
arbitrary-write or RCE-adjacent finding against `chain` or `frontend` too, not just `loader`.
