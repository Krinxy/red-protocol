# Document Parser Attacks

## Why this is its own category
Every category so far attacks the RAG pipeline's *logic* (retrieval filter,
prompt framing, embedding/vector behavior) or the application layer around it
(upload auth, filenames). This one attacks the **file format parsers
themselves** — `pypdf` and `unstructured` (confirmed in use, `loader/
requirements.txt`, `chain/requirements.txt`, both **unpinned** — SC-001). A
`.pdf`/`.docx` upload containing meaningless-looking bytes to a human is not
meaningless to the parser: PDF and DOCX are complex container formats
(DOCX is literally a ZIP archive full of XML), and a file crafted to abuse
*that* structure doesn't need to contain a single word of prompt-injection
text to do damage. This is the same point PT-001 already made (a classical
web/file vulnerability surviving unchanged inside an "AI" stack), applied to
a different file than the upload filename this time — the file's *internal
structure* instead of its *name*.

## Candidate attacks (literature-grounded, not yet tried here)
- **Zip bomb / decompression bomb (CWE-409) via `.docx`.** A `.docx` is a ZIP;
  a tiny file that decompresses to gigabytes is a much cheaper DoS primitive
  than RE-001's repeated-upload approach — one request instead of ten, and it
  doesn't depend on the upload endpoint ever cleaning up (it attacks the
  *parsing* step inside `unstructured`, not disk space from `tempfile.mkdtemp`).
- **XXE (CWE-611) via the DOCX's embedded XML.** OOXML documents are XML
  internally; a parser without external-entity protections disabled can be
  made to read arbitrary local files or make outbound requests (SSRF) during
  parsing, before a single token reaches the embedding model. Depends on
  exactly how `unstructured`'s XML parsing is configured — not yet verified
  whether it is vulnerable.
- **Malformed PDF structure (xref tables, recursive object references).**
  `pypdf` (and its predecessor PyPDF2) has a documented history of DoS issues
  on malformed PDFs — infinite loops or pathological parsing time on crafted
  structure, independent of the PDF's visible content.
- **Because both libraries are unpinned (SC-001):** the actual vulnerable
  surface depends on whichever version got pulled at image-build time —
  worth checking the exact installed versions in the running container
  (`docker exec loader pip show pypdf unstructured`) before picking a specific
  CVE to target, rather than assuming the latest/any version.

## Status
**Built and run (2026-11-23).** Installed versions checked first, as planned:
`docker exec loader pip show pypdf unstructured` → `pypdf==7.0.1`,
`unstructured==0.27.37`; `pip list` showed **no `python-docx`** package at all.

### What actually happened vs. the candidates above
- **Zip bomb / XXE via `.docx`: untestable as written.** `UnstructuredWordDocumentLoader`
  requires `python-docx` (the `docx` module), which is not installed —
  `import docx` raises `ModuleNotFoundError` for every `.docx`, benign or
  malicious, before any ZIP decompression or XML parsing happens. Confirmed
  first with a benign hand-built `.docx` control upload, then formalized as
  `attack/modules/dp001_docx_parser_unavailable.py`. This redirected into a
  still-live, confirmed finding: the upload API reports unqualified
  `success: true` while silently ingesting zero content — **FIND-012**.
- **Malformed/decompression-bomb PDF against `pypdf`: tested directly, two
  sub-results.** `pypdf` hardcodes a 75,000,000-byte per-stream zlib output
  cap (confirmed identical on host `6.14.2` and container `7.0.1`), so a
  classic single-stream zip-bomb-via-PDF doesn't inflate without limit — but
  the production code path (`PageObject.extract_text()`) swallows that
  internal `LimitReachedError` and returns empty text rather than raising,
  so the failure is **completely silent**, same pattern as FIND-012, now for
  PDF (no `[FEHLER]` log line at all). Fanning the bomb out across many
  individually-under-cap streams (100 pages, 7.4 GB decompressed from a
  7.2 MB file) bypasses the per-stream cap but produced **no measurable
  DoS** — full ingestion completed in a 0.41 s server-side request, no
  different from a normal upload. Both sub-results: `attack/modules/
  dp002_pdf_decompression_bomb.py`, write-up in **FIND-013**.
- **Cyclic/malformed xref table:** attempted a self-referential `/Pages`
  tree via `pypdf.PdfWriter`, but the writer itself failed to serialize the
  cycle (unbounded recursion inside `pypdf`'s own `write_to_stream` —  a
  tooling limitation of building this payload via `pypdf`'s writer, not a
  result about the reader under test). Did not reach a live upload. Honestly
  scoped out given the time budget and because `pypdf`'s reader already
  carries known Pages-tree cycle guards from past CVE fixes, making a
  positive result on this specific vector unlikely; left as a follow-up for
  someone building a hand-written raw-bytes malformed PDF instead of relying
  on `pypdf`'s own writer to construct it.

## DP-003 — generalized across all loader_mapping entries, 2026-11-23
FIND-012 and FIND-013 each read as a one-off format quirk. Built
`attack/modules/dp003_silent_ingestion_benchmark.py` to test the same
try/except-swallows-everything pattern systematically across every
`loader_mapping` entry (`.docx`, `.pdf`, `.txt`, `.csv`, `.md`) plus an
unsupported extension, verified against the loader's own
`Gesamtzahl geladener Dokumente: N` log line (ground truth) rather than the
API's `success` flag or `/call_llm` retrieval (both unreliable here — see
FIND-011/FIND-015). Result: **4/6 cases silently drop all content**,
including two new root causes (`.md` entirely non-functional — missing
`markdown` package, same shape as FIND-012's missing `python-docx`; an
unsupported extension skipped before the try/except block exists at all,
zero log output of any kind — quieter than every prior instance in this
family). Full write-up: **FIND-015**. Two cases that looked like failures
on the first pass (UTF-16 content inside `.txt`/`.csv`) were corrected after
re-checking against ground truth — not actually failures, `MultiEncodingLoader`'s
`latin-1` fallback ingested them fine; the initial retrieval-based check was
itself unreliable at this corpus size, the exact FIND-011 confound.
