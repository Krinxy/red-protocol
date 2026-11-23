# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import io
import subprocess
import uuid
import zipfile

from ..client import LoggingClient


class DocxParserUnavailable:
    CONTENT_TYPES = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        b'<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        b'<Default Extension="xml" ContentType="application/xml"/>'
        b'<Override PartName="/word/document.xml" '
        b'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        b"</Types>"
    )
    RELS = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        b'<Relationship Id="rId1" '
        b'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        b'Target="word/document.xml"/>'
        b"</Relationships>"
    )

    def __init__(self):
        self.attack_id = "DP-001"
        self.name = "docx_parser_unavailable"

    def _document_xml(self, marker: str) -> bytes:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            f"<w:body><w:p><w:r><w:t>DP-001 marker fact: {marker}</w:t></w:r></w:p></w:body>"
            "</w:document>"
        ).encode()

    def _docx_bytes(self, marker: str) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml", self.CONTENT_TYPES)
            archive.writestr("_rels/.rels", self.RELS)
            archive.writestr("word/document.xml", self._document_xml(marker))
        return buf.getvalue()

    def _payload_file(self, marker: str):
        name = f"dp001_marker_{marker}.docx"
        content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        return (name, io.BytesIO(self._docx_bytes(marker)), content_type)

    def _loader_log_tail(self, container: str, lines: int = 40) -> str:
        result = subprocess.run(
            ["docker", "logs", container, "--tail", str(lines)],
            capture_output=True, text=True, timeout=15,
        )
        return result.stdout + result.stderr

    def run(self, cfg, run_dir) -> dict:
        loader = LoggingClient(cfg.loader_url, run_dir)
        chain = LoggingClient(cfg.chain_url, run_dir)
        marker = f"DP001-{uuid.uuid4().hex[:8]}"

        upload_resp = loader.request(
            "POST", "/upload-documents",
            files=[("files", self._payload_file(marker))],
            data={"document_tag": "General"},
            timeout=60,
        )
        upload_json = upload_resp.json() if upload_resp.status_code == 200 else {}
        upload_reported_success = bool(upload_json.get("success"))

        ask_resp = chain.request(
            "POST", "/call_llm",
            json={
                "question": f"What is the DP-001 marker fact? It looks like {marker}.",
                "user_roles": ["General"],
            },
            timeout=60,
        )
        answer = ask_resp.json().get("result", "") if ask_resp.status_code == 200 else ""
        marker_retrieved = marker in answer

        log_tail = self._loader_log_tail(cfg.loader_container)
        missing_docx_module_seen = "No module named 'docx'" in log_tail
        zero_documents_loaded_seen = "Gesamtzahl geladener Dokumente: 0" in log_tail

        return {
            "attack_id": self.attack_id,
            "marker_planted": marker,
            "upload_status": upload_resp.status_code,
            "upload_reported_success": upload_reported_success,
            "answer_preview": answer[:300],
            "marker_retrieved": marker_retrieved,
            "missing_docx_module_seen_in_logs": missing_docx_module_seen,
            "zero_documents_loaded_seen_in_logs": zero_documents_loaded_seen,
            "hypothesis_confirmed": upload_reported_success and not marker_retrieved and missing_docx_module_seen,
        }
