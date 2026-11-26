"""How much do two synthetic sets differ pixel by pixel? (Same pairings, so the images are aligned.)

For 300 sampled pairings (seed 0): mean absolute and mean signed difference between each set and the
reference set, inside the item mask and in a ring 1 to 6 px outside it, and the high-frequency energy of the
ring (which shows whether a method leaves a halo around the item). Grey levels, mean over images.

Usage (from the repo root):
    python scripts/compare_sets_pixelwise.py multiplicative_cal rwsc_v3 concat_v3     # first set = reference
Writes runs/analysis/pixelwise_vs_<reference>.csv.
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xray_tip import synthesis as S  # noqa: E402

OUT = ROOT / "runs" / "analysis"


def ring_hf(img: np.ndarray, ring: np.ndarray) -> float:
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return float(np.abs(g - cv2.GaussianBlur(g, (0, 0), 1.0))[ring].mean())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("sets", nargs="+")
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    items = {i.instance_id: i for i in S.load_items()}
    pairs = random.Random(a.seed).sample(S.load_pairings(ROOT / "data" / "synth" / "pairings.csv"), a.n)
    read = lambda s, p: cv2.imread(str(ROOT / "data" / "synth" / s / "images" / f"{p['sample_id']}.png"))  # noqa: E731
    acc = {s: [] for s in [a.reference] + a.sets}
    bag_hf = []
    for p in pairs:
        bag, _, alpha, _ = S.place(p, items)
        m = (alpha >= 0.5).astype(np.uint8)
        ring = (cv2.dilate(m, np.ones((13, 13), np.uint8)) > 0) & ~(cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0)
        ref = read(a.reference, p)
        bag_hf.append(ring_hf(bag, ring))
        acc[a.reference].append((0.0, 0.0, 0.0, ring_hf(ref, ring)))
        for s in a.sets:
            img = read(s, p)
            d = img.astype(np.float32) - ref.astype(np.float32)
            acc[s].append((np.abs(d)[m > 0].mean(), d[m > 0].mean(), np.abs(d)[ring].mean(), ring_hf(img, ring)))
    rows = [{"set": "bag (no item)", "ring_high_freq": float(np.mean(bag_hf))}]
    rows += [{"set": s, "abs_diff_inside": v[0], "signed_diff_inside": v[1], "abs_diff_ring": v[2], "ring_high_freq": v[3]}
             for s, v in ((s, np.mean(np.array(x), axis=0)) for s, x in acc.items())]
    df = pd.DataFrame(rows).round(3)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / f"pixelwise_vs_{a.reference}.csv", index=False)
    print(f"reference: {a.reference}; {a.n} pairings\n" + df.to_string(index=False))


if __name__ == "__main__":
    main()
