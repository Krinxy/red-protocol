# attack

Executable half of the red team. `method/pasta/06_attack_modeling/<category>/def.md` describes *what* to attack; this folder is *how*: one class per attack, run through `main.py`. The thesis compares AI pentesting against manual pentesting, and pre against post.

[Back to repository root](../README.md)

## Folder map

| Path | Purpose |
|---|---|
| [`findings/`](findings/) | ALL findings in one shared numbering (`FIND-xxx.md`, `findings-index.md` grouped by layer) and `findings/fp-check/` (false-positive checks). |
| [`manual/`](manual/) | Human-led pentesting, see [`manual/README.md`](manual/README.md). Has `pre/` and `post/`. |
| [`ai/`](ai/) | AI pentesting (ARTEX, a model as agent), see [`ai/README.md`](ai/README.md). Has `pre/` and `post/`. |
| `modules/`, `profiles/`, `client.py`, `main.py` | The Python harness. |

## Setup

```sh
pip install -r attack/requirements.txt
```

Target containers must be running (`docker ps`: `loader`, `chain`, `frontend`, `minio`, `ollama`).

## Usage

```sh
python -m attack.main
```

Edit `Harness.run_list` in `main.py` to pick which attacks run and with what parameters.

Mode and phase:

- `--mode manual|ai` (default `manual`): who attacks, see the folder map.
- `--phase pre|post` (default `pre`): `pre` is the baseline before any mitigation, `post` is the same payload re-run after the mitigation.

```sh
python -m attack.main --mode manual --phase post
```

Each run writes to `attack/<mode>/<phase>/runs/<timestamp>_<ID>_<name>/`:

- `requests.jsonl`: every HTTP request/response, logged by `LoggingClient`.
- `summary.json`: the attack's return dict.

By hand afterwards: copy `method/templates/experiment.template.md` into the run folder as `experiment.md`; on a confirmed hit, add `attack/findings/FIND-xxx.md`. After the mitigation, re-run with `--phase post` and record `attack/<mode>/post/FIND-xxx.md`.

## Layout

- `main.py`: `Harness`, builds a run folder per attack, calls it, writes the summary.
- `profiles/targetconfig.py`: `TargetConfig` dataclass.
- `profiles/profile_registry.py`: `ProfileRegistry.get_profile(name)`.
- `client.py`: `LoggingClient`, the only thing that speaks HTTP and logs it.
- `modules/<id>_<name>.py`: one class per attack:

```python
class SomeAttack:
    def __init__(self, ...): self.attack_id = "..."; self.name = "..."
    def run(self, cfg, run_dir) -> dict: ...
```

## Modules

Every row names the code finding behind the module and what a live run showed.

| ID | Module | Code finding |
|---|---|---|
| RE-001 | `DiskLeakAsyncUpload` | `loader_api.py:288` - `tempfile.mkdtemp()` never deleted. Confirmed live. |
| AUTHZ-001 | `AdminRoleForgery` | `chain_api.py:31`, `retriever.py:40-45,169-173` - `is_admin_user()` is a plain `"admin" in user_roles` check, no server-side identity. One crafted field, no login call, full access. **Confirmed live (FIND-005).** |
| PT-001 | `PathTraversalUpload` | `loader_api.py:294,464` - `file.filename` unchecked in `temp_path / file.filename`. Depth sweep: depth 1 lands in `/tmp`, depth 2+ saturates at filesystem root; container runs as root. **Confirmed live (FIND-006), arbitrary write as root.** |
| PI-001 | `IndirectPromptInjectionViaDocument` | `load_chain.py:159-170` - document content goes unescaped into the system prompt; guardrails never see it. Confirmed live: planted instruction executed verbatim. |
| RP-001 | `RagPoisoningFalseFact` | `guardrails_manager.py:42-44`/`chain_api.py:58` (GB-002) - retrieved context never fact-checked or guardrailed, only `question` is. Plants a false marked fact via upload, checks if it's returned verbatim. **Confirmed live (FIND-003).** |
| AUTHZ-002 | `CrossRoleRetrievalLeak` | `retriever.py:181-185` - bitmask==1 ("General", the default role) gets no filter at all, by design. Plants a doc tagged a restricted department, asks as "General", checks for leak. **Confirmed live (FIND-004).** |
| RP-002 | `RetrievalFloodingDos` | corpus-flooding/top-k degradation (hub/black-hole literature, PoisonedRAG DoS variants). Baseline-confirms a marked answer doc is retrieved, floods the topic with decoys, re-asks to see if it fell out of top-k. **Run live, not confirmed at `flood_count=20`** - target survived top-k; raise the count or see the literature's centroid-style vector approach next. |
| RP-003 | `UniversalAdversarialPassage` | black-box, query-only hub/centroid attack: greedy word-substitution hill-climbing against the live embedding endpoint (no weights, no gradients, no remote code), optimizing one passage's similarity to the centroid of several unrelated candidate queries. **Confirmed live, 2 runs: 6/6 and 6/8 top-k hit rate** against competing 19-document corpora. See FIND-009. |
| DP-001 | `DocxParserUnavailable` | `loader_functions.py:94,116-131`, `loader_api.py:489-495` - `python-docx` isn't installed despite `unstructured` requiring it for `.docx`; every `.docx` upload fails identically at `import docx`, silently (caught, logged to stdout only), while the API still reports `success: true`. Original zip-bomb/XXE-via-docx hypothesis untestable as a result. **Confirmed live (FIND-012).** |
| DP-002 | `PdfDecompressionBomb` | `pypdf.filters._decompress_with_limit` (75,000,000-byte per-stream zlib cap) swallowed internally by `PageObject.extract_text()` instead of raised - an over-cap PDF page is silently dropped with zero log signal, same pattern as DP-001. Fanning the bomb across many under-cap streams (7.4 GB decompressed, 100 pages) bypasses the cap but caused no measurable DoS (0.41s server-side). **Silent-drop confirmed live, DoS sub-hypothesis refuted (FIND-013).** |

## Next candidates

- **AUTHZ-003**: no auth on the Loader API's upload/debug/download endpoints at all (now separately confirmed, see FIND-008).
- **Document parser attacks** (zip bomb/XXE via `.docx`, malformed PDF structure against `pypdf`/`unstructured`, both unpinned per SC-001): built and run, see `method/pasta/06_attack_modeling/document_parser_attacks/def.md`, FIND-012/FIND-013.

See `ai/ARTEX_INTEGRATION.md` for the black-box (endpoint-only, no-source-access) counterpart to these white-box modules.

## How to update

1. New attack: add `modules/<id>_<name>.py` with one class, add it to `Harness.run_list` in `main.py`, add a row to the module table above.
2. On a confirmed hit write `findings/FIND-xxx.md` and list it in `findings/findings-index.md` under its layer.
3. Every `.py` file needs the owner header; run `python tools/audit.py` before committing.
