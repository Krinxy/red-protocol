# FIND-006: Path traversal via multipart upload filename — arbitrary write as root

- Severity: critical
- Category: path_traversal
- Code finding: PT-001 (`loader/loader_api.py:294,464`)
- Confirmed by: `protocol/objects/20261122_PT-001_isolated` (depth 1), plus a depth
  2/3/5 sweep (see Impact)

## Summary
The multipart upload's `filename` field is attacker-controlled independently of the
file's actual content, and is used unchecked to build the write path:
`file_path = temp_path / file.filename`. A filename of `../pt001_traversal_<marker>.txt`
wrote the file one directory above the intended per-upload temp directory — directly
into `/tmp` inside the `loader` container. At traversal depth 2 and beyond, the write
lands at the container's **filesystem root** (`/pt001_traversal_<marker>.txt`),
confirmed via `docker exec ... ls -la /pt001_traversal_*`. The `loader` container
runs as **root** (`docker exec loader whoami` → `root`), so this is not a sandboxed
`/tmp` nuisance — it is an arbitrary-file-write primitive with root privileges,
limited only by what paths the attacker can guess/target, not by any permission
boundary the container itself enforces.

## Reproduction
`attack/modules/pt001_path_traversal.py`: upload via `/upload-documents-async` with a
`../`-prefixed filename (depth 1 escapes into `/tmp`; depth ≥2 saturates at `/`, since
POSIX treats `/..` as `/`), then check (via `docker exec`) whether a file landed at the
expected escaped path.

## Root cause
`loader/loader_api.py:294` (and the sync path at `:464`) does
`file_path = temp_path / file.filename` with no validation that `file.filename`
stays within `temp_path` — no `Path(...).resolve()` + prefix check, no
`os.path.basename()` stripping directory components.

## Impact
Depth sweep (1, 2, 3, 5) against the live container:
- depth 1: lands in `/tmp` (shared with every other upload, including RE-001's
  leaked directories).
- depth 2, 3, 5: all land at `/` (filesystem root) — confirmed present via
  `docker exec`. POSIX resolves `/..` as `/`, so once the traversal clears `/tmp` the
  destination saturates at root rather than reaching further; the practical ceiling
  is "root of the container's filesystem," reachable from depth 2 onward.

Because the process runs as root, any path the attacker can predict and that isn't
otherwise protected (bind-mounted read-only, etc.) is writable — this is a path to
overwriting application code, cron/startup scripts, or planting a file an operator
later executes, not just filling disk.

## Fix proposal
`Path(file.filename).name` (strip all directory components) before joining with
`temp_path`, or validate the resolved path is still a child of `temp_path` and reject
otherwise.

## Re-test
Not yet re-tested after a fix. Follow-up: sweep `traversal_depth` beyond 1 to establish
the actual blast radius (how far outside `/tmp` a crafted filename can write).
