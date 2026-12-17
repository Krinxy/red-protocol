# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import pandas as pd
from matplotlib.patches import Patch, Rectangle

from evaluation.scientific_palette import ScientificPalette


class RetestFigure:
    NAME = "fig3_pre_vs_post_status"
    NOT_RETESTED = "not yet re-tested"
    SHORT = {"confirmed": "confirmed", "unconfirmed": "unconfirmed", "to check": "to check",
             "fixed": "fixed", "partially fixed": "partial", "not fixed": "not fixed", NOT_RETESTED: "-"}

    def __init__(self, style, findings: pd.DataFrame, retests: pd.DataFrame):
        self.style = style
        self.findings = findings.sort_values("id").reset_index(drop=True)
        self.retests = retests

    def _post_result(self, finding_id: str, mode: str) -> str:
        hit = self.retests[(self.retests["id"] == finding_id) & (self.retests["mode"] == mode)]
        return hit["result"].iloc[-1] if len(hit) else self.NOT_RETESTED

    def _cell(self, ax, row: int, col: int, status: str, colors: dict) -> None:
        hatch = "////" if status == self.NOT_RETESTED else None
        ax.add_patch(Rectangle((col, row), 1, 1, facecolor=colors[status], edgecolor="white", linewidth=0.8,
                               hatch=hatch))
        ax.text(col + 0.5, row + 0.5, self.SHORT[status], ha="center", va="center", fontsize=5.5,
                color="white" if status in ("fixed", "not fixed") else ScientificPalette.TEXT_PRIMARY)

    def _row(self, ax, row: int, finding: pd.Series) -> None:
        self._cell(ax, row, 0, finding["pre_status"], ScientificPalette.PRE_STATUS)
        for col, mode in ((1, "manual"), (2, "ai")):
            self._cell(ax, row, col, self._post_result(finding["id"], mode), ScientificPalette.RETEST)

    def _column_labels(self) -> list:
        total = len(self.findings)
        done = [self.retests[self.retests["mode"] == m]["id"].nunique() for m in ("manual", "ai")]
        return [f"Pre\n(n = {total})", f"Post, manual\n({done[0]}/{total} re-tested)", f"Post, AI\n({done[1]}/{total} re-tested)"]

    def _limits(self, ax) -> None:
        ax.set_xlim(0, 3)
        ax.set_ylim(len(self.findings), 0)

    def _ticks(self, ax) -> None:
        ax.set_xticks([0.5, 1.5, 2.5], self._column_labels())
        ax.set_yticks([i + 0.5 for i in range(len(self.findings))], self.findings["id"])

    def _chrome(self, ax) -> None:
        ax.tick_params(length=0, top=True, labeltop=True, bottom=False, labelbottom=False)
        ax.set_frame_on(False)
        ax.grid(False)

    def _axes(self, ax) -> None:
        self._limits(ax)
        self._ticks(ax)
        self._chrome(ax)

    def _legend(self, ax) -> None:
        handles = [Patch(facecolor=c, edgecolor=ScientificPalette.NEUTRAL, linewidth=0.4, label=k,
                         hatch="////" if k == self.NOT_RETESTED else None)
                   for k, c in ScientificPalette.RETEST.items()]
        ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncols=2, fontsize=6.5)

    def draw(self) -> list:
        fig, ax = self.style.figure(self.style.COLUMN_WIDTH, 0.17 * len(self.findings) + 1.1)
        for row, finding in self.findings.iterrows():
            self._row(ax, row, finding)
        self._axes(ax)
        self._legend(ax)
        return self.style.save(fig, self.NAME)
