"""Where do real test knives go? For each ground-truth box, the class of the highest-scoring
prediction with IoU >= 0.5 and score >= 0.25, or "missed".

Usage (from the repo root):
    python scripts/knife_confusion.py expA_real_only expB_multiplicative
"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image
R = Path("data/pidray_yolo")
NAMES = ["knife", "wrench", "scissors"]
def iou(a, b):
    ax1, ay1, ax2, ay2 = a[0], a[1], a[0] + a[2], a[1] + a[3]
    bx1, by1, bx2, by2 = b[0], b[1], b[0] + b[2], b[1] + b[3]
    iw, ih = max(0, min(ax2, bx2) - max(ax1, bx1)), max(0, min(ay2, by2) - max(ay1, by1))
    i = iw * ih
    return i / (a[2] * a[3] + b[2] * b[3] - i + 1e-9)
for split in ["test_easy", "test_hard", "test_hidden"]:
    gts = {}
    for lf in (R / "labels" / split).glob("*.txt"):
        rows = [l.split() for l in lf.read_text().splitlines() if l.strip()]
        if not rows: continue
        W, H = Image.open(R / "images" / split / (lf.stem + ".png")).size
        gts[lf.stem] = [(int(c), [(float(x) - float(w) / 2) * W, (float(y) - float(h) / 2) * H, float(w) * W, float(h) * H]) for c, x, y, w, h in rows]
    for run in sys.argv[1:]:
        preds = defaultdict(list)
        for p in json.load(open(f"runs/detect/{run}/eval/{split}/predictions.json")):
            if p["score"] >= 0.25: preds[p["image_id"]].append(p)
        cm = Counter()
        for img, g in gts.items():
            for c, b in g:
                cand = [p for p in preds[img] if iou(b, p["bbox"]) >= 0.5]
                cm[(NAMES[c], NAMES[max(cand, key=lambda p: p["score"])["category_id"] - 1] if cand else "missed")] += 1
        print(split, run, {k: {t: cm[(k, t)] for t in NAMES + ["missed"]} for k in ["knife"]})
