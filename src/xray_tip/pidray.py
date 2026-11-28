"""Convert the original PIDray release (COCO JSON) to a 3-class YOLO detection dataset.

Input  (pidray/ in the repo root, from pidray.zip):
    annotations/xray_train.json, xray_test_easy.json, xray_test_hard.json, xray_test_hidden.json
    train/, easy/, hard/, hidden/   PNG images

Output (data/pidray_yolo/):
    images/<split>/   hard links to the original PNGs (no extra disk space; copies if linking fails)
    labels/<split>/   YOLO txt labels (empty file = no knife/wrench/scissors in the image)
    data.yaml         train/val for training; test_* yaml files for the three official test sets
    splits/           image lists, including backgrounds_train.txt for synthesis backgrounds
    split_info.json   counts and settings

Rules (D-002, D-005):
- Only knife (0), wrench (1), scissors (2) are labelled. Other PIDray classes are dropped from
  the labels; their images stay in, so those objects count as ordinary bag contents.
- Validation is a fixed random sample of the official train split. The official easy/hard/hidden
  test sets are converted untouched (all images) and used only for final evaluation.
- Training uses every train image that contains one of our classes, plus a fixed random sample
  of train images that contain none of them (negatives), so the detector also learns what not to flag.
- Synthesis backgrounds (for experiments B-D) come only from train-split negatives, never val/test.
"""
from __future__ import annotations

import json
import os
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path

from xray_tip.paths import to_repo_path

CLASSES = ["knife", "wrench", "scissors"]  # D-002 order = YOLO class ids
TEST_SETS = {"test_easy": ("xray_test_easy.json", "easy"),
             "test_hard": ("xray_test_hard.json", "hard"),
             "test_hidden": ("xray_test_hidden.json", "hidden")}


def _link(src: Path, dst: Path) -> None:
    if dst.exists():
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def _load(ann_path: Path):
    d = json.loads(ann_path.read_text())
    name_to_new = {c: i for i, c in enumerate(CLASSES)}
    cat_to_new = {c["id"]: name_to_new.get(c["name"].lower()) for c in d["categories"]}
    missing = set(CLASSES) - {c["name"].lower() for c in d["categories"]}
    assert not missing, f"classes not found in {ann_path.name}: {missing}"
    labels = defaultdict(list)
    for a in d["annotations"]:
        new = cat_to_new[a["category_id"]]
        if new is not None and not a.get("iscrowd", 0):
            labels[a["image_id"]].append((new, a["bbox"]))
    return d["images"], labels


def _write_split(name: str, images: list[dict], labels: dict, img_dir: Path, out: Path) -> Counter:
    (out / "images" / name).mkdir(parents=True, exist_ok=True)
    (out / "labels" / name).mkdir(parents=True, exist_ok=True)
    counts = Counter()
    for im in images:
        src = img_dir / im["file_name"]
        _link(src, out / "images" / name / im["file_name"])
        w, h = im["width"], im["height"]
        lines = []
        for c, (x, y, bw, bh) in labels.get(im["id"], []):
            # Clip to the image and convert COCO xywh (pixels) -> YOLO cx cy w h (normalized).
            x0, y0 = max(x, 0.0), max(y, 0.0)
            x1, y1 = min(x + bw, w), min(y + bh, h)
            if x1 - x0 < 1 or y1 - y0 < 1:
                continue
            lines.append(f"{c} {(x0 + x1) / 2 / w:.6f} {(y0 + y1) / 2 / h:.6f} {(x1 - x0) / w:.6f} {(y1 - y0) / h:.6f}")
            counts[CLASSES[c]] += 1
        (out / "labels" / name / (Path(im["file_name"]).stem + ".txt")).write_text("\n".join(lines))
        counts["images"] += 1
        counts["images_with_target"] += bool(lines)
    return counts


def build_yolo_dataset(pidray_root: str | Path, out_dir: str | Path, val_fraction: float = 0.1,
                       neg_ratio: float = 0.25, seed: int = 0, rebuild: bool = False) -> dict:
    """Create the YOLO dataset. Returns split_info (also saved as split_info.json).

    neg_ratio: training negatives = neg_ratio x number of training images with a target class.
    """
    root, out = Path(pidray_root), Path(out_dir)
    info_path = out / "split_info.json"
    settings = {"val_fraction": val_fraction, "neg_ratio": neg_ratio, "seed": seed, "classes": CLASSES}
    if info_path.exists() and not rebuild:
        info = json.loads(info_path.read_text())
        if info["settings"] == settings:
            return info
        raise RuntimeError(f"{out} was built with different settings {info['settings']}; pass rebuild=True")
    if out.exists():
        shutil.rmtree(out)

    images, labels = _load(root / "annotations" / "xray_train.json")
    rng = random.Random(seed)
    order = sorted(images, key=lambda im: im["id"])
    rng.shuffle(order)
    n_val = round(len(order) * val_fraction)
    val, rest = order[:n_val], order[n_val:]
    pos = [im for im in rest if labels.get(im["id"])]
    neg = [im for im in rest if not labels.get(im["id"])]
    n_neg = min(len(neg), round(len(pos) * neg_ratio))
    train = pos + neg[:n_neg]

    info = {"settings": settings, "splits": {}}
    info["splits"]["train"] = dict(_write_split("train", train, labels, root / "train", out))
    info["splits"]["val"] = dict(_write_split("val", val, labels, root / "train", out))
    for name, (ann, folder) in TEST_SETS.items():
        t_images, t_labels = _load(root / "annotations" / ann)
        info["splits"][name] = dict(_write_split(name, t_images, t_labels, root / folder, out))

    splits = out / "splits"
    splits.mkdir(parents=True, exist_ok=True)
    for name, ims in [("train", train), ("val", val)]:
        (splits / f"{name}.txt").write_text("\n".join(im["file_name"] for im in ims))
    # All train-split negatives not used for validation: the pool of synthesis backgrounds.
    # Stored relative to the repository root (L-023); synthesis.background_pool makes them absolute again.
    (splits / "backgrounds_train.txt").write_text("\n".join(to_repo_path((root / "train" / im["file_name"]).resolve())
                                                            for im in neg))
    info["n_background_pool"] = len(neg)

    names = {i: c for i, c in enumerate(CLASSES)}
    def _yaml(path: Path, test: str | None = None) -> None:
        lines = [f"path: {out.resolve().as_posix()}", "train: images/train", "val: images/val"]
        if test:
            lines.append(f"test: images/{test}")
        lines.append("names:")
        lines += [f"  {i}: {n}" for i, n in names.items()]
        path.write_text("\n".join(lines) + "\n")
    _yaml(out / "data.yaml")
    for name in TEST_SETS:
        _yaml(out / f"data_{name}.yaml", test=name)

    info_path.write_text(json.dumps(info, indent=2))
    return info
