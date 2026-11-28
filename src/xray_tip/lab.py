"""The lab threat-item library, built from the hand-drawn labels only (D-012, D-016).

Reads  : data/lab/manual/<n>.jpg + <n>.json   scan copies and their labelme / X-AnyLabeling polygons
         data/lab/manual_filename_map.csv     manual file name -> original raw scan name (D-015)
Writes : <out_dir> (default data/lab/)
    manifest.csv        one row per labelled scan
    instances.csv       one row per labelled item
    masks/              full-resolution binary masks (PNG, 0/255), one per item
    cutouts/            item crops with white outside the mask (PNG)
    cutout_masks/       matching crop masks (PNG)
    overlays/           per-scan mask overlays and overview.jpg for visual checking

Only scans that have a label file are used; nothing is generated automatically. The manual/ folder and
the raw scans in data/lab/raw/ are never modified.

Annotation conventions:
    - one polygon per item, label exactly `knife`, `wrench` or `scissors`
    - optional holes (scissor finger loops, wrench rings): a separate polygon labelled `hole`,
      drawn inside the item; it is cut out of the item that contains it

Decisions: D-002 (classes), D-008 (PNG only), D-012 (hand-drawn masks), D-015 (file names).
"""
from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LAB_DIR = ROOT / "data" / "lab"
MANUAL_DIR = LAB_DIR / "manual"
RAW_DIR = LAB_DIR / "raw"
MAP_PATH = LAB_DIR / "manual_filename_map.csv"
CLASS_IDS = {"knife": 0, "wrench": 1, "scissors": 2}  # D-002
CUTOUT_MARGIN = 8  # white border (px) kept around each item crop
GENERATED = ["masks", "cutouts", "cutout_masks", "overlays"]


def raw_names(map_path: Path = MAP_PATH) -> dict[str, str]:
    """manual file name (e.g. '7.jpg') -> original raw scan name."""
    with Path(map_path).open(newline="", encoding="utf-8") as fh:
        return {r["manual_filename"]: r["original_filename"] for r in csv.DictReader(fh)}


def scan_number(raw_name: str) -> int:
    """The number after the last dash of a raw scan name ('2011-01-01-004734-6.jpg' -> 6)."""
    return int(Path(raw_name).stem.split("-")[-1])


def load_manual(json_path: Path, shape: tuple[int, int]) -> list[tuple[str, np.ndarray]]:
    """Rasterize hand-drawn polygons into one mask per item; `hole` polygons are cut out of the
    item that contains them."""
    d = json.loads(Path(json_path).read_text(encoding="utf-8"))
    items, holes = [], []
    for sh in d["shapes"]:
        label = sh["label"].strip().lower()
        pts = np.round(np.array(sh["points"], dtype=np.float64)).astype(np.int32)
        if sh.get("shape_type", "polygon") != "polygon" or len(pts) < 3:
            raise ValueError(f"{Path(json_path).name}: '{label}' is a {sh.get('shape_type')}, expected a polygon")
        m = np.zeros(shape, np.uint8)
        cv2.fillPoly(m, [pts], 1)
        if label == "hole":
            holes.append(m)
        elif label in CLASS_IDS:
            items.append((label, m))
        else:
            raise ValueError(f"{Path(json_path).name}: unknown label '{sh['label']}' (use knife/wrench/scissors/hole)")
    for h in holes:
        overlap = [int((m & h).sum()) for _, m in items]
        if not overlap or max(overlap) == 0:
            raise ValueError(f"{Path(json_path).name}: a 'hole' polygon is not inside any item")
        items[int(np.argmax(overlap))][1][h > 0] = 0
    return items


def build_library(out_dir: Path = LAB_DIR, manual_dir: Path = MANUAL_DIR, map_path: Path = MAP_PATH) -> dict:
    """Build the item library from every labelled scan in `manual_dir` into `out_dir`.

    The four generated folders in `out_dir` are deleted first, so stale items never survive a relabel.
    Returns {"manifest": rows, "instances": rows, "counts": {class: n}}."""
    out_dir, manual_dir = Path(out_dir), Path(manual_dir)
    for sub in GENERATED:
        d = out_dir / sub
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)

    names = raw_names(map_path)
    labels = sorted(manual_dir.glob("*.json"), key=lambda p: int(p.stem))
    manifest, instances, tiles = [], [], []
    palette = [(0, 0, 255), (255, 0, 0), (0, 170, 0), (200, 0, 200)]
    for jp in labels:
        img_path = manual_dir / f"{jp.stem}.jpg"
        raw = names[img_path.name]
        n = scan_number(raw)
        img = cv2.imread(str(img_path))  # decoded once; everything derived is saved as PNG (D-008)
        items = load_manual(jp, img.shape[:2])

        overlay = img.copy()
        for k, (cls, m) in enumerate(items, start=1):
            iid = f"scan{n:02d}_i{k}"
            x, y, w, h = cv2.boundingRect(m)
            cv2.imwrite(str(out_dir / "masks" / f"{iid}.png"), m * 255)
            x0, y0 = max(x - CUTOUT_MARGIN, 0), max(y - CUTOUT_MARGIN, 0)
            x1, y1 = min(x + w + CUTOUT_MARGIN, img.shape[1]), min(y + h + CUTOUT_MARGIN, img.shape[0])
            crop, cm = img[y0:y1, x0:x1].copy(), m[y0:y1, x0:x1]
            crop[cm == 0] = 255
            cv2.imwrite(str(out_dir / "cutouts" / f"{iid}.png"), crop)
            cv2.imwrite(str(out_dir / "cutout_masks" / f"{iid}.png"), cm * 255)
            col = palette[(k - 1) % len(palette)]
            overlay[m > 0] = (0.4 * overlay[m > 0] + 0.6 * np.array(col)).astype(np.uint8)
            cv2.rectangle(overlay, (x, y), (x + w, y + h), col, 1)
            cv2.putText(overlay, f"{k}:{cls}", (x, max(y - 5, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
            instances.append({"instance_id": iid, "scan": n, "manual_file": img_path.name, "raw_file": raw,
                              "class": cls, "class_id": CLASS_IDS[cls], "bbox_x": x, "bbox_y": y,
                              "bbox_w": w, "bbox_h": h, "area_px": int(m.sum()), "mask": f"masks/{iid}.png",
                              "cutout": f"cutouts/{iid}.png", "cutout_mask": f"cutout_masks/{iid}.png"})
        cv2.imwrite(str(out_dir / "overlays" / f"scan{n:02d}.jpg"), overlay, [cv2.IMWRITE_JPEG_QUALITY, 92])
        manifest.append({"scan": n, "manual_file": img_path.name, "raw_file": raw,
                         "classes": ";".join(sorted({c for c, _ in items})), "n_items": len(items)})

        # Overview tile: crop to the labelled items.
        allm = np.zeros(img.shape[:2], np.uint8)
        for _, m in items:
            allm |= m
        x, y, w, h = cv2.boundingRect(allm)
        x0, y0 = max(x - 60, 0), max(y - 60, 0)
        c = overlay[y0:y + h + 60, x0:x + w + 60]
        s = min(480 / c.shape[1], 320 / c.shape[0])
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        t = np.full((345, 480, 3), 255, np.uint8)
        t[: c.shape[0], : c.shape[1]] = c
        cv2.putText(t, f"scan {n} ({img_path.name})", (4, 338), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
        tiles.append(t)

    cols = 6
    tiles += [np.full_like(tiles[0], 255)] * (-len(tiles) % cols)
    sheet = np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)])
    cv2.imwrite(str(out_dir / "overlays" / "overview.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])

    for name, rows in [("manifest.csv", manifest), ("instances.csv", instances)]:
        with open(out_dir / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    counts = {c: sum(r["class"] == c for r in instances) for c in CLASS_IDS}
    return {"manifest": manifest, "instances": instances, "counts": counts}
