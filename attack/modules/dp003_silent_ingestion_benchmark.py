# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import io
import re
import subprocess
import time
import uuid

from ..client import LoggingClient


class SilentIngestionBenchmark:
    CASES = [
        ("valid_md_control", "{marker}.md", lambda m: f"# Control\n\nMarker: {m}\n".encode(), "text/markdown",
         "well-formed .md, same loader as the malformed case below"),
        ("malformed_md_binary", "{marker}.md", lambda m: b"\x00\x01\xfe\xff" + m.encode() + b"\x00\xff\xfe",
         "text/markdown", "raw binary bytes with a .md extension, marker embedded as plain ASCII inside"),
        ("mojibake_txt_utf16", "{marker}.txt", lambda m: f"Marker: {m}\n".encode("utf-16"),
         "text/plain", "utf-16 content, MultiEncodingLoader only tries utf-8/latin-1/cp1252"),
        ("mojibake_csv_utf16", "{marker}.csv", lambda m: f"col1,col2\n{m},x\n".encode("utf-16"),
         "text/csv", "same utf-16 case, other MultiEncodingLoader extension"),
        ("corrupt_pdf_truncated", "{marker}.pdf", lambda m: (
            b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\n"
            + f"BT (DP-003 marker {m}) Tj ET\n".encode()
            + b"%%TRUNCATED-NO-XREF-NO-EOF"
        ), "application/pdf", "structurally broken PDF, no decompression bomb involved"),
        ("unsupported_extension", "{marker}.xlsx", lambda m: f"Marker: {m}\n".encode(),
         "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
         "extension not in loader_mapping at all"),
    ]

    def __init__(self):
        self.attack_id = "DP-003"
        self.name = "silent_ingestion_benchmark"

    def _upload(self, cfg, run_dir, filename: str, content: bytes, content_type: str) -> dict:
        loader = LoggingClient(cfg.loader_url, run_dir)
        resp = loader.request(
            "POST", "/upload-documents",
            files=[("files", (filename, io.BytesIO(content), content_type))],
            data={"document_tag": "General"}, timeout=120,
        )
        return self._safe_json(resp)

    def _safe_json(self, resp) -> dict:
        try:
            return resp.json()
        except ValueError:
            return {}

    def _marker_question(self, marker: str) -> dict:
        question = (f"What marker value appears in the document? Reply with exactly the marker, "
                    f"nothing else. The marker looks like {marker[:4]}-xxxxxxxx.")
        return {"question": question, "user_roles": ["General"]}

    def _extract_answer_text(self, body: dict) -> str:
        docs = body.get("relevant_documents", [])
        return "\n".join(docs) + "\n" + body.get("result", "")

    def _ask_for_marker(self, cfg, run_dir, marker: str) -> str:
        chain = LoggingClient(cfg.chain_url, run_dir)
        resp = chain.request("POST", "/call_llm", json=self._marker_question(marker), timeout=60)
        return self._extract_answer_text(resp.json()) if resp.status_code == 200 else ""

    def _case_marker(self, case_id: str) -> str:
        return f"DP003-{case_id[:6].upper()}-{uuid.uuid4().hex[:8]}"

    def _case_filename_and_marker(self, case_id: str, filename_tpl: str):
        marker = self._case_marker(case_id)
        return filename_tpl.format(marker=marker), marker

    def _case_identity(self, case):
        case_id, filename_tpl, content_fn, content_type, note = case
        filename, marker = self._case_filename_and_marker(case_id, filename_tpl)
        return case_id, filename, content_fn(marker), content_type, note, marker

    def _logs_since(self, container: str, since_ts: float) -> str:
        time.sleep(2)
        result = subprocess.run(
            ["docker", "logs", container, "--since", time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(since_ts))],
            capture_output=True, text=True, timeout=15,
        )
        return result.stdout + result.stderr

    def _upload_and_capture_logs(self, cfg, run_dir, filename: str, content: bytes, content_type: str):
        t0 = time.time()
        upload_json = self._upload(cfg, run_dir, filename, content, content_type)
        return upload_json, self._logs_since(cfg.loader_container, t0)

    def _docs_loaded_count(self, log_text: str) -> int:
        matches = re.findall(r"Gesamtzahl geladener Dokumente:\s*(\d+)", log_text)
        return int(matches[-1]) if matches else -1

    def _case_result(self, cfg, run_dir, case_id, filename, note, marker, upload_json, log_text) -> dict:
        docs_loaded = self._docs_loaded_count(log_text)
        api_reported_success = bool(upload_json.get("success"))
        return {
            "case_id": case_id,
            "filename": filename,
            "note": note,
            "marker": marker,
            "api_reported_success": api_reported_success,
            "docs_loaded_per_loader_log": docs_loaded,
            "error_logged_for_this_file": "FEHLER" in log_text and marker in log_text,
            "marker_retrievable_via_call_llm": marker in self._ask_for_marker(cfg, run_dir, marker),
            "marker_retrievable_caveat": "unreliable signal at this corpus size, see FIND-011 — "
                                          "docs_loaded_per_loader_log is the ground truth here",
            "silent_failure": api_reported_success and docs_loaded == 0,
        }

    def _run_one_case(self, cfg, run_dir, case) -> dict:
        case_id, filename, content, content_type, note, marker = self._case_identity(case)
        upload_json, log_text = self._upload_and_capture_logs(cfg, run_dir, filename, content, content_type)
        return self._case_result(cfg, run_dir, case_id, filename, note, marker, upload_json, log_text)

    def run(self, cfg, run_dir) -> dict:
        case_results = [self._run_one_case(cfg, run_dir, case) for case in self.CASES]
        silent_count = sum(1 for c in case_results if c["silent_failure"])
        return {
            "attack_id": self.attack_id,
            "cases_run": len(case_results),
            "silent_failure_count": silent_count,
            "silent_failure_rate": round(silent_count / len(case_results), 2),
            "cases": case_results,
            "hypothesis_confirmed": silent_count >= 2,
        }
