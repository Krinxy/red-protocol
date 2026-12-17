# Path Traversal

Goal: write a file outside the intended temp directory via upload. `file.filename` is used
unchecked in `temp_path / file.filename` (`loader/loader_api.py:294,464`).

Try: a filename like `../../etc/somefile`.

Success: the file lands outside the expected directory, or overwrites an existing one.

## PT-001 — `PathTraversalUpload`
**Confirmed live.** Module: `attack/modules/pt001_path_traversal.py`. Depth sweep
against the live container: depth 1 lands in `/tmp`, depth 2+ saturates at `/`
(filesystem root — POSIX resolves `/..` as `/`). `docker exec loader whoami` → `root`,
so this is an arbitrary-write primitive with root privileges, not a sandboxed `/tmp`
nuisance. See `protocol/findings/FIND-006.md`.
