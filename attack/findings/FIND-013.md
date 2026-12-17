# FIND-013: Oversized PDF content streams are silently dropped with zero error signal, reported as upload success — but the same silent path produces no exploitable decompression-bomb DoS

- Severity: low-medium (silent-failure confirmed; the originally-hypothesized DoS was not achieved)
- Layer: L3 (RAG pipeline) (proposed, to verify)
- Found by: manual
- Category: document_parser_attacks
- Code finding: DP-002 — third-party `pypdf` (`pypdf/filters.py:_decompress_with_limit`,
  `PageObject.extract_text()`) swallows its own decompression-limit error internally; compounded
  by `loader/loader_functions.py:116-131` and `loader_api.py:489-495` (same pattern as FIND-012)
- Confirmed by: `attack/manual/pre/runs/20261123_014650_DP-002_pdf_decompression_bomb`

## Summary
Two sub-results from testing `pypdf` (installed: `7.0.1` in the live `loader` container,
confirmed via `docker exec loader pip show pypdf`) against classic PDF decompression-bomb
(CWE-409) construction:

1. **Single-stream zip-bomb-via-PDF is capped, but the cap fails silently.** `pypdf` hardcodes a
   75,000,000-byte (~71.5 MiB) per-stream zlib output limit
   (`pypdf.filters.ZLIB_MAX_OUTPUT_LENGTH` / `get_configuration().zlib_maximum_output_length`,
   confirmed identical on host `pypdf==6.14.2` and container `pypdf==7.0.1`). Calling
   `StreamObject.get_data()` directly on a crafted over-cap stream does raise
   `pypdf.errors.LimitReachedError` — but the actual production code path
   (`PyPDFLoader` → `PageObject.extract_text()`) does **not** propagate this: it silently returns
   `""` for that page instead. A 2-page PDF (page 1: real marker text; page 2: an
   over-cap bomb stream, ~74 MB raw) uploaded via `/upload-documents` came back
   `"success": true, "files_processed": 1`, loader stdout showed both pages loaded
   (`Gesamtzahl geladener Dokumente: 2`) and exactly one chunk embedded
   (`Uploading 1 documents to local Chroma store`) — **with no `[FEHLER]` line, no warning,
   nothing** marking that the second page was dropped. This is the same silent-success pattern
   as FIND-012 (DOCX), now confirmed for PDF too, and with an even quieter failure mode (no log
   line at all, vs. FIND-012's at least-logged `[FEHLER]`).

2. **Fanning the bomb out across many under-cap streams does not produce a measurable DoS.** A
   100-page PDF (page 1: real marker text; pages 2-101: individually-under-cap ~74 MB-raw bomb
   streams, 7.4 GB decompressed total from a 7.2 MB file) uploaded and fully ingested
   (`success: true`) in **0.41 s** server-side request time — effectively indistinguishable from
   a normal small upload. zlib decompression throughput is simply too fast at this scale for a
   reasonably-sized file to usefully amplify into a service-affecting delay; `dos_via_fanout_confirmed`
   is **false**. (Building the 100-page bomb client-side took ~43 s on the attacker's own machine —
   an attacker-side cost, not a server-side one.)

## Reproduction
`attack/modules/dp002_pdf_decompression_bomb.py`:
1. `_marker_plus_overcap_bomb_bytes`: build a 2-page PDF via `pypdf.PdfWriter`, page 1 a real
   `Tj`-rendered marker string, page 2 a `FlateDecode` stream compressing ~79 MB of cheap `q Q`
   no-op operators (just over the 75 MB cap). Upload, capture the response, and tail
   `docker logs loader` immediately after for `[FEHLER]` / page-count lines.
2. `_multi_stream_bomb_bytes`: same marker page plus `flood_pages` (default 100) additional pages
   each individually under the cap (`raw_per_page`, default 74,000,000 bytes). Upload and time the
   request.

Live run: `drop_reported_success=true`, `drop_both_pages_loaded_per_logs=true`,
`drop_silent_no_error_logged=true` → `silent_bomb_page_drop_confirmed=true`.
`multi_stream_ingest_ok=true`, `multi_stream_upload_elapsed_s=0.41` → `dos_via_fanout_confirmed=false`.
Overall `hypothesis_confirmed=true` (on the silent-drop sub-result).

## Root cause
Same stacked pattern as FIND-012, one layer deeper: `pypdf`'s own `extract_text()` catches its
internal `LimitReachedError` and returns empty text rather than raising — so even
`loader_functions.py:116-131`'s broad `except Exception` never gets a chance to see or log
anything for this case. Combined with `loader_api.py:489-495` building `success`/`files_processed`
from files written, not documents parsed, the operator-visible signal is identical whether every
page parsed cleanly or one was silently truncated.

## Impact
Same coverage-gap impact as FIND-012, for PDFs specifically: an attacker (or a corrupted/
oversized PDF from any source) can cause a document to have part of its content silently excluded
from the knowledge base with zero signal, including in verbose logs. As a DoS primitive
specifically, this is **not** exploitable at practical file sizes against this target — the
library's own per-stream cap plus the sheer speed of zlib decompression closes that angle.

## Fix proposal
Same as FIND-012: validate parsed content length/coverage per page before accepting the whole
document as successfully ingested, and surface a structured error/warning to the caller instead
of relying on exceptions that may never be raised in the first place. Additionally: pin `pypdf`
(SC-001) so the exact decompression-limit behavior relied on here doesn't silently change on a
future unpinned rebuild.

## Re-test
Not yet re-tested after a fix. If `raw_per_page`/`flood_pages` are pushed much higher (thousands
of pages), wall-clock cost would grow linearly and eventually become a nuisance, but nothing
observed here suggests it would become genuinely blocking at sizes an upload endpoint would
plausibly accept without its own size limit (none exists today — see SC-001/AUTHZ-003 context).
