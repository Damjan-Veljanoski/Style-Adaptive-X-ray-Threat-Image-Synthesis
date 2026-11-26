"""Create the shared pairing file and render synthetic training sets (D-017).

Usage (from the repo root):
    python scripts/make_synthetic.py pairings                     # data/synth/pairings.csv
    python scripts/make_synthetic.py render multiplicative        # data/synth/multiplicative/  (experiment B)
    python scripts/make_synthetic.py render alpha --limit 200     # data/synth/alpha/  (figures only)
    python scripts/make_synthetic.py render rwsc --weights runs/rwsc/<run>/weights/last.pt   # experiment C
    python scripts/make_synthetic.py render concat --weights runs/rwsc/<run>/weights/last.pt # experiment D
    python scripts/make_synthetic.py render multiplicative --calibration configs/calibration.yaml \
        --out multiplicative_cal                                  # experiment B+ (calibrated items, D-021/D-022)
`render` overwrites data/synth/<method> unless --out names another folder: always pass --out for a new set.

Each set has images/*.png, labels/*.txt (YOLO, from the transformed mask), meta.csv (item,
background, box, scale, position, overlap density) and data.yaml (real train + this set).
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xray_tip import synthesis as S  # noqa: E402


def background_pool(real_dir: Path) -> list[str]:
    pool = [l for l in (real_dir / "splits" / "backgrounds_train.txt").read_text().splitlines() if l.strip()]
    used = set((real_dir / "splits" / "train.txt").read_text().split())
    return [p for p in pool if Path(p).name not in used]


def cmd_pairings(cfg: dict) -> None:
    real = ROOT / cfg["real_yolo_dir"]
    items = S.load_items()
    pool = background_pool(real)
    sizes = S.real_long_sides(real / "labels" / "train", real / "images" / "train")
    print(f"items { {c: sum(i.cls == c for i in items) for c in S.CLASSES} }, background pool {len(pool)}, "
          f"real box long-side medians { {c: round(float(np.median(v)), 1) for c, v in sizes.items()} }")
    rows = S.make_pairings(items, pool, cfg["n_per_class"], sizes, cfg["seed"], tuple(cfg["scale_range"]),
                           cfg["min_inside"])
    S.save_pairings(rows, ROOT / cfg["pairings"])
    print(f"wrote {len(rows)} pairings to {cfg['pairings']}")


def cmd_render(cfg: dict, method: str, weights: str | None, out_name: str | None, limit: int | None,
               calibration: str | None = None) -> None:
    real = ROOT / cfg["real_yolo_dir"]
    out = ROOT / "data" / "synth" / (out_name or method)
    (out / "images").mkdir(parents=True, exist_ok=True)
    (out / "labels").mkdir(parents=True, exist_ok=True)
    calib = S.load_calibration(calibration)  # None = raw items (the original B, C, D sets)
    if calib is not None:
        (out / "calibration.yaml").write_text(Path(calibration).read_text())  # exact exponents used for this set
    items = {i.instance_id: i for i in S.load_items()}
    pairs = S.load_pairings(ROOT / cfg["pairings"])[:limit]
    fuser = None
    if method in ("rwsc", "concat"):
        from xray_tip.rwsc import Fuser
        fuser = Fuser(weights)
        # the network must see the items it was trained on: calibrated weights need --calibration and vice versa
        assert fuser.calibration == calib, (f"calibration mismatch: weights trained with {fuser.calibration}, "
                                            f"render called with {calib}")
    meta = []
    for k, p in enumerate(pairs):
        bag, item, alpha, box = S.place(p, items, calib)
        img = fuser(bag, item, alpha) if fuser else S.blend(bag, item, alpha, method)
        H, W = bag.shape[:2]
        cv2.imwrite(str(out / "images" / f"{p['sample_id']}.png"), img)
        (out / "labels" / f"{p['sample_id']}.txt").write_text(S.yolo_line(p["cls"], box, W, H))
        meta.append({**p, "method": method, "box_x0": box[0], "box_y0": box[1], "box_x1": box[2],
                     "box_y1": box[3], "img_w": W, "img_h": H,
                     "overlap_density": round(S.overlap_density(bag, alpha), 4)})
        if (k + 1) % 500 == 0:
            print(f"{k + 1}/{len(pairs)}", flush=True)
    with open(out / "meta.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(meta[0].keys()))
        w.writeheader()
        w.writerows(meta)
    S.write_dataset(out, real)
    print(f"rendered {len(meta)} images to {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["pairings", "render"])
    ap.add_argument("method", nargs="?", default="multiplicative",
                    choices=["multiplicative", "multiplicative_noise", "alpha", "rwsc", "concat"])
    ap.add_argument("--weights")
    ap.add_argument("--out", help="output folder under data/synth (default: method name)")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--calibration", help="item exponents (configs/calibration.yaml, D-021); omit for raw items")
    ap.add_argument("--config", default=str(ROOT / "configs" / "synthesis.yaml"))
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    if a.command == "pairings":
        cmd_pairings(cfg)
    else:
        cmd_render(cfg, a.method, a.weights, a.out, a.limit, a.calibration)
