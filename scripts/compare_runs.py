"""Compare detector experiments: per-split, per-class metric tables and a bar chart.

Usage (from the repo root):
    python scripts/compare_runs.py expA_real_only expB_multiplicative [expC_rwsc ...]
Writes runs/analysis/comparison.md, comparison.csv and comparison_<metric>.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "analysis"
SPLITS = ["test_easy", "test_hard", "test_hidden"]
CLASSES = ["all", "knife", "wrench", "scissors"]


def main(runs: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    frames = []
    for r in runs:
        df = pd.read_csv(ROOT / "runs" / "detect" / r / "test_metrics.csv")
        df["run"] = r
        frames.append(df)
    df = pd.concat(frames)
    df.to_csv(OUT / "comparison.csv", index=False)
    base = runs[0]
    lines = [f"# Detector comparison\n", f"Baseline: `{base}`. Differences are against the baseline.\n"]
    for metric in ["mAP50-95", "mAP50", "precision", "recall"]:
        lines.append(f"\n## {metric}\n")
        for split in ["val"] + SPLITS:
            t = df[df.split == split].pivot(index="run", columns="class", values=metric).reindex(index=runs,
                                                                                                columns=CLASSES)
            d = t - t.loc[base]
            show = t.round(4).astype(str) + d.map(lambda v: "" if abs(v) < 5e-5 else f" ({v:+.4f})")
            show.loc[base] = t.loc[base].round(4).astype(str)
            lines += [f"\n**{split}**\n", show.to_markdown(), ""]
        fig, axes = plt.subplots(1, 3, figsize=(15, 3.8), sharey=True)
        for ax, split in zip(axes, SPLITS):
            t = df[df.split == split].pivot(index="run", columns="class", values=metric).reindex(index=runs,
                                                                                                columns=CLASSES)
            x = np.arange(len(CLASSES))
            wdt = 0.8 / len(runs)
            for k, r in enumerate(runs):
                ax.bar(x + k * wdt - 0.4 + wdt / 2, t.loc[r].values, wdt, label=r)
            ax.set_xticks(x, CLASSES)
            ax.set_title(f"{split}: {metric}")
            ax.set_ylim(0, 1)
            ax.grid(axis="y", alpha=0.3)
        axes[0].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(OUT / f"comparison_{metric}.png", dpi=120)
        plt.close(fig)
    (OUT / "comparison.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:40]))


if __name__ == "__main__":
    main(sys.argv[1:])
