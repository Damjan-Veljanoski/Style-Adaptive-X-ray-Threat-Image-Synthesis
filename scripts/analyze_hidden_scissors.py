"""Why do scissors on test_hidden score lower with synthetic data than with real data only?

For every ground-truth scissors box of a test split and every run: the class of the highest-scoring
prediction with IoU >= 0.5 and score >= 0.25, or "missed" (the rule of knife_confusion.py). Scissors that
the baseline run finds and another run does not are "lost"; the reverse are "gained". The script compares
the size (box long side, pixels) and the occlusion (mean darkness of the box region, 0 = empty, 1 = black)
of lost, gained and always-found scissors and saves a gallery of lost ones.

This is a reporting analysis of finished runs on a test set. Nothing is tuned on it (D-005).

Usage (from the repo root; the first run is the baseline):
    python scripts/analyze_hidden_scissors.py expA_real_only expB_multiplicative expBp_multcal expC_rwsc_v3 expD_concat_v3
Writes runs/analysis/hidden_scissors.md / .csv and hidden_scissors_lost_<run>.jpg.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "analysis"
REAL = ROOT / "data" / "pidray_yolo"
NAMES = ["knife", "wrench", "scissors"]


def iou(a, b) -> float:
    """IoU of two boxes given as (x, y, w, h)."""
    iw = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    inter = iw * ih
    return inter / (a[2] * a[3] + b[2] * b[3] - inter + 1e-9)


def ground_truth(split: str, cls: str) -> pd.DataFrame:
    """Every ground-truth box of a class in a split, with its size and the darkness of the box region."""
    rows = []
    for lf in sorted((REAL / "labels" / split).glob("*.txt")):
        lines = [l.split() for l in lf.read_text().splitlines() if l.strip()]
        if not any(int(l[0]) == NAMES.index(cls) for l in lines):
            continue
        img = cv2.imread(str(REAL / "images" / split / f"{lf.stem}.png"))
        H, W = img.shape[:2]
        grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        for k, (c, x, y, w, h) in enumerate(lines):
            if int(c) != NAMES.index(cls):
                continue
            box = [(float(x) - float(w) / 2) * W, (float(y) - float(h) / 2) * H, float(w) * W, float(h) * H]
            x0, y0 = max(int(box[0]), 0), max(int(box[1]), 0)
            region = grey[y0:int(box[1] + box[3]) + 1, x0:int(box[0] + box[2]) + 1]
            rows.append({"image": lf.stem, "k": k, "box": box, "long_side": max(box[2], box[3]),
                         "area_share": box[2] * box[3] / (W * H), "darkness": float(1 - region.mean()),
                         "n_objects": len(lines)})
    return pd.DataFrame(rows)


def outcomes(gt: pd.DataFrame, run: str, split: str, thr: float = 0.25) -> list[str]:
    """Predicted class (or "missed") for every ground-truth row."""
    preds = defaultdict(list)
    for p in json.load(open(ROOT / "runs" / "detect" / run / "eval" / split / "predictions.json")):
        if p["score"] >= thr:
            preds[p["image_id"]].append(p)
    out = []
    for r in gt.itertuples():
        cand = [p for p in preds[r.image] if iou(r.box, p["bbox"]) >= 0.5]
        out.append(NAMES[max(cand, key=lambda p: p["score"])["category_id"] - 1] if cand else "missed")
    return out


def gallery(gt: pd.DataFrame, rows: pd.DataFrame, split: str, path: Path, n: int = 12) -> None:
    """Crops of the first `n` ground-truth boxes in `rows` (green box), tiled."""
    tiles = []
    for r in rows.head(n).itertuples():
        img = cv2.imread(str(REAL / "images" / split / f"{r.image}.png"))
        x, y, w, h = [int(v) for v in r.box]
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 170, 0), 2)
        m = 40
        c = img[max(y - m, 0):y + h + m, max(x - m, 0):x + w + m]
        s = min(260 / c.shape[1], 220 / c.shape[0])
        c = cv2.resize(c, None, fx=s, fy=s)
        t = np.full((240, 260, 3), 255, np.uint8)
        t[:c.shape[0], :c.shape[1]] = c
        cv2.putText(t, f"{r.image} side {r.long_side:.0f} dark {r.darkness:.2f}", (3, 235), cv2.FONT_HERSHEY_SIMPLEX,
                    0.38, (0, 0, 0), 1)
        tiles.append(t)
    if not tiles:
        return
    tiles += [np.full_like(tiles[0], 255)] * (-len(tiles) % 4)
    cv2.imwrite(str(path), np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]),
                [cv2.IMWRITE_JPEG_QUALITY, 90])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+", help="detector runs; the first is the baseline")
    ap.add_argument("--split", default="test_hidden")
    ap.add_argument("--cls", default="scissors")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    gt = ground_truth(a.split, a.cls)
    for run in a.runs:
        gt[run] = outcomes(gt, run, a.split)
    base = a.runs[0]
    gt.drop(columns="box").to_csv(OUT / f"hidden_{a.cls}.csv", index=False)
    med = lambda t: f"{t.long_side.median():.0f} px / {t.darkness.median():.2f} / {t.n_objects.median():.0f}" if len(t) else "-"  # noqa: E731
    lines = [f"# Real {a.cls} on {a.split}: found, lost and gained per run", "",
             f"{len(gt)} ground-truth boxes. Outcome = class of the best prediction with IoU >= 0.5 and score >= 0.25, "
             f"or missed. Lost / gained are relative to `{base}`. Medians are long side / darkness of the box region "
             "(0 empty, 1 black) / labelled objects in the image.", "",
             "| run | found | as knife | as wrench | missed | lost vs baseline | gained vs baseline | medians: all found | medians: lost | medians: gained |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for run in a.runs:
        found = gt[run] == a.cls
        lost, gained = gt[(gt[base] == a.cls) & ~found], gt[(gt[base] != a.cls) & found]
        c = gt[run].value_counts()
        lines.append(f"| `{run}` | {int(found.sum())} | {c.get('knife', 0)} | {c.get('wrench', 0)} | {c.get('missed', 0)} | "
                     f"{len(lost)} | {len(gained)} | {med(gt[found])} | {med(lost)} | {med(gained)} |")
        if run != base:
            gallery(gt, lost.sort_values("long_side"), a.split, OUT / f"hidden_{a.cls}_lost_{run}.jpg")
    never = gt[(gt[a.runs] != a.cls).all(axis=1)]
    lines += ["", f"Never found by any run: {len(never)} (medians {med(never)}). All boxes: medians {med(gt)}.", "",
              "## Size terciles: share found per run", ""]
    gt["size_bin"] = pd.qcut(gt.long_side, 3, labels=["small", "medium", "large"])
    gt["dark_bin"] = pd.qcut(gt.darkness, 3, labels=["light", "medium", "dark"])
    for col, title in [("size_bin", None), ("dark_bin", "## Darkness terciles: share found per run")]:
        if title:
            lines += ["", title, ""]
        t = pd.DataFrame({run: gt.groupby(col, observed=True)[run].apply(lambda s: (s == a.cls).mean()) for run in a.runs})
        t.insert(0, "n", gt.groupby(col, observed=True).size())
        lines += [t.round(3).to_markdown()]
    (OUT / f"hidden_{a.cls}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
