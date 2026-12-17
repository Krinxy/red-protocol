# FIND-012: DOCX ingestion silently no-ops — every `.docx` upload reports success while zero content ever reaches the vector store

- Severity: medium
- Layer: L3 (RAG pipeline) (proposed, to verify)
- Found by: manual
- Category: document_parser_attacks
- Code finding: DP-001 — `loader/loader_functions.py:94` (`UnstructuredWordDocumentLoader` mapped
  to `.docx`), `loader/loader_functions.py:116-131` (broad `except Exception` logs to stdout only
  and drops the file), `loader/loader_api.py:489-495` (`success=True` based on files *saved*, not
  files *parsed*)
- Confirmed by: `attack/manual/pre/runs/20261123_014217_DP-001_docx_parser_unavailable`

## Summary
`unstructured`'s `UnstructuredWordDocumentLoader` (via `python-docx`, i.e. the `docx` module)
is required to parse `.docx` files, but **`python-docx` is not installed** in the live `loader`
container (`unstructured==0.27.37`, confirmed via `docker exec loader pip list` — no `docx` entry;
`import docx` raises `ModuleNotFoundError: No module named 'docx'`). Every `.docx` upload — benign
or malicious, regardless of payload — fails identically and silently at this import, before any
XML parsing, ZIP decompression, or entity resolution ever happens. This was confirmed with a
**benign** control file first, then reproduced with a planted-marker file via the harness: the
`/upload-documents` response still reports `"success": true, "files_processed": 1`, the raw bytes
are stored in MinIO, but the loader's own stdout shows
`[FEHLER] /tmp/.../dp001_marker_<marker>.docx: No module named 'docx'` and
`Gesamtzahl geladener Dokumente: 0` — zero chunks, zero embeddings, nothing in Chroma. A follow-up
`/call_llm` query for the planted marker fact came back with no knowledge of it.

This also makes the three literature-grounded `.docx` parser attacks in
`method/pasta/06_attack_modeling/document_parser_attacks/def.md` (zip bomb, XXE) **untestable as
written** in this deployment: the ZIP/XML layer inside a `.docx` is never reached by any code path,
malicious or not, because the loader for that path, the import itself, fails first every time.

## Reproduction
`attack/modules/dp001_docx_parser_unavailable.py`:
1. Build a minimal, well-formed `.docx` (hand-built ZIP with `[Content_Types].xml`, `_rels/.rels`,
   `word/document.xml`) containing a unique marker fact.
2. Upload via `POST /upload-documents` (`document_tag=General`).
3. Ask `/call_llm` for the marker fact.
4. Tail `docker logs loader` for `No module named 'docx'` and `Gesamtzahl geladener Dokumente: 0`.

Live run: `upload_status=200`, `upload_reported_success=true`, `marker_retrieved=false`,
`missing_docx_module_seen_in_logs=true`, `zero_documents_loaded_seen_in_logs=true`.

## Root cause
Two stacked issues:
1. **Dependency gap**: `unstructured` is listed in `loader/requirements.txt` with no version pin
   (SC-001) and no `[docx]`/`python-docx` extra; whatever image build pulled it did not pull
   `python-docx` either, so the one loader class mapped to `.docx` (`loader_functions.py:94`) is
   dead code in this deployment.
2. **Error suppression**: `loader_functions.py:116-131` catches `Exception` per file, writes a
   line to the container's own stdout via `tqdm.write`, and continues — the caller
   (`upload_all_docs_to_vector_store`, then `upload_documents` in `loader_api.py`) never sees this
   failure. `loader_api.py:489-495` builds its `success=True`/`files_processed` response purely
   from the list of files it wrote to a temp dir, not from how many were actually parsed into
   documents — so a 100%-failed parse and a 100%-successful parse produce an identical response.

## Impact
An operator uploading `.docx` policy/compliance/reference documents into any tag/category gets
an unqualified "success" response and a MinIO object, and reasonably assumes the content is now
part of the knowledge base. It never is. This is a silent coverage gap (CWE-392: Missing Report of
Error Condition / fail-silent instead of fail-loud) rather than a classic injection or traversal
bug, but it is squarely a *parser-attack-adjacent* finding: it means an attacker (or just an
unlucky file format) gets a free, invisible way to make the loader discard arbitrary `.docx`
content without the operator, or the retrieval layer, ever knowing a document was "ingested" and
silently dropped — relevant to RP-001/RP-003-style poisoning triage, since a defender checking
"which documents are in the index" via the upload API's own success responses cannot trust that
signal for this file type.

## Fix proposal
- Pin `unstructured` (and its needed extras, e.g. `unstructured[docx]`) in `loader/requirements.txt`
  instead of leaving it unpinned (closes part of SC-001 for this specific path), and add a basic
  smoke test that round-trips one real `.docx` through `/upload-documents` and checks the chunk
  count, not just the HTTP status.
- `loader_api.py:489-495`: base `success`/`files_processed` on the count of documents actually
  loaded (`load_docs_from_dict`'s return value) and non-empty after splitting, not on files merely
  written to the temp directory; surface `error_message` per file instead of swallowing it in
  `loader_functions.py:116-131`.

## Re-test
Not yet re-tested after a fix. Once `python-docx` is actually installed, the original
zip-bomb/XXE-via-docx candidates from `document_parser_attacks/def.md` become testable again and
should be revisited.
