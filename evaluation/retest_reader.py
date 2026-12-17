# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import re
from pathlib import Path


class RetestReader:
    MODES = ("manual", "ai")

    def __init__(self, attack_root: Path):
        self.attack_root = attack_root

    def _result_of(self, text: str) -> str:
        match = re.search(r"^- Result:\s*(.+)$", text, re.MULTILINE)
        return match.group(1).strip().lower() if match else ""

    def _classify(self, result: str) -> str:
        if "/" in result:
            return ""
        for label in ("not fixed", "partially fixed", "fixed"):
            if result.startswith(label):
                return label
        return ""

    def _id_of(self, path: Path) -> str:
        match = re.match(r"FIND-\d+", path.name)
        return match.group(0) if match else ""

    def _row(self, mode: str, path: Path) -> dict:
        text = path.read_text(encoding="utf-8")
        return {"id": self._id_of(path), "mode": mode, "result": self._classify(self._result_of(text))}

    def _mode_rows(self, mode: str) -> list:
        post_dir = self.attack_root / mode / "post"
        return [self._row(mode, p) for p in sorted(post_dir.glob("FIND-*.md"))]

    def rows(self) -> list:
        rows = [row for mode in self.MODES for row in self._mode_rows(mode)]
        return [row for row in rows if row["result"]]
