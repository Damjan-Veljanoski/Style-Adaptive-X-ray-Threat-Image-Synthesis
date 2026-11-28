"""Threat image projection: place lab item cutouts into PIDray bags (D-017).

The *pairing file* fixes every random choice (background, item, rotation, flip, scale,
position), so experiments B, C and D insert exactly the same items at the same places;
only the blending method differs (D-006).

Blending methods (all at the bag's native resolution, mask feathered by ~1 px, D-008):
    multiplicative   out = bag * item / 255 inside the mask. X-ray transmission multiplies for
                     stacked objects (I = I0 exp(-mu h), RWSC-Fusion Eq. 4), so white item pixels
                     (full transmission) are neutral. Experiment B.
    alpha            out = item inside the mask: naive copy-paste, for figures only.
    rwsc / concat    learned fusion, see xray_tip.rwsc (experiments C and D).

`render_set` renders a whole set from the pairing file (notebook 05).
"""
from __future__ import annotations

import csv
import math
import random
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from xray_tip.paths import from_repo_path, to_repo_path

ROOT = Path(__file__).resolve().parents[2]
CLASSES = ["knife", "wrench", "scissors"]


# ----------------------------------------------------------------------------- inputs

@dataclass
class Item:
    instance_id: str
    cls: str
    image: np.ndarray  # BGR crop, white outside the mask
    mask: np.ndarray   # uint8 0/1, same size


def load_items(lab_dir: Path = ROOT / "data" / "lab") -> list[Item]:
    """All hand-labelled lab items (D-016)."""
    items = []
    for _, r in pd.read_csv(lab_dir / "instances.csv").iterrows():
        img = cv2.imread(str(lab_dir / r.cutout))
        m = (cv2.imread(str(lab_dir / r.cutout_mask), 0) > 0).astype(np.uint8)
        items.append(Item(r.instance_id, r["class"], img, m))
    return items


def background_pool(real_dir: Path) -> list[str]:
    """Absolute paths of the synthesis backgrounds: PIDray train-split images with none of our classes
    (splits/backgrounds_train.txt), minus the negatives already used as real training images (D-005)."""
    pool = [l for l in (real_dir / "splits" / "backgrounds_train.txt").read_text().splitlines() if l.strip()]
    used = set((real_dir / "splits" / "train.txt").read_text().split())
    return [from_repo_path(p) for p in pool if Path(p).name not in used]


def bag_mask(bag: np.ndarray) -> np.ndarray:
    """Region covered by the bag and its contents, used for placement.

    PIDray backgrounds carry fine speckle noise, so it is median-filtered away before
    thresholding; otherwise the speckle joins into one region covering the whole image."""
    disk = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))  # noqa: E731
    g = cv2.medianBlur(cv2.cvtColor(bag, cv2.COLOR_BGR2GRAY), 5)
    m = cv2.morphologyEx((g < 225).astype(np.uint8), cv2.MORPH_OPEN, disk(5))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disk(31))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return np.ones_like(m)
    m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(m, cnts, -1, 1, -1)  # fill holes
    return cv2.dilate(m, disk(31))  # include the bag's faint outer layers (~15 px)


def real_long_sides(labels_dir: Path, img_dir: Path) -> dict[str, np.ndarray]:
    """Long side (pixels) of the real PIDray training boxes per class: the target size distribution.
    Image sizes are read from the PNG headers (same values as decoding the images, about 15x faster)."""
    from PIL import Image

    out = {c: [] for c in CLASSES}
    for lp in sorted(labels_dir.glob("*.txt")):
        lines = [l for l in lp.read_text().split("\n") if l.strip()]
        if not lines:
            continue
        with Image.open(img_dir / f"{lp.stem}.png") as im:
            w, h = im.size
        for line in lines:
            c, _, _, bw, bh = line.split()
            out[CLASSES[int(c)]].append(max(float(bw) * w, float(bh) * h))
    return {c: np.array(v) for c, v in out.items()}


# ----------------------------------------------------------------------------- geometry

def transform_item(item: Item, angle: float, flip: bool, scale: float) -> tuple[np.ndarray, np.ndarray]:
    """Flip, scale (area interpolation when shrinking) and rotate an item. Returns (image, alpha in [0,1])."""
    img, m = item.image, item.mask.astype(np.float32)
    if flip:
        img, m = img[:, ::-1].copy(), m[:, ::-1].copy()
    interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=interp)
    m = cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    h, w = m.shape
    diag = int(math.ceil(math.hypot(h, w))) + 4
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    M[0, 2] += (diag - w) / 2
    M[1, 2] += (diag - h) / 2
    img = cv2.warpAffine(img, M, (diag, diag), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    m = cv2.warpAffine(m, M, (diag, diag), flags=cv2.INTER_LINEAR, borderValue=0)
    ys, xs = np.nonzero(m > 0.5)
    pad = 3
    y0, x0 = max(ys.min() - pad, 0), max(xs.min() - pad, 0)
    img, m = img[y0:ys.max() + 1 + pad, x0:xs.max() + 1 + pad], m[y0:ys.max() + 1 + pad, x0:xs.max() + 1 + pad]
    binary = (m > 0.5).astype(np.float32)
    a = cv2.GaussianBlur(binary, (0, 0), 0.7)  # ~1 px feathered edge (D-008)
    a = np.where(binary > 0, np.maximum(a, 0.5), np.where(a > 0.25, a, 0))
    return img, np.clip(a, 0, 1).astype(np.float32)


def rotated_long_side(item: Item, angle: float, flip: bool = False) -> float:
    """Long side of the item's mask box after transform_item (before scaling). Mirrors first if `flip`
    (ignoring the flip gave +-11% size errors in the v1 pairing file, L-015)."""
    ys, xs = np.nonzero(item.mask)
    if flip:
        xs = -xs
    pts = np.stack([xs, ys], 1).astype(np.float32)
    t = math.radians(angle)
    rot = pts @ np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]], np.float32)
    return float(max(np.ptp(rot[:, 0]), np.ptp(rot[:, 1]))) + 1


# ----------------------------------------------------------------------------- pairing file

PAIR_FIELDS = ["sample_id", "background", "instance_id", "cls", "angle", "flip", "scale", "x0", "y0",
               "target_long_side"]


def make_pairings(items: list[Item], backgrounds: list[str], n_per_class: int, size_dist: dict[str, np.ndarray],
                  seed: int = 0, scale_range: tuple[float, float] = (0.4, 1.5), min_inside: float = 0.9,
                  max_tries: int = 60) -> list[dict]:
    """One item per image, class-balanced, each background used at most once, items cycled evenly."""
    rng = random.Random(seed)
    bgs = list(backgrounds)
    rng.shuffle(bgs)
    by_cls = {c: [it for it in items if it.cls == c] for c in CLASSES}
    order = [c for c in CLASSES for _ in range(n_per_class)]
    rng.shuffle(order)
    next_item = {c: 0 for c in CLASSES}
    for c in CLASSES:
        rng.shuffle(by_cls[c])
    rows, bg_i = [], 0
    for k, cls in enumerate(order):
        it = by_cls[cls][next_item[cls] % len(by_cls[cls])]  # every item used about equally often
        next_item[cls] += 1
        while True:
            bg_path = bgs[bg_i]
            bg_i += 1
            bm = bag_mask(cv2.imread(bg_path))
            angle, flip = rng.uniform(0, 360), rng.random() < 0.5
            target = float(rng.choice(size_dist[cls]))
            scale = min(max(target / rotated_long_side(it, angle, flip), scale_range[0]), scale_range[1])
            _, a = transform_item(it, angle, flip, scale)
            (h, w), (H, W) = a.shape, bm.shape
            if h >= H or w >= W:
                continue
            area = max(int((a > 0.5).sum()), 1)
            for _ in range(max_tries):
                x0, y0 = rng.randrange(0, W - w), rng.randrange(0, H - h)
                if (bm[y0:y0 + h, x0:x0 + w] * (a > 0.5)).sum() / area >= min_inside:
                    break
            else:
                continue
            break
        rows.append({"sample_id": f"syn_{k:05d}", "background": bg_path, "instance_id": it.instance_id,
                     "cls": cls, "angle": round(angle, 3), "flip": int(flip), "scale": round(scale, 5),
                     "x0": x0, "y0": y0, "target_long_side": round(target, 1)})
    return rows


def save_pairings(rows: list[dict], path: Path) -> None:
    """Backgrounds are written relative to the repository root, so the file works on any machine (L-023)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=PAIR_FIELDS)
        w.writeheader()
        w.writerows({**r, "background": to_repo_path(r["background"])} for r in rows)


def load_pairings(path: Path) -> list[dict]:
    """Rows of a pairing file; `background` is returned as an absolute path on this machine (L-023)."""
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["background"] = from_repo_path(r["background"])
        r["angle"], r["scale"] = float(r["angle"]), float(r["scale"])
        r["flip"], r["x0"], r["y0"] = int(r["flip"]), int(r["x0"]), int(r["y0"])
    return rows


# ----------------------------------------------------------------------------- item calibration (D-021)

def load_calibration(path: str | Path | None) -> dict[str, tuple[float, float, float]] | None:
    """Per-class item exponents from configs/calibration.yaml as {class: (k_B, k_G, k_R)} (OpenCV channel
    order). None (no path) switches the calibration off."""
    if path is None:
        return None
    import yaml
    ex = yaml.safe_load(Path(path).read_text())["exponents"]
    return {c: (float(ex[c]["b"]), float(ex[c]["g"]), float(ex[c]["r"])) for c in CLASSES}


def calibrate_item(img: np.ndarray, exponents: tuple[float, float, float] | None) -> np.ndarray:
    """Raise a BGR item image to per-channel exponents: out = 255 * (img / 255) ** k (D-021).

    This is the paper's item exponent w1 (Eq. 12) applied to the item image itself: k > 1 makes the item
    denser (darker), the way PIDray's scanners render metal (L-003). White (255, full transmission) stays
    white, so the background of an item canvas is unchanged. `exponents` = (k_B, k_G, k_R); None = off."""
    if exponents is None:
        return img
    k = np.asarray(exponents, np.float32)
    return np.clip(255.0 * (img.astype(np.float32) / 255.0) ** k, 0, 255).round().astype(np.uint8)


# ----------------------------------------------------------------------------- compositing

def place(pair: dict, items_by_id: dict[str, Item], calibration: dict | None = None):
    """Bag, item canvas (white outside the item), alpha canvas and pixel box (x0, y0, x1, y1).
    With `calibration` (from load_calibration) the item canvas holds the calibrated item (D-021)."""
    bag = cv2.imread(pair["background"])
    img, a = transform_item(items_by_id[pair["instance_id"]], pair["angle"], bool(pair["flip"]), pair["scale"])
    if calibration is not None:
        img = calibrate_item(img, calibration[pair["cls"]])
    H, W = bag.shape[:2]
    h, w = a.shape
    x0, y0 = pair["x0"], pair["y0"]
    item_canvas = np.full_like(bag, 255)
    alpha = np.zeros((H, W), np.float32)
    item_canvas[y0:y0 + h, x0:x0 + w] = img
    alpha[y0:y0 + h, x0:x0 + w] = a
    ys, xs = np.nonzero(alpha >= 0.5)
    return bag, item_canvas, alpha, (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def blend(bag: np.ndarray, item: np.ndarray, alpha: np.ndarray, method: str) -> np.ndarray:
    """Blend an item canvas into a bag inside the alpha.

    multiplicative        bag * item / 255 (experiments B and, with calibrated items, B+).
    alpha                 plain paste (figures only).
    multiplicative_noise  optional test (brief Phase 7): the multiplicative composite, plus the part of the
                          bag's fine-scale layer (bag - Gaussian blur, sigma 1) that the multiplication removed:
                          bag * t + (1 - t) * (bag - blur(bag)) with t = item / 255. Multiplying attenuates the
                          bag's speckle under a dense item, so composites are smoother there than real scans,
                          where detector noise is added after attenuation; this keeps the local bag noise at
                          its original amplitude under the item."""
    b, f, a = bag.astype(np.float32), item.astype(np.float32), alpha[..., None]
    if method == "multiplicative":
        inside = b * f / 255.0
    elif method == "multiplicative_noise":
        t = f / 255.0
        inside = b * t + (1 - t) * (b - cv2.GaussianBlur(b, (0, 0), 1.0))
    elif method == "alpha":
        inside = f
    else:
        raise ValueError(method)
    return np.clip(b * (1 - a) + inside * a, 0, 255).round().astype(np.uint8)


def yolo_line(cls: str, box: tuple[int, int, int, int], W: int, H: int) -> str:
    x0, y0, x1, y1 = box
    return (f"{CLASSES.index(cls)} {(x0 + x1) / 2 / W:.6f} {(y0 + y1) / 2 / H:.6f} "
            f"{(x1 - x0) / W:.6f} {(y1 - y0) / H:.6f}")


def overlap_density(bag: np.ndarray, alpha: np.ndarray) -> float:
    """Mean bag darkness under the item: 0 = over empty bag, 1 = over very dense contents."""
    g = cv2.cvtColor(bag, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    return float(1.0 - g[alpha >= 0.5].mean())


def write_dataset(out_dir: Path, real_yolo_dir: Path) -> Path:
    """data.yaml training on real PIDray train + this synthetic set; val stays real."""
    names = "\n".join(f"  {i}: {c}" for i, c in enumerate(CLASSES))
    p = out_dir / "data.yaml"
    p.write_text(f"path: {real_yolo_dir.resolve().as_posix()}\n"
                 f"train:\n  - images/train\n  - {(out_dir / 'images').resolve().as_posix()}\n"
                 f"val: images/val\nnames:\n{names}\n")
    return p


# ----------------------------------------------------------------------------- rendering a set

METHODS = ["multiplicative", "multiplicative_noise", "alpha", "rwsc", "concat"]


def render_set(method: str, out_dir: str | Path, pairings: str | Path = ROOT / "data" / "synth" / "pairings.csv",
               real_yolo_dir: str | Path = ROOT / "data" / "pidray_yolo", weights: str | Path | None = None,
               calibration: str | Path | None = None, limit: int | None = None, overwrite: bool = False,
               progress_every: int = 500) -> Path:
    """Render a synthetic training set from the pairing file (the generation entry point, D-017).

    `method`: multiplicative (B; B+ with `calibration`), multiplicative_noise (F), alpha (figures only), or
    rwsc / concat with the network `weights` (C, D). `calibration`: configs/calibration.yaml for calibrated
    items (D-021); None = raw items. For a network it must equal the calibration stored in its checkpoint.
    `limit`: only the first N pairings. An existing `out_dir` is refused unless `overwrite` is True.

    Writes images/*.png, labels/*.txt (YOLO, from the transformed mask, so identical for every method),
    meta.csv (pairing row + method, pixel box, image size, overlap density; background repo-relative,
    L-023), data.yaml (real PIDray train + this set, real val) and, with calibration, a copy of the
    calibration file. Returns `out_dir`."""
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}; choose one of {METHODS}")
    out = Path(out_dir)
    if out.exists() and any(out.iterdir()):
        if not overwrite:  # never silently replace a rendered set
            raise FileExistsError(f"{to_repo_path(out)} exists: choose a new output folder, or pass overwrite=True")
        import shutil
        shutil.rmtree(out)
    (out / "images").mkdir(parents=True, exist_ok=True)
    (out / "labels").mkdir(parents=True, exist_ok=True)
    calib = load_calibration(calibration)  # None = raw items (the original B, C, D sets)
    if calib is not None:
        (out / "calibration.yaml").write_text(Path(calibration).read_text())  # exact exponents used for this set
    items = {i.instance_id: i for i in load_items()}
    pairs = load_pairings(Path(pairings))[:limit]
    fuser = None
    if method in ("rwsc", "concat"):
        if weights is None:
            raise ValueError(f"method {method!r} needs the network weights")
        from xray_tip.rwsc import Fuser
        fuser = Fuser(weights)
        # the network must see the items it was trained on: calibrated weights need a calibration and vice versa
        assert fuser.calibration == calib, (f"calibration mismatch: weights trained with {fuser.calibration}, "
                                            f"render called with {calib}")
    meta = []
    for k, p in enumerate(pairs):
        bag, item, alpha, box = place(p, items, calib)
        img = fuser(bag, item, alpha) if fuser else blend(bag, item, alpha, method)
        H, W = bag.shape[:2]
        cv2.imwrite(str(out / "images" / f"{p['sample_id']}.png"), img)
        (out / "labels" / f"{p['sample_id']}.txt").write_text(yolo_line(p["cls"], box, W, H))
        meta.append({**p, "background": to_repo_path(p["background"]), "method": method, "box_x0": box[0],
                     "box_y0": box[1], "box_x1": box[2], "box_y1": box[3], "img_w": W, "img_h": H,
                     "overlap_density": round(overlap_density(bag, alpha), 4)})
        if progress_every and (k + 1) % progress_every == 0:
            print(f"{k + 1}/{len(pairs)}", flush=True)
    with open(out / "meta.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(meta[0].keys()))
        w.writeheader()
        w.writerows(meta)
    write_dataset(out, Path(real_yolo_dir))
    return out
