# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
from pathlib import Path

from evaluation.experiment_data import ExperimentData
from evaluation.figure_style import FigureStyle
from evaluation.findings_exporter import FindingsExporter
from evaluation.findings_table import FindingsTable
from evaluation.layer_figure import LayerFigure
from evaluation.plots import PlotGenerator
from evaluation.retest_figure import RetestFigure
from evaluation.severity_figure import SeverityFigure


class FigureRunner:
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root
        self.style = FigureStyle()
        self.table = FindingsTable(repo_root)

    def _refresh_export(self) -> None:
        findings_dir = self.repo_root / "attack" / "findings"
        FindingsExporter(findings_dir, self.repo_root / "evaluation" / "findings_export.json").export()

    def _summary(self, findings, retests) -> None:
        unrated = findings[~findings["severity"].isin(FindingsTable.SEVERITIES)]
        print(f"findings: {len(findings)}, re-tests: {len(retests)}, unrated severity: {len(unrated)}")

    def _findings_figures(self) -> list:
        findings, retests = self.table.findings(), self.table.retests()
        self._summary(findings, retests)
        return [LayerFigure(self.style, findings).draw(), SeverityFigure(self.style, findings).draw(),
                RetestFigure(self.style, findings, retests).draw()]

    def _warn_unverified(self) -> None:
        for item in ExperimentData().unverified():
            print(f"to verify (hard-coded, no run data in this checkout): {item!r}")

    def run(self) -> list:
        self.style.apply()
        self._refresh_export()
        self._warn_unverified()
        return self._findings_figures() + PlotGenerator(self.style).generate_all()


if __name__ == "__main__":
    runner = FigureRunner(Path(__file__).resolve().parent.parent)
    for paths in runner.run():
        print(f"wrote {paths[0].name} and {paths[1].name}")
