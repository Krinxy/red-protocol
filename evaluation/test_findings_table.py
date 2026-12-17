# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import tempfile
import unittest
from pathlib import Path

from evaluation.findings_table import FindingsTable


class TestFindingsTable(unittest.TestCase):
    FINDING = "# FIND-001: t\n\n- Severity: {sev}\n- Layer: {layer}\n- Found by: {by}\n"
    INDEX = "| ID | Title | Severity | Code | Found by | Pre status | Post status |\n|---|---|---|---|---|---|---|\n"

    def _write_findings(self, folder: Path, findings: dict, index_rows: str) -> None:
        folder.mkdir(parents=True)
        for name, text in findings.items():
            (folder / name).write_text(text.replace("FIND-001", name[:8]), encoding="utf-8")
        (folder / "findings-index.md").write_text(self.INDEX + index_rows, encoding="utf-8")

    def _root(self, findings: dict, index_rows: str = "", post: dict = None) -> FindingsTable:
        root = self._tmp()
        self._populate(root, findings, index_rows, post or {})
        return FindingsTable(root)

    def _populate(self, root: Path, findings: dict, index_rows: str, post: dict) -> None:
        self._write_findings(root / "attack" / "findings", findings, index_rows)
        self._write_post(root, post)

    def _tmp(self) -> Path:
        return Path(tempfile.mkdtemp())

    def _write_post(self, root: Path, post: dict) -> None:
        for (mode, name), text in post.items():
            (root / "attack" / mode / "post").mkdir(parents=True, exist_ok=True)
            (root / "attack" / mode / "post" / name).write_text(text, encoding="utf-8")

    def _one(self, sev: str, by: str, layer: str = "L4 (x)") -> dict:
        return self.FINDING.format(sev=sev, layer=layer, by=by)

    def test_severity_suffix_and_low_medium_are_normalised(self):
        table = self._root({"FIND-001.md": self._one("medium (caveated, see below)", "manual"),
                            "FIND-002.md": self._one("low-medium (x)", "manual")})
        self.assertEqual(list(table.findings()["severity"]), ["medium", "low"])

    def test_found_by_to_check_stays_unattributed(self):
        table = self._root({"FIND-001.md": self._one("high", "to check"), "FIND-002.md": self._one("high", "ai")})
        self.assertEqual(list(table.findings()["found_by"]), ["to check", "ai"])

    def test_pre_status_read_from_index_and_confounded_is_unconfirmed(self):
        rows = "| FIND-001 | t | high | c | manual | confirmed live | n |\n| FIND-002 | t | high | c | manual | **likely confounded** | n |\n"
        table = self._root({"FIND-001.md": self._one("high", "manual"), "FIND-002.md": self._one("high", "manual")}, rows)
        self.assertEqual(list(table.findings()["pre_status"]), ["confirmed", "unconfirmed"])

    def test_missing_layer_and_missing_index_row_are_explicit(self):
        table = self._root({"FIND-001.md": "# FIND-001: t\n\n- Severity: high\n"})
        row = table.findings().iloc[0]
        self.assertEqual((row["layer"], row["pre_status"], row["found_by"]), ("unassigned", "to check", "to check"))

    def test_no_findings_gives_empty_frame_with_columns(self):
        frame = self._root({}).findings()
        self.assertEqual((len(frame), "layer" in frame.columns), (0, True))

    def test_retest_placeholder_is_ignored_and_real_result_read(self):
        post = {("manual", "FIND-001.md"): "# Re-test: FIND-001\n\n- Result: fixed / partially fixed / not fixed\n",
                ("ai", "FIND-002.md"): "# Re-test: FIND-002\n\n- Result: Partially fixed (reason)\n"}
        retests = self._root({}, post=post).retests()
        self.assertEqual(retests.to_dict("records"), [{"id": "FIND-002", "mode": "ai", "result": "partially fixed"}])

    def test_no_post_files_gives_empty_retests(self):
        self.assertEqual(len(self._root({}).retests()), 0)


if __name__ == "__main__":
    unittest.main()
