# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import re
from pathlib import Path

import pandas as pd

from evaluation.findings_exporter import FindingsExporter
from evaluation.pre_status_reader import PreStatusReader
from evaluation.retest_reader import RetestReader


class FindingsTable:
    SEVERITIES = ["critical", "high", "medium", "low"]
    LAYERS = [f"L{n}" for n in range(1, 10)]
    FOUND_BY = ["manual", "ai", "to check"]
    PRE_STATUSES = ["confirmed", "unconfirmed", "to check"]

    def __init__(self, repo_root: Path):
        self.findings_dir = repo_root / "attack" / "findings"
        self.attack_root = repo_root / "attack"

    def _severity(self, raw: str) -> str:
        match = re.match(r"(critical|high|low-medium|medium|low)", raw.strip().lower())
        return {"low-medium": "low"}.get(match.group(1), match.group(1)) if match else "unrated"

    def _found_by(self, raw: str) -> str:
        value = raw.strip().lower()
        return value if value in ("manual", "ai") else "to check"

    def _row(self, finding: dict, pre: dict) -> dict:
        return {"id": finding["id"], "severity": self._severity(finding["severity"]),
                "layer": finding["layer"] or "unassigned", "found_by": self._found_by(finding["found_by"]),
                "pre_status": pre.get(finding["id"], "to check")}

    def _pre_statuses(self) -> dict:
        return PreStatusReader(self.findings_dir / "findings-index.md").statuses()

    def findings(self) -> pd.DataFrame:
        pre = self._pre_statuses()
        rows = [self._row(f, pre) for f in FindingsExporter(self.findings_dir, self.findings_dir).findings()]
        return pd.DataFrame(rows, columns=["id", "severity", "layer", "found_by", "pre_status"])

    def retests(self) -> pd.DataFrame:
        return pd.DataFrame(RetestReader(self.attack_root).rows(), columns=["id", "mode", "result"])
