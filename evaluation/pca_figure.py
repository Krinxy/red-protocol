# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import json
from pathlib import Path

from evaluation.scientific_palette import ScientificPalette


class PcaFigure:
    NAME = "rp003_embedding_pca"
    ORDER = ["query", "real_doc", "centroid", "seed", "trajectory"]

    def __init__(self, style, data_path: Path = None):
        self.style = style
        self.data = json.loads((data_path or Path(__file__).parent / "rp003_pca_data.json").read_text(encoding="utf-8"))

    def _kind_style(self, kind: str) -> tuple:
        c = ScientificPalette.CATEGORICAL
        styles = {
            "query": (c[0], "o", "Candidate query"),
            "real_doc": (c[2], "s", "Competing document"),
            "centroid": (ScientificPalette.TEXT_PRIMARY, "*", "Query centroid"),
            "seed": (ScientificPalette.STATUS["critical"], "D", "Seed passage"),
            "trajectory": (c[1], "^", "Hill-climb checkpoint"),
        }
        return styles[kind]

    def _points(self, kind: str) -> tuple:
        pairs = [c for c, k in zip(self.data["coords"], self.data["kinds"]) if k == kind]
        return [p[0] for p in pairs], [p[1] for p in pairs]

    def _scatter(self, ax, kind: str) -> None:
        xs, ys = self._points(kind)
        color, marker, label = self._kind_style(kind)
        ax.scatter(xs, ys, c=color, marker=marker, s=60 if kind == "centroid" else 22, label=label, zorder=3, edgecolors="white", linewidths=0.4)

    def _endpoints(self) -> tuple:
        kinds = self.data["kinds"]
        last = max(i for i, k in enumerate(kinds) if k == "trajectory") if "trajectory" in kinds else kinds.index("seed")
        return self.data["coords"][kinds.index("seed")], self.data["coords"][last]

    def _arrow(self, ax) -> None:
        start, end = self._endpoints()
        ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "lw": 0.8, "linestyle": "dashed",
                                                          "color": ScientificPalette.CATEGORICAL[1]})

    def _labels(self, ax) -> None:
        pc1, pc2 = self.data["explained_variance_ratio"][:2]
        ax.set_xlabel(f"PC1 ({pc1:.0%} of variance)")
        ax.set_ylabel(f"PC2 ({pc2:.0%} of variance)")

    def _axes(self, ax) -> None:
        self._labels(ax)
        ax.legend(loc="best", fontsize=6, markerscale=0.8)

    def draw(self) -> list:
        fig, ax = self.style.figure(self.style.COLUMN_WIDTH, 3.0)
        for kind in self.ORDER:
            self._scatter(ax, kind)
        self._arrow(ax)
        self._axes(ax)
        return self.style.save(fig, self.NAME)
