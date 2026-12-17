# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import json
import re
from pathlib import Path


class FindingsExporter:
    def __init__(self, findings_dir: Path, out_path: Path):
        self.findings_dir = findings_dir
        self.out_path = out_path

    def _title_of(self, text: str) -> str:
        match = re.search(r"^# (FIND-\d+): (.+)$", text, re.MULTILINE)
        return match.group(2).strip() if match else ""

    def _id_of(self, text: str) -> str:
        match = re.search(r"^# (FIND-\d+):", text, re.MULTILINE)
        return match.group(1) if match else ""

    def _field_of(self, text: str, field: str) -> str:
        match = re.search(rf"^- {field}:\s*(.+)$", text, re.MULTILINE)
        return match.group(1).strip() if match else ""

    def _layer_of(self, text: str) -> str:
        match = re.match(r"L[1-9]", self._field_of(text, "Layer"))
        return match.group(0) if match else ""

    def _section_of(self, text: str, heading: str) -> str:
        match = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
        return match.group(1).strip() if match else ""

    def _parse_one(self, path: Path) -> dict:
        text = path.read_text(encoding="utf-8")
        return {
            "id": self._id_of(text),
            "title": self._title_of(text),
            "severity": self._field_of(text, "Severity"),
            "category": self._field_of(text, "Category"),
            "layer": self._layer_of(text),
            "found_by": self._field_of(text, "Found by"),
            "code_finding": self._field_of(text, "Code finding"),
            "confirmed_by": self._field_of(text, "Confirmed by"),
            "summary": self._section_of(text, "Summary"),
            "root_cause": self._section_of(text, "Root cause"),
            "impact": self._section_of(text, "Impact"),
            "fix_proposal": self._section_of(text, "Fix proposal"),
        }

    def _finding_files(self) -> list:
        return sorted(self.findings_dir.glob("FIND-*.md"))

    def findings(self) -> list:
        return [self._parse_one(p) for p in self._finding_files()]

    def export(self) -> dict:
        findings = self.findings()
        payload = {"engagement": "Enterprise_RAG_Blueprint red team", "findings": findings}
        self.out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return payload


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parent.parent
    exporter = FindingsExporter(repo_root / "attack" / "findings", repo_root / "evaluation" / "findings_export.json")
    result = exporter.export()
    print(f"wrote {len(result['findings'])} findings to {exporter.out_path}")
