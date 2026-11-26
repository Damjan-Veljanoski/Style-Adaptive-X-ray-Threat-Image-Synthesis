"""Fit the per-class, per-channel item exponents that bring lab items to PIDray's rendering (D-021, L-003).

For each class and each of R, G, B the exponent k is chosen on a grid so that the channel's values on
composite item pixels, bag * (item / 255) ** k, are closest (1-D Wasserstein distance, in grey levels) to
the same channel on real PIDray item-mask pixels. Channels are independent, so this is nine 1-D searches.

Data (train split only, D-005): 300 pairings per class from data/synth/pairings.csv (their backgrounds are
train-split images) and 300 real instances per class from pidray/annotations/xray_train.json, restricted to
the images of our own train split (data/pidray_yolo/splits/train.txt), so no validation image is used.

Usage (from the repo root):
    python scripts/fit_item_calibration.py            # writes configs/calibration.yaml
    python scripts/fit_item_calibration.py --grid 0.5 0.75 0.9 1.0 1.1 1.25 --tag below1   # side check (L-018)
Also writes runs/analysis/calibration_fit.csv (distance and dark / mid / bright pixel shares for every k,
and the shares of the real pixels) and calibration_fit.png.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xray_tip import synthesis as S  # noqa: E402

OUT = ROOT / "runs" / "analysis"
CLASSES = S.CLASSES
PIDRAY_NAMES = {"knife": "Knife", "wrench": "Wrench", "scissors": "Scissors"}
GRID = [round(1.0 + 0.25 * i, 2) for i in range(13)]  # 1.0, 1.25, ..., 4.0
CHANNELS = ["b", "g", "r"]  # OpenCV order


def channel_hist(px: np.ndarray) -> np.ndarray:
    """256-bin counts per channel of an (N, 3) uint8 pixel array -> (3, 256)."""
    return np.stack([np.bincount(px[:, c], minlength=256) for c in range(3)]).astype(np.float64)


def wasserstein(h1: np.ndarray, h2: np.ndarray) -> float:
    """1-D Wasserstein distance between two grey-level histograms (counts), in grey levels:
    the area between the two cumulative distributions."""
    return float(np.abs(np.cumsum(h1 / h1.sum()) - np.cumsum(h2 / h2.sum())).sum())


def band_shares(h: np.ndarray) -> dict:
    """Share of pixels below 60, from 60 to 199, and from 200 up (shows the shape, e.g. a bimodal distribution)."""
    h = h / h.sum()
    return {"share_dark": round(float(h[:60].sum()), 3), "share_mid": round(float(h[60:200].sum()), 3),
            "share_bright": round(float(h[200:].sum()), 3)}


def real_histograms(n: int, seed: int) -> dict[str, np.ndarray]:
    """Channel histograms of real item-mask pixels, `n` instances per class from our train split."""
    d = json.loads((ROOT / "pidray" / "annotations" / "xray_train.json").read_text())
    cats = {c["id"]: c["name"] for c in d["categories"]}
    ims = {i["id"]: i for i in d["images"]}
    ours = set((ROOT / "data" / "pidray_yolo" / "splits" / "train.txt").read_text().split())
    rng = random.Random(seed)
    out = {}
    for cls in CLASSES:
        anns = [a for a in d["annotations"] if cats[a["category_id"]] == PIDRAY_NAMES[cls] and a["segmentation"]
                and ims[a["image_id"]]["file_name"] in ours]
        h = np.zeros((3, 256))
        for a in rng.sample(anns, n):
            img = cv2.imread(str(ROOT / "pidray" / "train" / ims[a["image_id"]]["file_name"]))
            m = np.zeros(img.shape[:2], np.uint8)
            for poly in a["segmentation"]:
                cv2.fillPoly(m, [np.round(np.array(poly).reshape(-1, 2)).astype(np.int32)], 1)
            h += channel_hist(img[m > 0])
        out[cls] = h
    return out


def composite_histograms(n: int, seed: int) -> dict[str, dict[float, np.ndarray]]:
    """Channel histograms of composite item pixels for every exponent on the grid, `n` pairings per class.
    Uses the same calibrate_item and blend as the renderer, so the fit sees exactly what B+ will contain."""
    items = {i.instance_id: i for i in S.load_items()}
    pairs = S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")
    rng = random.Random(seed)
    out = {}
    for cls in CLASSES:
        hs = {k: np.zeros((3, 256)) for k in GRID}
        for p in rng.sample([q for q in pairs if q["cls"] == cls], n):
            bag, item, alpha, _ = S.place(p, items)
            m = alpha >= 0.5
            for k in GRID:
                comp = S.blend(bag, S.calibrate_item(item, (k, k, k)), alpha, "multiplicative")
                hs[k] += channel_hist(comp[m])
        out[cls] = hs
        print(f"{cls}: composites done", flush=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=300, help="pairings and real instances per class")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "configs" / "calibration.yaml"))
    ap.add_argument("--grid", type=float, nargs="+",
                    help="check other exponents (e.g. below 1): writes runs/analysis/calibration_fit_<tag>.csv only")
    ap.add_argument("--tag", default="check")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.grid:
        GRID[:] = a.grid
    real = real_histograms(a.n, a.seed)
    comp = composite_histograms(a.n, a.seed)
    rows = [{"class": cls, "channel": ch, "k": k, "wasserstein": round(wasserstein(comp[cls][k][c], real[cls][c]), 3),
             **band_shares(comp[cls][k][c])}
            for cls in CLASSES for c, ch in enumerate(CHANNELS) for k in GRID]
    rows += [{"class": cls, "channel": ch, "k": "real", "wasserstein": 0.0, **band_shares(real[cls][c])}
             for cls in CLASSES for c, ch in enumerate(CHANNELS)]
    df = pd.DataFrame(rows)
    if a.grid:  # a side check: no config, no plot
        df.to_csv(OUT / f"calibration_fit_{a.tag}.csv", index=False)
        print(df.to_string(index=False))
        return
    df.to_csv(OUT / "calibration_fit.csv", index=False)
    df = df[df.k != "real"].astype({"k": float})

    best = {cls: {} for cls in CLASSES}
    before, after = {cls: {} for cls in CLASSES}, {cls: {} for cls in CLASSES}
    for (cls, ch), g in df.groupby(["class", "channel"]):
        r = g.loc[g.wasserstein.idxmin()]
        best[cls][ch], after[cls][ch] = float(r.k), float(r.wasserstein)
        before[cls][ch] = float(g[g.k == 1.0].wasserstein.iloc[0])
    order = lambda d: {cls: {ch: d[cls][ch] for ch in ["r", "g", "b"]} for cls in CLASSES}  # noqa: E731
    cfg = {"exponents": order(best), "wasserstein_before": order(before), "wasserstein_after": order(after),
           "fit": {"grid": GRID, "n_per_class": a.n, "seed": a.seed, "real": "PIDray train split (our split, no val)",
                   "pairings": "data/synth/pairings.csv"}}
    head = ("# Item exponents per class and R/G/B channel (D-021): item' = 255 * (item / 255) ** k.\n"
            "# Generated by scripts/fit_item_calibration.py; do not edit by hand. Distances in grey levels.\n")
    Path(a.out).write_text(head + yaml.safe_dump(cfg, sort_keys=False))

    fig, axes = plt.subplots(1, 3, figsize=(14, 3.8), sharey=True)
    for ax, cls in zip(axes, CLASSES):
        for ch, col in zip(["r", "g", "b"], ["tab:red", "tab:green", "tab:blue"]):
            g = df[(df["class"] == cls) & (df.channel == ch)]
            ax.plot(g.k, g.wasserstein, "o-", color=col, label=f"{ch.upper()} (best k = {best[cls][ch]:g})")
            ax.axvline(best[cls][ch], color=col, ls=":", lw=1)
        ax.set_title(f"{cls}: composite vs real item pixels")
        ax.set_xlabel("item exponent k")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    axes[0].set_ylabel("1-D Wasserstein distance (grey levels)")
    fig.tight_layout()
    fig.savefig(OUT / "calibration_fit.png", dpi=120)
    plt.close(fig)

    print(df.pivot_table(index=["class", "channel"], columns="k", values="wasserstein").round(1).to_string())
    print(yaml.safe_dump({"exponents": cfg["exponents"], "before": cfg["wasserstein_before"],
                          "after": cfg["wasserstein_after"]}, sort_keys=False))
    edge = [(c, ch, k) for c in CLASSES for ch, k in best[c].items() if k in (GRID[0], GRID[-1])]
    if edge:
        print("NOTE: exponent on the grid boundary, check before use:", edge)


if __name__ == "__main__":
    main()
