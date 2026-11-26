"""Final comparison over detector seeds (D-023): mean +- standard deviation, per-seed values and the
reading rule for every pair of conditions.

Reads the run lists in configs/final_runs.yaml and each run's runs/detect/<run>/test_metrics.csv.
Standard deviation is the sample value (n - 1) over the seeds available for a condition.

Reading rule (stated wherever the comparison is reported): a difference between two conditions is called
"supported" only if their seed ranges (minimum to maximum over seeds) do not overlap; otherwise it is
"inconclusive". With fewer than three seeds on either side the pair is marked "fewer than 3 seeds".

Usage (from the repo root):
    python scripts/compare_seeds.py
Writes runs/analysis/seeds_summary.csv (one row per condition, split, class, metric), seeds_comparison.md
(tables), seeds_pairs.csv (the reading rule per pair) and seeds_mAP50-95.png.
"""
from __future__ import annotations

import argparse
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "analysis"
SPLITS = ["val", "test_easy", "test_hard", "test_hidden"]
CLASSES = ["all", "knife", "wrench", "scissors"]
METRICS = ["mAP50-95", "mAP50", "precision", "recall"]


def hu(v: float, nd: int = 3) -> str:
    """Round half up on the printed decimal value (0.7595 -> '0.760'). The run files store four decimals, so
    plain float formatting would round such ties either way; every table and figure uses this one rule."""
    return str(Decimal(repr(round(float(v), 9))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def load_runs(groups: dict) -> tuple[pd.DataFrame, list[str]]:
    """Long table (condition, seed index, run, split, class, metric values) of every finished run."""
    frames, missing = [], []
    for cond, g in groups.items():
        for k, run in enumerate(g["runs"]):
            path = ROOT / "runs" / "detect" / run / "test_metrics.csv"
            if not path.exists():
                missing.append(run)
                continue
            df = pd.read_csv(path)
            df["condition"], df["seed_index"], df["run"] = cond, k, run
            frames.append(df)
    return (pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()), missing


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    """Mean, sample standard deviation, minimum, maximum and the per-seed values for every cell."""
    rows = []
    for (cond, split, cls), g in df.groupby(["condition", "split", "class"], sort=False):
        g = g.sort_values("seed_index")
        for metric in METRICS:
            v = g[metric].to_numpy(float)
            rows.append({"condition": cond, "split": split, "class": cls, "metric": metric, "n": len(v),
                         "mean": v.mean(), "std": v.std(ddof=1) if len(v) > 1 else np.nan, "min": v.min(),
                         "max": v.max(), "values": " / ".join(hu(x) for x in v)})
    return pd.DataFrame(rows)


def cell(r) -> str:
    """'0.778 +- 0.004' for three seeds, with '(2 seeds)' added for two, '0.778 (1 seed)' for one."""
    if r["n"] == 1:
        return f"{hu(r['mean'])} (1 seed)"
    return f"{hu(r['mean'])} ± {hu(r['std'])}" + ("" if r["n"] >= 3 else f" ({r['n']} seeds)")


def reading_rule(s: pd.DataFrame, pairs: list[list[str]], metric: str = "mAP50-95") -> pd.DataFrame:
    """For each pair (a, b), split and class: difference of means (b - a) and whether the seed ranges overlap."""
    s = s[s.metric == metric].set_index(["condition", "split", "class"])
    rows = []
    for a, b in pairs:
        for split in SPLITS[1:]:
            for cls in CLASSES:
                if (a, split, cls) not in s.index or (b, split, cls) not in s.index:
                    continue
                ra, rb = s.loc[(a, split, cls)], s.loc[(b, split, cls)]
                if min(ra.n, rb.n) < 3:
                    verdict = "fewer than 3 seeds"
                elif rb["min"] > ra["max"]:
                    verdict = f"supported ({b} higher)"
                elif ra["min"] > rb["max"]:
                    verdict = f"supported ({a} higher)"
                else:
                    verdict = "inconclusive"
                rows.append({"pair": f"{a} vs {b}", "split": split, "class": cls, "diff_of_means": rb["mean"] - ra["mean"],
                             f"range_{'a'}": f"{hu(ra['min'])}-{hu(ra['max'])}",
                             f"range_{'b'}": f"{hu(rb['min'])}-{hu(rb['max'])}", "verdict": verdict})
    return pd.DataFrame(rows)


def bar_chart(s: pd.DataFrame, order: list[str], labels: dict, path: Path, metric: str = "mAP50-95") -> None:
    """Mean over seeds with the seed range as error bar and every seed as a dot; one panel per test set."""
    s = s[s.metric == metric]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.2), sharey=True)
    for ax, split in zip(axes, SPLITS[1:]):
        x = np.arange(len(CLASSES))
        wdt = 0.8 / len(order)
        for k, cond in enumerate(order):
            t = s[(s.condition == cond) & (s.split == split)].set_index("class").reindex(CLASSES)
            if t["mean"].isna().all():
                continue
            pos = x + k * wdt - 0.4 + wdt / 2
            ax.bar(pos, t["mean"], wdt, label=labels[cond], yerr=[t["mean"] - t["min"], t["max"] - t["mean"]],
                   capsize=2, error_kw={"lw": 1})
            for p, vals in zip(pos, t["values"]):
                ys = [float(v) for v in str(vals).split(" / ")] if isinstance(vals, str) else []
                ax.plot([p] * len(ys), ys, "k.", ms=3)
        ax.set_xticks(x, CLASSES)
        ax.set_title(f"{split}: {metric} (bar = mean, whisker = seed range)")
        ax.set_ylim(0, 1)
        ax.grid(axis="y", alpha=0.3)
    axes[0].legend(fontsize=7, loc="lower left")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "configs" / "final_runs.yaml"))
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    groups = {**cfg["conditions"], **cfg.get("single_seed", {}), **cfg.get("optional", {})}
    labels = {c: g["label"] for c, g in groups.items()}
    df, missing = load_runs(groups)
    OUT.mkdir(parents=True, exist_ok=True)
    s = summarise(df)
    s.round(6).to_csv(OUT / "seeds_summary.csv", index=False)  # six decimals: rounding the mean twice shifts ties
    pairs = reading_rule(s, cfg["pairs"])
    pairs.round(6).to_csv(OUT / "seeds_pairs.csv", index=False)
    order = [c for c in groups if c in set(s.condition)]

    lines = ["# Final comparison over detector seeds", "",
             "Mean ± sample standard deviation over the seeds available for each condition (seeds 0, 1, 2; D-023). "
             "Reading rule: a difference between two conditions is called supported only if their seed ranges "
             "(minimum to maximum) do not overlap; otherwise it is inconclusive.", "",
             "Runs: " + "; ".join(f"**{c}** = {', '.join(sorted(set(df[df.condition == c].run), key=groups[c]['runs'].index))}"
                                  for c in order), ""]
    if missing:
        lines += [f"Not finished or not run (skipped): {', '.join(missing)}", ""]
    for metric in METRICS:
        lines += [f"## {metric}", ""]
        for split in SPLITS:
            t = s[(s.metric == metric) & (s.split == split)]
            tab = pd.DataFrame({cls: {labels[c]: cell(r) for c in order
                                      for _, r in t[(t.condition == c) & (t["class"] == cls)].iterrows()}
                                for cls in CLASSES}).reindex([labels[c] for c in order])
            lines += [f"**{split}**", "", tab.to_markdown(), ""]
    lines += ["## Per-seed values, mAP50-95 (seed 0 / 1 / 2)", ""]
    for split in SPLITS[1:]:
        t = s[(s.metric == "mAP50-95") & (s.split == split)]
        tab = t.pivot(index="condition", columns="class", values="values").reindex(index=order, columns=CLASSES)
        tab.index = [labels[c] for c in tab.index]
        lines += [f"**{split}**", "", tab.to_markdown(), ""]
    lines += ["## Reading rule per pair (mAP50-95; difference = second minus first)", ""]
    if len(pairs):
        show = pairs.copy()
        show["diff_of_means"] = show["diff_of_means"].map(lambda v: f"{v:+.3f}")
        lines += [show.to_markdown(index=False), ""]
    (OUT / "seeds_comparison.md").write_text("\n".join(lines), encoding="utf-8")
    bar_chart(s, order, labels, OUT / "seeds_mAP50-95.png")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
