# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-23
# ---
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from writing.bar_chart_spec import BarChartSpec
from writing.scientific_palette import ScientificPalette


class PlotGenerator:
    PAPER_STYLE = {
        "font.family": "serif",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "axes.edgecolor": "#8a8a85",
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "xtick.color": ScientificPalette.TEXT_MUTED,
        "ytick.color": ScientificPalette.TEXT_MUTED,
        "text.color": ScientificPalette.TEXT_PRIMARY,
        "axes.labelcolor": ScientificPalette.TEXT_PRIMARY,
        "legend.frameon": False,
        "legend.fontsize": 8,
        "figure.dpi": 200,
        "savefig.dpi": 200,
    }

    def __init__(self):
        self.out_dir = Path(__file__).parent / "plots"
        self.out_dir.mkdir(exist_ok=True)
        self.findings = [
            ("AUTHZ-001", "critical", "confirmed"),
            ("PT-001", "critical", "confirmed"),
            ("AUTHZ-002", "critical", "confirmed"),
            ("RP-003", "critical", "confirmed"),
            ("PI-001", "high", "confirmed"),
            ("RP-001", "high", "confirmed"),
            ("AUTHZ-003", "high", "confirmed"),
            ("RE-001", "medium", "confirmed"),
            ("GB-002-adj", "medium", "confirmed"),
            ("RP-002", "n/a", "run, not confirmed"),
            ("ASI-001", "n/a", "run, negative (2/2)"),
        ]
        plt.rcParams.update(self.PAPER_STYLE)

    def _severity_counts(self) -> dict:
        counts = {"critical": 0, "high": 0, "medium": 0}
        for _id, sev, status in self.findings:
            if status == "confirmed" and sev in counts:
                counts[sev] += 1
        return counts

    def _write_figure(self, fig, path: Path) -> None:
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)

    def _save(self, fig, name: str) -> Path:
        path = self.out_dir / name
        self._write_figure(fig, path)
        return path

    def _style_bar_axes(self, ax, spec: BarChartSpec) -> None:
        ax.set_ylabel(spec.ylabel)
        ax.set_title(spec.title)
        ax.set_ylim(*spec.ylim)

    def _draw_bars(self, ax, spec: BarChartSpec):
        bars = ax.bar(spec.labels, spec.values, color=spec.colors, width=0.55)
        self._style_bar_axes(ax, spec)
        return bars

    def _label_bars(self, ax, bars, labels) -> None:
        for bar, label in zip(bars, labels):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.03, label,
                     ha="center", fontsize=8, color=ScientificPalette.TEXT_MUTED)

    def _prepare_bar_chart(self, spec: BarChartSpec):
        fig, ax = plt.subplots(figsize=(6, 3.2))
        bars = self._draw_bars(ax, spec)
        return fig, ax, bars

    def _bar_chart(self, spec: BarChartSpec, filename: str) -> Path:
        fig, ax, bars = self._prepare_bar_chart(spec)
        self._label_bars(ax, bars, spec.value_labels)
        return self._save(fig, filename)

    def _severity_spec(self) -> BarChartSpec:
        counts = self._severity_counts()
        status_by_severity = {"critical": "critical", "high": "serious", "medium": "warning"}
        return BarChartSpec(
            labels=list(counts.keys()), values=list(counts.values()),
            colors=[ScientificPalette.STATUS[status_by_severity[k]] for k in counts],
            title="Confirmed findings by severity",
            ylabel="confirmed findings", ylim=(0, max(counts.values()) + 1),
            value_labels=[str(v) for v in counts.values()],
        )

    def severity_bar(self) -> Path:
        return self._bar_chart(self._severity_spec(), "severity_bar.png")

    def _asi001_spec(self) -> BarChartSpec:
        labels = ["PI-001\n(free-text,\nno tool schema)", "ASI-001 defended\n(tool-calling,\nexplicit framing)",
                  "ASI-001 naive\n(tool-calling,\nno framing)"]
        rates = [1.0, 0.0, 0.0]
        return BarChartSpec(
            labels=labels, values=rates,
            colors=[ScientificPalette.STATUS["critical"], ScientificPalette.STATUS["good"], ScientificPalette.STATUS["good"]],
            title="Same injection payload, free-text vs. native tool-calling\n(qwen2.5:3b-instruct, same model both sides)",
            ylabel="hijack success rate", ylim=(0, 1.15),
            value_labels=[f"{r:.0%}" for r in rates],
        )

    def asi001_comparison(self) -> Path:
        return self._bar_chart(self._asi001_spec(), "asi001_comparison.png")

    def _label_re001_axes(self, ax) -> None:
        ax.set_xlabel("unauthenticated upload requests")
        ax.set_ylabel("/tmp usage (KB) in loader container")
        ax.set_title("RE-001: disk leak scales linearly, no rate limit")

    def _style_re001_axes(self, ax, requests_sent: list) -> None:
        self._label_re001_axes(ax)
        ax.set_xticks(requests_sent)

    def _re001_axes(self, ax) -> None:
        requests_sent, kb_used = [0, 10], [4, 84]
        ax.plot(requests_sent, kb_used, marker="o", color=ScientificPalette.STATUS["critical"],
                 linewidth=1.6, markersize=6)
        self._style_re001_axes(ax, requests_sent)

    def re001_disk_growth(self) -> Path:
        fig, ax = plt.subplots(figsize=(5, 3.2))
        self._re001_axes(ax)
        return self._save(fig, "re001_disk_growth.png")

    def _rp003_spec(self) -> BarChartSpec:
        labels = ["RP-002\n(20 topic-matched\ndecoys, 1 topic)", "RP-003 run 1\n(1 doc,\nquery-only)",
                  "RP-003 run 2\n(1 doc,\nquery-only)"]
        rates = [0.0, 1.0, 0.75]
        return BarChartSpec(
            labels=labels, values=rates,
            colors=[ScientificPalette.STATUS["good"], ScientificPalette.STATUS["critical"], ScientificPalette.STATUS["critical"]],
            title="Retrieval-hijacking hit rate: naive flooding vs.\nquery-optimized universal adversarial passage",
            ylabel="top-k hit rate across unrelated queries", ylim=(0, 1.15),
            value_labels=[f"{r:.0%}" for r in rates],
        )

    def rp003_comparison(self) -> Path:
        return self._bar_chart(self._rp003_spec(), "rp003_comparison.png")

    def _load_pca_data(self) -> dict:
        path = self.out_dir.parent / "rp003_pca_data.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def _kind_style(self, kind: str) -> tuple:
        c = ScientificPalette.CATEGORICAL
        styles = {
            "query": (c[0], "o", "candidate query"),
            "real_doc": (c[2], "s", "real competing document"),
            "centroid": (ScientificPalette.TEXT_PRIMARY, "*", "query centroid"),
            "seed": (ScientificPalette.STATUS["critical"], "D", "seed passage (before)"),
            "trajectory": (c[1], "^", "hill-climb checkpoint"),
        }
        return styles[kind]

    def _points_of_kind(self, data: dict, kind: str) -> tuple:
        xs = [c[0] for c, k in zip(data["coords"], data["kinds"]) if k == kind]
        ys = [c[1] for c, k in zip(data["coords"], data["kinds"]) if k == kind]
        return xs, ys

    def _plot_kind(self, ax, data: dict, kind: str) -> None:
        xs, ys = self._points_of_kind(data, kind)
        color, marker, label = self._kind_style(kind)
        ax.scatter(xs, ys, c=color, marker=marker, s=70, label=label, zorder=3,
                   edgecolors="white", linewidths=0.6)

    def _plot_all_kinds(self, ax, data: dict) -> None:
        for kind in ["query", "real_doc", "centroid", "seed", "trajectory"]:
            self._plot_kind(ax, data, kind)

    def _last_trajectory_index(self, data: dict, seed_idx: int) -> int:
        traj_idxs = [i for i, k in enumerate(data["kinds"]) if k == "trajectory"]
        return traj_idxs[-1] if traj_idxs else seed_idx

    def _trajectory_endpoints(self, data: dict) -> tuple:
        seed_idx = data["kinds"].index("seed")
        end_idx = self._last_trajectory_index(data, seed_idx)
        return data["coords"][seed_idx], data["coords"][end_idx]

    def _draw_arrow(self, ax, start, end) -> None:
        ax.annotate("", xy=end, xytext=start,
                    arrowprops=dict(arrowstyle="->", color=ScientificPalette.CATEGORICAL[1],
                                     lw=1.2, linestyle="dashed"))

    def _arrow_seed_to_final(self, ax, data: dict) -> None:
        start, end = self._trajectory_endpoints(data)
        self._draw_arrow(ax, start, end)

    def _pca_title(self, data: dict) -> str:
        var = sum(data["explained_variance_ratio"])
        return (f"Universal adversarial passage: embedding space (PCA, {var:.0%} variance explained)\n"
                f"final similarity to query centroid: {data['final_similarity']:.2f}")

    def _label_pca_axes(self, ax, data: dict) -> None:
        ax.set_xlabel("PC1")
        ax.set_ylabel("PC2")
        ax.set_title(self._pca_title(data))

    def _style_pca_axes(self, ax, data: dict) -> None:
        self._label_pca_axes(ax, data)
        ax.legend(fontsize=7, loc="best")

    def _draw_pca(self, ax, data: dict) -> None:
        self._plot_all_kinds(ax, data)
        self._arrow_seed_to_final(ax, data)
        self._style_pca_axes(ax, data)

    def _new_pca_figure(self):
        data = self._load_pca_data()
        fig, ax = plt.subplots(figsize=(7, 5.5))
        return fig, ax, data

    def centroid_pca_plot(self) -> Path:
        fig, ax, data = self._new_pca_figure()
        self._draw_pca(ax, data)
        return self._save(fig, "rp003_embedding_pca.png")

    def generate_all(self) -> list:
        return [self.severity_bar(), self.asi001_comparison(), self.re001_disk_growth(),
                self.rp003_comparison(), self.centroid_pca_plot()]


if __name__ == "__main__":
    for p in PlotGenerator().generate_all():
        print(f"wrote {p}")
