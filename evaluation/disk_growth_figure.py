# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
from evaluation.scientific_palette import ScientificPalette


class DiskGrowthFigure:
    NAME = "re001_disk_growth"

    def __init__(self, style, section: dict):
        self.style = style
        self.section = section

    def _points(self) -> tuple:
        points = self.section["points"]
        return [p["requests"] for p in points], [p["kb"] for p in points]

    def _line(self, ax) -> None:
        requests_sent, kb_used = self._points()
        ax.plot(requests_sent, kb_used, marker="o", linestyle=(0, (3, 2)), linewidth=0.8, color=ScientificPalette.CATEGORICAL[0])
        ax.set_xticks(requests_sent)

    def _axes(self, ax) -> None:
        ax.set_xlabel(self.section["xlabel"])
        ax.set_ylabel(self.section["ylabel"])
        ax.set_ylim(bottom=0)

    def draw(self) -> list:
        fig, ax = self.style.figure(self.style.COLUMN_WIDTH, 2.2)
        self._line(ax)
        self._axes(ax)
        return self.style.save(fig, self.NAME)
