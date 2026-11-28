"""Synthesis analysis: scanner-style comparison, FID/KID on item crops, background preservation,
and the side-by-side figure (L-003, D-018). Results go to runs/analysis/.

Usage (from the repo root):
    python scripts/analyze_synthesis.py style  [set ...]   # color histograms: lab items vs real PIDray items vs sets
    python scripts/analyze_synthesis.py fid    set [...]   # FID/KID of item crops vs real PIDray item crops (GPU)
    python scripts/analyze_synthesis.py background --weights W [--name N]   # RWSC background preservation
    python scripts/analyze_synthesis.py panel  --weights W [--concat W2]    # side-by-side figure
Sets are folder names under data/synth (e.g. multiplicative, rwsc, concat). For `fid`, the name
real_vs_real stands for a second, disjoint set of real train crops (a scale for the values).
--tag _v3 writes style_comparison_v3.*, fid_kid_v3.csv, background_preservation_v3.csv and
synthesis_side_by_side_v3.jpg instead of replacing the earlier files. Examples:
    python scripts/analyze_synthesis.py fid real_vs_real multiplicative multiplicative_cal rwsc_v3 --tag _v3
    python scripts/analyze_synthesis.py panel --weights runs/rwsc/rwsc/weights/last.pt --tag _v3 \
        --calibration configs/calibration.yaml --more "RWSC v3 (C3)=runs/rwsc/rwsc_v3/weights/last.pt"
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xray_tip import synthesis as S  # noqa: E402
from xray_tip.paths import pick_device  # noqa: E402

OUT = ROOT / "runs" / "analysis"
CLASSES = S.CLASSES
PIDRAY_NAMES = {"knife": "Knife", "wrench": "Wrench", "scissors": "Scissors"}


# ----------------------------------------------------------------------------- pixel samples

def real_item_pixels(n_per_class: int = 300, seed: int = 0) -> dict[str, np.ndarray]:
    """HSV pixels inside the PIDray instance masks of real threats (train split only)."""
    d = json.loads((ROOT / "pidray" / "annotations" / "xray_train.json").read_text())
    cats = {c["id"]: c["name"] for c in d["categories"]}
    ims = {i["id"]: i for i in d["images"]}
    rng = random.Random(seed)
    out = {}
    for cls in CLASSES:
        anns = [a for a in d["annotations"] if cats[a["category_id"]] == PIDRAY_NAMES[cls] and a["segmentation"]]
        px = []
        for a in rng.sample(anns, min(n_per_class, len(anns))):
            im = ims[a["image_id"]]
            img = cv2.imread(str(ROOT / "pidray" / "train" / im["file_name"]))
            m = np.zeros(img.shape[:2], np.uint8)
            for poly in a["segmentation"]:
                cv2.fillPoly(m, [np.round(np.array(poly).reshape(-1, 2)).astype(np.int32)], 1)
            px.append(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[m > 0][::4])
        out[cls] = np.concatenate(px)
    return out


def lab_item_pixels() -> dict[str, np.ndarray]:
    items = S.load_items()
    return {c: np.concatenate([cv2.cvtColor(i.image, cv2.COLOR_BGR2HSV)[i.mask > 0] for i in items if i.cls == c])
            for c in CLASSES}


def synth_item_pixels(set_name: str, n_per_class: int = 300, seed: int = 0) -> dict[str, np.ndarray]:
    """HSV pixels inside the inserted item mask of a synthetic set."""
    meta = pd.read_csv(ROOT / "data" / "synth" / set_name / "meta.csv")
    items = {i.instance_id: i for i in S.load_items()}
    out = {}
    for cls in CLASSES:
        rows = meta[meta.cls == cls].sample(min(n_per_class, (meta.cls == cls).sum()), random_state=seed)
        px = []
        for _, r in rows.iterrows():
            img = cv2.imread(str(ROOT / "data" / "synth" / set_name / "images" / f"{r.sample_id}.png"))
            _, _, alpha, _ = S.place(r.to_dict() | {"flip": int(r.flip), "x0": int(r.x0), "y0": int(r.y0)}, items)
            px.append(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[alpha >= 0.5][::2])
        out[cls] = np.concatenate(px)
    return out


def cmd_style(sets: list[str], tag: str = "") -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    groups = {"lab items (our scanner)": lab_item_pixels(), "real PIDray items": real_item_pixels()}
    for s in sets:
        groups[f"synthetic: {s}"] = synth_item_pixels(s)
    chans = [("hue (OpenCV 0-179)", 0, 180), ("saturation", 1, 256), ("value (brightness)", 2, 256)]
    fig, axes = plt.subplots(len(CLASSES), 3, figsize=(15, 3.2 * len(CLASSES)))
    rows = []
    for i, cls in enumerate(CLASSES):
        for j, (title, ch, hi) in enumerate(chans):
            ax = axes[i, j]
            for name, px in groups.items():
                h, edges = np.histogram(px[cls][:, ch], bins=60, range=(0, hi), density=True)
                ax.plot((edges[:-1] + edges[1:]) / 2, h, label=name, lw=1.6)
            ax.set_title(f"{cls}: {title}", fontsize=10)
            if i == 0 and j == 2:
                ax.legend(fontsize=8)
        for name, px in groups.items():
            rows.append({"class": cls, "group": name, "pixels": len(px[cls]),
                         "hue_mean": px[cls][:, 0].mean(), "sat_mean": px[cls][:, 1].mean(),
                         "value_mean": px[cls][:, 2].mean()})
    fig.tight_layout()
    fig.savefig(OUT / f"style_comparison{tag}.png", dpi=120)
    df = pd.DataFrame(rows).round(1)
    df.to_csv(OUT / f"style_comparison{tag}.csv", index=False)
    print(df.to_string(index=False))


# ----------------------------------------------------------------------------- FID / KID

def _inception():
    import torch
    import torchvision
    net = torchvision.models.inception_v3(weights="IMAGENET1K_V1", aux_logits=True)
    net.fc = torch.nn.Identity()
    return net.eval().to(pick_device())


def _features(net, crops: list[np.ndarray]) -> np.ndarray:
    import torch
    dev = pick_device()
    mean = torch.tensor([0.485, 0.456, 0.406], device=dev)[:, None, None]
    std = torch.tensor([0.229, 0.224, 0.225], device=dev)[:, None, None]
    feats = []
    with torch.no_grad():
        for k in range(0, len(crops), 64):
            b = np.stack([cv2.resize(cv2.cvtColor(c, cv2.COLOR_BGR2RGB), (299, 299), interpolation=cv2.INTER_AREA)
                          for c in crops[k:k + 64]])
            x = (torch.from_numpy(b).to(dev).permute(0, 3, 1, 2).float() / 255.0 - mean) / std
            feats.append(net(x).cpu().numpy())
    return np.concatenate(feats).astype(np.float64)


def _fid(a: np.ndarray, b: np.ndarray) -> float:
    from scipy import linalg
    mu1, mu2 = a.mean(0), b.mean(0)
    s1, s2 = np.cov(a, rowvar=False), np.cov(b, rowvar=False)
    covmean, _ = linalg.sqrtm(s1 @ s2, disp=False)
    return float(((mu1 - mu2) ** 2).sum() + np.trace(s1 + s2 - 2 * covmean.real))


def _kid(a: np.ndarray, b: np.ndarray, n_subsets: int = 50, subset: int = 500, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    d = a.shape[1]
    vals = []
    for _ in range(n_subsets):
        x, y = a[rng.choice(len(a), subset, False)], b[rng.choice(len(b), subset, False)]
        k = lambda p, q: (p @ q.T / d + 1) ** 3  # noqa: E731
        kxx, kyy, kxy = k(x, x), k(y, y), k(x, y)
        m = subset
        vals.append((kxx.sum() - np.trace(kxx)) / (m * (m - 1)) + (kyy.sum() - np.trace(kyy)) / (m * (m - 1))
                    - 2 * kxy.mean())
    return float(np.mean(vals)), float(np.std(vals))


def _crop(img: np.ndarray, box: tuple[float, float, float, float], margin: float = 0.25) -> np.ndarray:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    s = max(w, h) * (1 + 2 * margin)  # square crop around the object, with context
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    H, W = img.shape[:2]
    a0, b0 = int(max(cx - s / 2, 0)), int(max(cy - s / 2, 0))
    a1, b1 = int(min(cx + s / 2, W)), int(min(cy + s / 2, H))
    return img[b0:b1, a0:a1]


def real_crops(n_per_class: int = 1000, seed: int = 0, second: bool = False) -> list[np.ndarray]:
    """Crops around real knives/wrenches/scissors in PIDray train images (the realism reference).
    `second=True` returns a second set of the same size, disjoint from the reference (other instances of
    the same classes): FID/KID between the two real sets gives the synthetic values a scale."""
    D = ROOT / "data" / "pidray_yolo"
    rng, rng2 = random.Random(seed), random.Random(seed + 1)
    per = {i: [] for i in range(3)}
    for lp in sorted((D / "labels" / "train").glob("*.txt")):
        for line in lp.read_text().splitlines():
            if line.strip():
                c, cx, cy, w, h = line.split()
                per[int(c)].append((lp.stem, float(cx), float(cy), float(w), float(h)))
    crops = []
    for c in range(3):
        chosen = rng.sample(per[c], n_per_class)
        if second:
            first = set(chosen)
            chosen = rng2.sample([b for b in per[c] if b not in first], n_per_class)
        for stem, cx, cy, w, h in chosen:
            img = cv2.imread(str(D / "images" / "train" / f"{stem}.png"))
            H, W = img.shape[:2]
            crops.append(_crop(img, ((cx - w / 2) * W, (cy - h / 2) * H, (cx + w / 2) * W, (cy + h / 2) * H)))
    return crops


def synth_crops(set_name: str) -> list[np.ndarray]:
    d = ROOT / "data" / "synth" / set_name
    meta = pd.read_csv(d / "meta.csv")
    return [_crop(cv2.imread(str(d / "images" / f"{r.sample_id}.png")), (r.box_x0, r.box_y0, r.box_x1, r.box_y1))
            for r in meta.itertuples()]


def cmd_fid(sets: list[str], tag: str = "") -> None:
    """`sets` may include the name real_vs_real: a second, disjoint set of real train crops."""
    OUT.mkdir(parents=True, exist_ok=True)
    net = _inception()
    ref = _features(net, real_crops())
    path = OUT / f"fid_kid{tag}.csv"
    old = pd.read_csv(path) if path.exists() else pd.DataFrame()
    rows = []
    for s in sets:
        f = _features(net, real_crops(second=True) if s == "real_vs_real" else synth_crops(s))
        kid, kid_std = _kid(ref, f)
        rows.append({"set": s, "n_synthetic": len(f), "n_real": len(ref), "FID": round(_fid(ref, f), 2),
                     "KID_x1000": round(kid * 1000, 2), "KID_std_x1000": round(kid_std * 1000, 2)})
        print(rows[-1], flush=True)
    df = pd.concat([old[~old.get("set", pd.Series(dtype=str)).isin(sets)] if len(old) else old, pd.DataFrame(rows)])
    df.to_csv(path, index=False)
    print(df.to_string(index=False))


# ----------------------------------------------------------------------------- background preservation

def ssim_map(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Per-pixel SSIM of two grey images (0-255), standard settings: 11x11 Gaussian window with sigma 1.5,
    K1 = 0.01, K2 = 0.03, L = 255 (Wang et al. 2004)."""
    a, b = a.astype(np.float64), b.astype(np.float64)
    blur = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5)  # noqa: E731
    mu_a, mu_b = blur(a), blur(b)
    va, vb, cov = blur(a * a) - mu_a ** 2, blur(b * b) - mu_b ** 2, blur(a * b) - mu_a * mu_b
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    return ((2 * mu_a * mu_b + c1) * (2 * cov + c2)) / ((mu_a ** 2 + mu_b ** 2 + c1) * (va + vb + c2))


def cmd_background(weights: str, name: str, n: int = 300, tag: str = "") -> None:
    """How well the network keeps the bag unchanged outside the item (the paper's Table 1 measure):
    MAE / PSNR / SSIM between the raw network output and the bag on pixels > 8 px away from the item.
    The item is calibrated if the checkpoint was trained with calibrated items (D-021)."""
    from xray_tip.rwsc import Fuser
    OUT.mkdir(parents=True, exist_ok=True)
    fuser = Fuser(weights)
    items = {i.instance_id: i for i in S.load_items()}
    pairs = S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")[:n]
    errs = []
    for p in pairs:
        bag, item, alpha, _ = S.place(p, items, fuser.calibration)
        _, fused, sl = fuser(bag, item, alpha, return_crop=True)
        far = cv2.dilate((alpha[sl] > 0.01).astype(np.uint8), np.ones((17, 17), np.uint8)) == 0
        diff = np.abs(fused.astype(np.float32) - bag[sl].astype(np.float32))[far]
        ssim = ssim_map(cv2.cvtColor(fused, cv2.COLOR_BGR2GRAY), cv2.cvtColor(bag[sl], cv2.COLOR_BGR2GRAY))[far]
        errs.append((diff.mean(), (diff ** 2).mean(), ssim.mean()))
    mae = float(np.mean([e[0] for e in errs]))
    mse = float(np.mean([e[1] for e in errs]))
    res = {"model": name, "n": len(errs), "MAE_outside_item": round(mae, 3),
           "PSNR_outside_item_dB": round(10 * np.log10(255 ** 2 / mse), 2),
           "SSIM_outside_item": round(float(np.mean([e[2] for e in errs])), 4)}
    path = OUT / f"background_preservation{tag}.csv"
    old = pd.read_csv(path) if path.exists() else pd.DataFrame()
    df = pd.concat([old[old.model != name] if len(old) else old, pd.DataFrame([res])])
    df.to_csv(path, index=False)
    print(df.to_string(index=False))


# ----------------------------------------------------------------------------- side-by-side figure

def cmd_panel(weights: str | None, concat: str | None, n: int = 6, seed: int = 3, more: list[str] | None = None,
              calibration: str | None = None, out_name: str = "synthesis_side_by_side.jpg") -> None:
    """Same item, bag and position rendered with every method; crops around the item.
    `more`: further networks as "label=weights.pt" columns; `calibration`: adds the calibrated
    multiplicative composite (B+). Every network gets the items it was trained on (raw or calibrated)."""
    from xray_tip.rwsc import Fuser
    OUT.mkdir(parents=True, exist_ok=True)
    items = {i.instance_id: i for i in S.load_items()}
    pairs = S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")
    rng = random.Random(seed)
    chosen = []
    for cls in CLASSES:
        chosen += rng.sample([p for p in pairs if p["cls"] == cls], n // 3)
    fusers = {}
    if weights:
        fusers["RWSC-Fusion (C)"] = Fuser(weights)
    if concat:
        fusers["concat ablation (D)"] = Fuser(concat)
    for spec in more or []:
        label, _, path = spec.partition("=")
        fusers[label] = Fuser(path)
    calib = S.load_calibration(calibration)
    rows = []
    for p in chosen:
        bag, item, alpha, box = S.place(p, items)
        cols = {"bag": bag, "alpha paste": S.blend(bag, item, alpha, "alpha"),
                "multiplicative (B)": S.blend(bag, item, alpha, "multiplicative")}
        if calib is not None:
            cols["calibrated mult. (B+)"] = S.blend(bag, S.place(p, items, calib)[1], alpha, "multiplicative")
        for name, f in fusers.items():
            cols[name] = f(bag, S.place(p, items, f.calibration)[1], alpha)
        tiles = []
        for name, img in cols.items():
            c = _crop(img, box, 0.35)
            c = cv2.resize(c, (240, 240), interpolation=cv2.INTER_AREA)
            tiles.append(c)
        rows.append(np.hstack(tiles))
    header = np.full((34, rows[0].shape[1], 3), 255, np.uint8)
    for k, name in enumerate(cols):
        cv2.putText(header, name, (k * 240 + 6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
    cv2.imwrite(str(OUT / out_name), np.vstack([header] + rows), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(OUT / out_name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["style", "fid", "background", "panel"])
    ap.add_argument("sets", nargs="*")
    ap.add_argument("--weights")
    ap.add_argument("--concat")
    ap.add_argument("--name", default="rwsc")
    ap.add_argument("--tag", default="", help="suffix of the output files, e.g. _v3 (keeps earlier results)")
    ap.add_argument("--more", nargs="*", help='panel: further networks as "label=weights.pt"')
    ap.add_argument("--calibration", help="panel: add the calibrated multiplicative composite (B+)")
    a = ap.parse_args()
    if a.command == "style":
        cmd_style(a.sets, a.tag)
    elif a.command == "fid":
        cmd_fid(a.sets, a.tag)
    elif a.command == "background":
        cmd_background(a.weights, a.name, tag=a.tag)
    else:
        cmd_panel(a.weights, a.concat, more=a.more, calibration=a.calibration,
                  out_name=f"synthesis_side_by_side{a.tag}.jpg")
