# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import re
from pathlib import Path


class PreStatusReader:
    def __init__(self, index_path: Path):
        self.index_path = index_path

    def _cells(self, line: str) -> list:
        return [cell.strip() for cell in line.strip().strip("|").split("|")]

    def _classify(self, text: str) -> str:
        lowered = text.lower()
        if "confound" in lowered or "not confirmed" in lowered:
            return "unconfirmed"
        return "confirmed" if lowered.lstrip("*").startswith("confirmed") else "to check"

    def _status_in(self, cells: list, column: int) -> tuple:
        match = re.fullmatch(r"FIND-\d+", cells[0]) if len(cells) > column else None
        return (cells[0], self._classify(cells[column])) if match else None

    def _lines(self) -> list:
        return self.index_path.read_text(encoding="utf-8").splitlines() if self.index_path.exists() else []

    def _scan(self, lines: list) -> dict:
        column, statuses = None, {}
        for line in lines:
            cells = self._cells(line) if line.startswith("|") else []
            column = cells.index("Pre status") if "Pre status" in cells else column
            found = self._status_in(cells, column) if column is not None and cells else None
            statuses.update([found] if found else [])
        return statuses

    def statuses(self) -> dict:
        return self._scan(self._lines())
