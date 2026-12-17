# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from evaluation.scientific_palette import ScientificPalette


class FigureStyle:
    COLUMN_WIDTH = 3.5
    DOUBLE_WIDTH = 7.16
    PNG_DPI = 300
    RC = {
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "Times New Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "legend.frameon": False,
        "axes.linewidth": 0.6,
        "axes.edgecolor": ScientificPalette.TEXT_MUTED,
        "axes.labelcolor": ScientificPalette.TEXT_PRIMARY,
        "text.color": ScientificPalette.TEXT_PRIMARY,
        "xtick.color": ScientificPalette.TEXT_MUTED,
        "ytick.color": ScientificPalette.TEXT_MUTED,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "grid.color": ScientificPalette.GRID,
        "grid.linewidth": 0.5,
        "axes.axisbelow": True,
        "axes.grid.axis": "y",
        "hatch.linewidth": 0.5,
        "lines.linewidth": 1.2,
        "lines.markersize": 4,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.dpi": 300,
        "figure.dpi": 150,
    }

    def __init__(self, out_dir: Path = None):
        self.out_dir = out_dir or Path(__file__).parent / "figures"
        self.out_dir.mkdir(exist_ok=True, parents=True)

    def apply(self) -> None:
        sns.set_theme(context="paper", style="whitegrid", rc=self.RC)

    def figure(self, width: float = 3.5, height: float = 2.4):
        fig, ax = plt.subplots(figsize=(width, height), layout="constrained")
        sns.despine(ax=ax)
        return fig, ax

    def save(self, fig, name: str) -> list:
        paths = [self.out_dir / f"{name}.pdf", self.out_dir / f"{name}.png"]
        for path in paths:
            fig.savefig(path, dpi=self.PNG_DPI)
        plt.close(fig)
        return paths
