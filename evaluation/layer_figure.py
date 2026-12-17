# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import pandas as pd
from matplotlib.ticker import MaxNLocator

from evaluation.findings_table import FindingsTable
from evaluation.scientific_palette import ScientificPalette


class LayerFigure:
    NAME = "fig1_findings_by_layer"

    def __init__(self, style, findings: pd.DataFrame):
        self.style = style
        self.findings = findings

    def _counts(self) -> pd.DataFrame:
        table = pd.crosstab(self.findings["layer"], self.findings["severity"])
        return table.reindex(index=FindingsTable.LAYERS, columns=FindingsTable.SEVERITIES, fill_value=0)

    def _stack(self, ax, counts: pd.DataFrame) -> None:
        bottom = pd.Series(0, index=counts.index)
        for severity in FindingsTable.SEVERITIES:
            ax.bar(counts.index, counts[severity], bottom=bottom, width=0.7, label=severity,
                   color=ScientificPalette.SEVERITY[severity], edgecolor="white", linewidth=0.5)
            bottom = bottom + counts[severity]

    def _totals(self, ax, counts: pd.DataFrame) -> None:
        for layer, total in counts.sum(axis=1).items():
            ax.text(layer, total + 0.1, str(total), ha="center", va="bottom", fontsize=7)

    def _labels(self, ax) -> None:
        ax.set_xlabel("Layer (9-layer model, L1 top, L9 bottom)")
        ax.set_ylabel("Findings (count)")

    def _axes(self, ax, counts: pd.DataFrame) -> None:
        self._labels(ax)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_ylim(0, counts.sum(axis=1).max() + 1)

    def draw(self) -> list:
        fig, ax = self.style.figure(self.style.COLUMN_WIDTH, 2.4)
        counts = self._counts()
        self._stack(ax, counts)
        self._totals(ax, counts)
        self._axes(ax, counts)
        ax.legend(title="Severity", title_fontsize=7, ncols=2, loc="upper right")
        return self.style.save(fig, self.NAME)
