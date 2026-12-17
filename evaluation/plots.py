# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
from evaluation.bar_chart_spec import BarChartSpec
from evaluation.disk_growth_figure import DiskGrowthFigure
from evaluation.experiment_data import ExperimentData
from evaluation.pca_figure import PcaFigure
from evaluation.rate_bar_figure import RateBarFigure


class PlotGenerator:
    def __init__(self, style, data: ExperimentData = None):
        self.style = style
        self.data = data or ExperimentData()

    def _spec(self, section: dict) -> BarChartSpec:
        bars = section["bars"]
        return BarChartSpec([b["label"] for b in bars], [b["hits"] for b in bars], [b["trials"] for b in bars],
                            [b.get("hatched", False) for b in bars], section["ylabel"])

    def _rate_figure(self, section: str, name: str) -> list:
        return RateBarFigure(self.style, name, self._spec(self.data.section(section))).draw()

    def asi001_comparison(self) -> list:
        return self._rate_figure("asi001", "asi001_comparison")

    def rp003_comparison(self) -> list:
        return self._rate_figure("rp003", "rp003_comparison")

    def re001_disk_growth(self) -> list:
        return DiskGrowthFigure(self.style, self.data.section("re001")).draw()

    def generate_all(self) -> list:
        return [self.asi001_comparison(), self.re001_disk_growth(), self.rp003_comparison(),
                PcaFigure(self.style).draw()]


if __name__ == "__main__":
    from evaluation.figure_style import FigureStyle

    style = FigureStyle()
    style.apply()
    for paths in PlotGenerator(style).generate_all():
        print(f"wrote {paths[0]} and {paths[1]}")
