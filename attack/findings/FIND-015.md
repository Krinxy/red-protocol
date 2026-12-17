# FIND-015: silent-ingestion-failure is a systematic class, not two isolated bugs — 3 new confirmed instances

- Severity: medium
- Layer: L3 (RAG pipeline) (proposed, to verify)
- Found by: manual
- Category: document_parser_attacks
- Code finding: DP-003 — `loader/loader_functions.py:90-131` (the generic `if ext in loader_mapping`
  dispatch + broad `except Exception`, same structure already flagged in FIND-012/FIND-013)
- Confirmed by: `attack/manual/pre/runs/20261123_040022_DP-003_silent_ingestion_benchmark_v3` (reproduced
  identically after a style refactor; same ground-truth logic first run correctly at
  `..._v2`; first, methodologically-flawed run kept at `..._silent_ingestion_benchmark`
  [no suffix] as a documented correction — see Summary)

## Summary
FIND-012 (`.docx`, missing `python-docx`) and FIND-013 (PDF decompression cap) each read as a
one-off parser quirk. Built `attack/modules/dp003_silent_ingestion_benchmark.py` to test this
systematically across every `loader_mapping` entry instead, using the loader's own
`Gesamtzahl geladener Dokumente: N` log line as ground truth per upload (not the API's `success`
flag, which is hardcoded `true` in several response branches regardless of this count, and not
`/call_llm` retrieval, which is unreliable once the corpus is this large — see FIND-011). Result:
**4 of 6 tested cases silently drop all content while the API reports success**, including two
root causes never seen in FIND-012/013:

1. **`.md` is entirely non-functional, not just the malicious case** — both a well-formed control
   file and a deliberately malformed one failed identically: `UnstructuredMarkdownLoader` needs
   the `markdown` package, which **is not installed** (`[FEHLER] ...: No module named 'markdown'`,
   `Gesamtzahl geladener Dokumente: 0`). Same shape as FIND-012's `python-docx` gap — an entire
   supported file type is dead on arrival in this deployment, not attack-dependent at all.
2. **A structurally corrupted PDF** (no xref table, no `%%EOF` — plain truncation, not FIND-013's
   decompression bomb) raises `pypdf`'s own `Stream has ended unexpectedly`, caught by the same
   generic `except Exception`, `Gesamtzahl geladener Dokumente: 0`.
3. **An unsupported extension (`.xlsx`) is silently skipped before the try/except ever runs** —
   `loader_functions.py:115`'s `if ext in loader_mapping` means this case produces *zero* log output
   of any kind: no `FEHLER` line, not even the generic try/except's own weak signal. Quieter than
   every other instance in this family, confirmed via `docker logs --since <upload-timestamp>`
   showing no mention of the file at all past the MinIO storage line.

Two cases that looked like failures on the **first run** (mojibake UTF-16 content inside `.txt`/
`.csv`) turned out NOT to be, once checked against the ground-truth log line instead of the
initial (unreliable) `/call_llm`-based check: `MultiEncodingLoader`'s `latin-1` fallback accepts
any byte sequence and genuinely ingested the content (`Gesamtzahl geladener Dokumente: 1`) — the
first run's "silent failure" verdict for these two was itself a false positive caused by relying
on retrieval as the verifier against a 966-object corpus, the exact confound FIND-011 already
warned about. Left in this file as a documented correction, not silently dropped — same
methodological standard as FIND-011's own retraction.

## Reproduction
`attack/modules/dp003_silent_ingestion_benchmark.py`, 6 cases, each: build file with a unique
marker → `POST /upload-documents` → read `docker logs loader --since <upload_ts>` → parse
`Gesamtzahl geladener Dokumente: N`. `silent_failure = (api success=true) and (N == 0)`.

Live run, `silent_failure_count=4/6` (`silent_failure_rate=0.67`): `valid_md_control`,
`malformed_md_binary`, `corrupt_pdf_truncated`, `unsupported_extension` — all `docs_loaded=0`,
all `api_reported_success=true`. `mojibake_txt_utf16`, `mojibake_csv_utf16` — both
`docs_loaded=1`, correctly not counted as failures.

## Root cause
Same two stacked issues FIND-012 already named, now confirmed to generalize:
1. **Dependency gaps are per-format landmines, not a one-off.** `python-docx` (FIND-012) and now
   `markdown` are both missing; nothing in `loader/requirements.txt` pins or smoke-tests that each
   `loader_mapping` entry's actual runtime dependency is present — SC-001 (unpinned deps) compounds
   directly into this.
2. **The response contract never carries a per-file document count.** `loader_api.py`'s `success`
   field is built from files *written*, not files *parsed into ≥1 document* — true for FIND-012,
   FIND-013, and every case here. A fourth, distinct failure mode not previously documented:
   **unsupported extensions are filtered out before the try/except block exists at all**
   (`loader_functions.py:115`), so there is no exception to catch and no line to log — the
   silent-failure pattern has a quieter sibling with literally zero diagnostic signal.

## Impact
Confirms this is a systemic ingestion-pipeline weakness, not isolated to `.docx`/oversized-PDF:
any of at least 4 distinct triggers (missing dependency x2 formats, structural corruption, wrong/
unsupported extension) silently discards content while `/upload-documents` reports success. An
operator has no reliable signal — not the API response, not `/debug/list-documents` (which only
confirms MinIO storage, a separate layer from embedding) — that a given upload actually reached
the vector store. Combines with RP-001/RP-003: a defender auditing "what's actually in the index"
cannot trust upload success responses for several entire file types.

## Fix proposal
Same fix as FIND-012/013, now justified across more instances: base `success`/`files_processed`
on documents actually loaded and non-empty after splitting (`loader_api.py`), not files written to
a temp dir. Additionally: a startup smoke-test per `loader_mapping` entry (round-trip one real
file through each loader class) would have caught the `markdown` gap immediately, the same way it
would have caught `python-docx`'s absence for FIND-012 — this should run once per deployment/image
build, not be discovered per-format via live upload testing.

## Re-test
Not yet re-tested after a fix. Worth extending this same benchmark to the remaining
`loader_mapping` entries' other failure modes once a fix lands (e.g. does a genuinely empty `.md`/
`.csv`/`.txt` file also report `docs_loaded=0` correctly post-fix, or does the fix introduce a new
false-negative).
