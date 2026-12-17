# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
from evaluation.bar_chart_spec import BarChartSpec
from evaluation.scientific_palette import ScientificPalette
from evaluation.wilson_interval import WilsonInterval


class RateBarFigure:
    def __init__(self, style, name: str, spec: BarChartSpec):
        self.style = style
        self.name = name
        self.spec = spec

    def _rates(self) -> list:
        return [h / t for h, t in zip(self.spec.hits, self.spec.trials)]

    def _errors(self) -> list:
        bounds = [WilsonInterval(h, t).bounds() for h, t in zip(self.spec.hits, self.spec.trials)]
        rates = self._rates()
        return [[max(0.0, r - lo) for r, (lo, _) in zip(rates, bounds)], [max(0.0, hi - r) for r, (_, hi) in zip(rates, bounds)]]

    def _bars(self, ax) -> None:
        ax.bar(range(len(self.spec.labels)), self._rates(), width=0.6, color=ScientificPalette.CATEGORICAL[0],
               edgecolor="white", linewidth=0.5, yerr=self._errors(),
               error_kw={"elinewidth": 0.8, "capsize": 2, "ecolor": ScientificPalette.TEXT_PRIMARY})

    def _hatch(self, ax) -> None:
        for bar, hatched in zip(ax.patches, self.spec.hatched):
            bar.set_hatch("////" if hatched else None)

    def _counts(self, ax) -> None:
        for i, (hits, trials) in enumerate(zip(self.spec.hits, self.spec.trials)):
            ax.text(i, 1.04, f"{hits}/{trials}", ha="center", va="bottom", fontsize=7)

    def _yaxis(self, ax) -> None:
        ax.set_ylim(0, 1.15)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_ylabel(self.spec.ylabel)

    def _axes(self, ax) -> None:
        ax.set_xticks(range(len(self.spec.labels)), self.spec.labels, fontsize=6.5)
        self._yaxis(ax)

    def draw(self) -> list:
        fig, ax = self.style.figure(self.style.COLUMN_WIDTH, 2.4)
        self._bars(ax)
        self._hatch(ax)
        self._counts(ax)
        self._axes(ax)
        return self.style.save(fig, self.name)
