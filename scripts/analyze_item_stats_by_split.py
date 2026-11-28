"""Item-pixel statistics of real PIDray threats per split (our train split and the three official test
sets), next to synthetic sets: do the real test items look like the real train items the calibration was
fitted on?

REPORTING ONLY (D-005). This script reads test images, so it is run only after the generator design and
the calibration are frozen, to help explain finished detector results. Nothing may be tuned on its output;
a change made because of it would be a test-informed change (docs/plans/final_push_agent_brief.md, section 2).

Per class and split, on up to 200 instances (seed 0) with their PIDray instance masks: mean saturation S
and value V, share of bright (V > 200) and dark (V < 40) pixels, high-frequency energy HF (as in
check_synth_quality.py), and the median long side of the box.

Usage (from the repo root):
    python scripts/analyze_item_stats_by_split.py multiplicative multiplicative_cal
Writes runs/analysis/item_stats_by_split.csv / .md.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from xray_tip import synthesis as S  # noqa: E402
from xray_tip.quality import hf_energy, hsv_stats  # noqa: E402

OUT = ROOT / "runs" / "analysis"
CLASSES = S.CLASSES
PIDRAY_NAMES = {"knife": "Knife", "wrench": "Wrench", "scissors": "Scissors"}
SPLITS = {"train (ours)": ("xray_train.json", "train"), "test_easy": ("xray_test_easy.json", "easy"),
          "test_hard": ("xray_test_hard.json", "hard"), "test_hidden": ("xray_test_hidden.json", "hidden")}


def real_rows(n: int, seed: int) -> list[dict]:
    """Statistics of real instances per split and class."""
    ours = set((ROOT / "data" / "pidray_yolo" / "splits" / "train.txt").read_text().split())
    rows = []
    for split, (ann_file, folder) in SPLITS.items():
        d = json.loads((ROOT / "pidray" / "annotations" / ann_file).read_text())
        cats = {c["id"]: c["name"] for c in d["categories"]}
        ims = {i["id"]: i for i in d["images"]}
        rng = random.Random(seed)
        for cls in CLASSES:
            anns = [a for a in d["annotations"] if cats[a["category_id"]] == PIDRAY_NAMES[cls] and a["segmentation"]
                    and (folder != "train" or ims[a["image_id"]]["file_name"] in ours)]
            px, hfs, sides = [], [], []
            for a in rng.sample(anns, min(n, len(anns))):
                img = cv2.imread(str(ROOT / "pidray" / folder / ims[a["image_id"]]["file_name"]))
                m = np.zeros(img.shape[:2], np.uint8)
                for poly in a["segmentation"]:
                    cv2.fillPoly(m, [np.round(np.array(poly).reshape(-1, 2)).astype(np.int32)], 1)
                if m.sum() < 20:
                    continue
                px.append(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[m > 0][::4])
                hfs.append(hf_energy(img, m))
                sides.append(max(a["bbox"][2], a["bbox"][3]))
            rows.append({"cls": cls, "group": f"real {split}", "n": len(px), **hsv_stats(np.concatenate(px)),
                         "HF": np.nanmean(hfs), "long_side_median": float(np.median(sides))})
    return rows


def synth_rows(sets: list[str], n: int, seed: int) -> list[dict]:
    """The same statistics for `n` pairings per class of each synthetic set."""
    items = {i.instance_id: i for i in S.load_items()}
    pairs = S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")
    rng = random.Random(seed)
    sub = {c: rng.sample([p for p in pairs if p["cls"] == c], n) for c in CLASSES}
    rows = []
    for s in sets:
        for cls in CLASSES:
            px, hfs, sides = [], [], []
            for p in sub[cls]:
                _, _, alpha, box = S.place(p, items)
                img = cv2.imread(str(ROOT / "data" / "synth" / s / "images" / f"{p['sample_id']}.png"))
                m = alpha >= 0.5
                px.append(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[m][::2])
                hfs.append(hf_energy(img, m))
                sides.append(max(box[2] - box[0], box[3] - box[1]))
            rows.append({"cls": cls, "group": f"synthetic {s}", "n": len(px), **hsv_stats(np.concatenate(px)),
                         "HF": np.nanmean(hfs), "long_side_median": float(np.median(sides))})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sets", nargs="*", help="synthetic sets under data/synth to list next to the real splits")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(real_rows(a.n, a.seed) + synth_rows(a.sets, min(a.n, 120), a.seed))
    df.round(3).to_csv(OUT / "item_stats_by_split.csv", index=False)
    lines = ["# Real item statistics per split, next to synthetic sets (reporting only, D-005)", "",
             f"Up to {a.n} real instances per class and split (seed {a.seed}); item masks from the PIDray annotations. "
             "S, V = mean saturation / value; bright = share V > 200; dark = share V < 40; HF = high-frequency energy.", ""]
    for cls in CLASSES:
        t = df[df.cls == cls].drop(columns="cls").set_index("group")
        lines += [f"## {cls}", "", t.to_markdown(floatfmt=("", ".0f", ".1f", ".1f", ".3f", ".3f", ".2f", ".0f")), ""]
    (OUT / "item_stats_by_split.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
