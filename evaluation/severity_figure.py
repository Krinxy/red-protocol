# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import pandas as pd
import seaborn as sns
from matplotlib.ticker import MaxNLocator

from evaluation.findings_table import FindingsTable
from evaluation.scientific_palette import ScientificPalette


class SeverityFigure:
    NAME = "fig2_severity_manual_vs_ai"

    def __init__(self, style, findings: pd.DataFrame):
        self.style = style
        self.findings = findings

    def _hues(self) -> list:
        present = set(self.findings["found_by"])
        return [h for h in FindingsTable.FOUND_BY if h in present or h == "ai"]

    def _counts_frame(self) -> pd.DataFrame:
        table = pd.crosstab(self.findings["severity"], self.findings["found_by"])
        table = table.reindex(index=FindingsTable.SEVERITIES, columns=self._hues(), fill_value=0)
        return table.stack().reset_index(name="count")

    def _bars(self, ax) -> None:
        sns.barplot(data=self._counts_frame(), x="severity", y="count", hue="found_by", hue_order=self._hues(),
                    errorbar=None, palette=ScientificPalette.FOUND_BY, ax=ax, saturation=1, edgecolor="white",
                    linewidth=0.5)

    def _counts(self, ax) -> None:
        for container in ax.containers:
            ax.bar_label(container, labels=[str(int(v)) if v else "" for v in container.datavalues],
                         fontsize=7, padding=1)

    def _no_ai_note(self, ax) -> None:
        if "ai" not in set(self.findings["found_by"]):
            ax.text(0.98, 0.62, "No AI-pentesting findings\nrecorded yet", transform=ax.transAxes, ha="right",
                    va="top", fontsize=6.5, style="italic", color=ScientificPalette.TEXT_MUTED)

    def _labels(self, ax) -> None:
        ax.set_xlabel("Severity")
        ax.set_ylabel("Findings (count)")

    def _axes(self, ax) -> None:
        self._labels(ax)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.legend(title="Found by", title_fontsize=7, loc="upper right")

    def draw(self) -> list:
        fig, ax = self.style.figure(self.style.COLUMN_WIDTH, 2.4)
        self._bars(ax)
        self._counts(ax)
        self._axes(ax)
        self._no_ai_note(ax)
        return self.style.save(fig, self.NAME)
