"""Build the lab threat-item source library from the raw scans.

Reads  : Data Aug Project/*.jpg (read-only raw scans)
Writes : data/lab/
    manifest.csv        one row per scan
    instances.csv       one row per item instance (included and excluded)
    masks/              full-resolution binary masks (PNG, 0/255), one per included instance
    cutouts/            item crops with white outside the mask (PNG)
    cutout_masks/       matching crop masks (PNG)
    overlays/           per-scan mask overlays and overview.jpg for visual checking

Mask sources, per scan:
    manual  data/lab/manual/<mapped file stem>.json exists: polygons drawn by hand in X-AnyLabeling
            or labelme. This folder is never deleted or overwritten by this script.
    auto    otherwise: automatic color-threshold masks (rough; fallback only, see L-010).

Manual annotation conventions:
    - one polygon per item, label exactly `knife`, `wrench` or `scissors`
    - holes (scissor finger loops, wrench ring/jaw openings): a separate polygon labelled `hole`,
      drawn inside the item; it is cut out of the item that contains it
    - do not label pliers, zipper pulls, or items that touch/overlap another item (D-007)

Usage (from the repo root):
    python scripts/build_lab_library.py                 # build data/lab/ (manual where available)
    python scripts/build_lab_library.py --init-manual   # copy the usable scans into data/lab/manual/

For the automatic masks, which strong component is which item is set explicitly in SPEC below
(seed points in full-resolution pixel coordinates). Everything not listed (zipper pulls,
artifacts, pliers, overlapping items) is blocked so masks cannot grow into it.
Decisions: D-002 (classes), D-007 (no pliers, no overlapping instances), D-008 (PNG only).
"""
from __future__ import annotations

import csv
import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xray_tip.lab_masks import grow_instances, strong_components  # noqa: E402

RAW_DIR = ROOT / "Data Aug Project"
OUT_DIR = ROOT / "data" / "lab"
MANUAL_DIR = OUT_DIR / "manual"
CLASS_IDS = {"knife": 0, "wrench": 1, "scissors": 2}  # D-002
CUTOUT_MARGIN = 8

# scan number -> dict(items=[(class, [seed points])], excluded=[(what, seed, reason)], usable_note=str, flags={...})
SPEC: dict[int, dict] = {
    6: {"items": [("knife", [(508, 785)])]},
    7: {"items": [("knife", [(494, 840)])],
        "excluded": [("artifact", (480, 917), "scan artifact strip along bottom edge")],
        "note": "Bottom of scan cut off and artifact strip below the knife; check knife tip is complete."},
    8: {"items": [], "note": "Empty bag, no item."},
    9: {"items": [("knife", [(487, 693)])]},
    10: {"items": [("knife", [(520, 682)])], "note": "Edge-on view."},
    11: {"items": [("knife", [(667, 693)])], "note": "Near edge-on view."},
    12: {"items": [("knife", [(606, 688)])], "note": "Edge-on view."},
    13: {"items": [("knife", [(522, 747)])]},
    14: {"items": [("knife", [(589, 770)])]},
    15: {"items": [("knife", [(582, 684)])]},
    16: {"items": [("knife", [(609, 672)])]},
    17: {"items": [("knife", [(618, 611)])]},
    18: {"items": [("knife", [(467, 698)])]},
    19: {"items": [("scissors", [(470, 720)])]},
    20: {"items": [("scissors", [(489, 651)])]},
    21: {"items": [("scissors", [(525, 700)])]},
    23: {"items": [], "excluded": [("artifact", (245, 610), "scan artifact (vertical stripe), no item")],
         "note": "Scan artifact, no item."},
    24: {"items": [("scissors", [(593, 650)])]},
    25: {"items": [], "note": "Blank scan."},
    26: {"items": [("knife", [(827, 729)])], "note": "Near edge-on view."},
    27: {"items": [("scissors", [(540, 674), (601, 718)])]},
    28: {"items": [("scissors", [(597, 669)])]},
    29: {"items": [("scissors", [(515, 717)])]},
    30: {"items": [("scissors", [(561, 630)])]},
    31: {"items": [("knife", [(455, 716)])]},
    32: {"items": [("knife", [(506, 756)])]},
    33: {"items": [("knife", [(428, 664)])]},
    34: {"items": [("knife", [(494, 673)])]},
    35: {"items": [("knife", [(386, 831)])]},
    36: {"items": [("knife", [(473, 753)])]},
    37: {"items": [("knife", [(506, 709), (600, 723)])]},
    38: {"items": [("knife", [(459, 672)])]},
    39: {"items": [("knife", [(529, 712)])]},
    40: {"items": [("knife", [(594, 732)])]},
    41: {"items": [("scissors", [(549, 727)])],
         "excluded": [("scissors", (420, 770), "two scissors overlapping (D-007)")]},
    42: {"items": [], "excluded": [("scissors", (426, 760), "two scissors overlapping (D-007)")]},
    43: {"items": [("scissors", [(400, 624)]), ("scissors", [(479, 673)]), ("scissors", [(508, 723)])]},
    44: {"items": [("scissors", [(529, 692)])]},
    45: {"items": [("scissors", [(416, 711)])]},
    46: {"items": [("wrench", [(554, 705)]), ("wrench", [(555, 779)])]},
    47: {"items": [("wrench", [(610, 768)]), ("wrench", [(555, 795)])],
         "note": "Two wrenches lie very close; split automatically, check the boundary."},
    48: {"items": [("wrench", [(558, 687)])]},
    49: {"items": [("wrench", [(512, 695)])]},
    50: {"items": [("wrench", [(626, 670)])],
         "excluded": [("wrench", (501, 678), "two wrenches touching (D-007)")]},
    51: {"items": [("wrench", [(575, 710)])]},
    52: {"items": [("wrench", [(559, 660)])], "note": "Edge-on view; class uncertain (looks like a wrench on its side)."},
    53: {"items": [("wrench", [(661, 739)])],
         "excluded": [("wrench", (494, 683), "two wrenches touching (D-007)")]},
    54: {"items": [("wrench", [(463, 698)]), ("wrench", [(567, 706)]), ("wrench", [(649, 727)])]},
    55: {"items": [("wrench", [(685, 740)])],
         "excluded": [("wrench", (542, 683), "two wrenches touching (D-007)")]},
    56: {"items": [], "excluded": [("wrench", (488, 659), "several wrenches overlapping (D-007)")]},
    57: {"items": [("wrench", [(549, 634)]), ("wrench", [(431, 686)])],
         "excluded": [("pliers", (690, 676), "pliers are out of scope (D-007)")]},
    58: {"items": [], "excluded": [("wrench", (475, 650), "two wrenches touching (D-007)"),
                                   ("pliers", (629, 669), "pliers are out of scope (D-007)")]},
}


def scan_number(path: Path) -> int:
    return int(path.stem.split("-")[-1])


def component_at(lab: np.ndarray, keep: list[int], pt: tuple[int, int], radius: int = 25) -> int:
    """Strong component containing the seed point, or the nearest one within `radius` px."""
    x, y = pt
    if lab[y, x] in keep:
        return int(lab[y, x])
    y0, y1, x0, x1 = max(y - radius, 0), y + radius + 1, max(x - radius, 0), x + radius + 1
    win = lab[y0:y1, x0:x1]
    ys, xs = np.nonzero(np.isin(win, keep))
    if len(xs) == 0:
        raise ValueError(f"no strong component near seed {pt}")
    k = np.argmin((ys + y0 - y) ** 2 + (xs + x0 - x) ** 2)
    return int(win[ys[k], xs[k]])


def load_manual(json_path: Path, shape: tuple[int, int]) -> list[tuple[str, np.ndarray]]:
    """Rasterize hand-drawn labelme/X-AnyLabeling polygons into one mask per item.
    `hole` polygons are cut out of the item that contains them."""
    d = json.loads(json_path.read_text(encoding="utf-8"))
    items, holes = [], []
    for sh in d["shapes"]:
        label = sh["label"].strip().lower()
        pts = np.round(np.array(sh["points"], dtype=np.float64)).astype(np.int32)
        if sh.get("shape_type", "polygon") != "polygon" or len(pts) < 3:
            raise ValueError(f"{json_path.name}: '{label}' is a {sh.get('shape_type')}, expected a polygon")
        m = np.zeros(shape, np.uint8)
        cv2.fillPoly(m, [pts], 1)
        if label == "hole":
            holes.append(m)
        elif label in CLASS_IDS:
            items.append((label, m))
        else:
            raise ValueError(f"{json_path.name}: unknown label '{sh['label']}' (use knife/wrench/scissors/hole)")
    for h in holes:
        overlap = [int((m & h).sum()) for _, m in items]
        if not overlap or max(overlap) == 0:
            raise ValueError(f"{json_path.name}: a 'hole' polygon is not inside any item")
        items[int(np.argmax(overlap))][1][h > 0] = 0
    return items


def manual_filename(raw_path: Path) -> str:
    """Resolve sequential manual names while preserving raw scan identities."""
    mapping_path = OUT_DIR / "manual_filename_map.csv"
    if mapping_path.exists():
        with mapping_path.open(newline="", encoding="utf-8") as handle:
            mapping = {row["original_filename"]: row["manual_filename"]
                       for row in csv.DictReader(handle)}
        return mapping.get(raw_path.name, raw_path.name)
    return raw_path.name


def init_manual() -> None:
    """Copy the usable scans (byte copies, no re-encoding) into data/lab/manual/ for hand annotation."""
    MANUAL_DIR.mkdir(parents=True, exist_ok=True)
    n_new = 0
    for f in sorted(RAW_DIR.glob("*.jpg"), key=scan_number):
        destination = MANUAL_DIR / manual_filename(f)
        if SPEC[scan_number(f)]["items"] and not destination.exists():
            shutil.copy2(f, destination)
            n_new += 1
    print(f"copied {n_new} scans to {MANUAL_DIR} (existing files and annotations untouched)")


def main() -> None:
    for sub in ["masks", "cutouts", "cutout_masks", "overlays"]:
        d = OUT_DIR / sub
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)

    files = sorted(RAW_DIR.glob("*.jpg"), key=scan_number)
    missing = set(SPEC) ^ {scan_number(f) for f in files}
    assert not missing, f"SPEC and raw scans disagree on scans: {sorted(missing)}"

    manifest, instances, tiles = [], [], []
    palette = [(0, 0, 255), (255, 0, 0), (0, 170, 0), (200, 0, 200)]
    for f in files:
        n = scan_number(f)
        spec = SPEC[n]
        img = cv2.imread(str(f))  # decoded once; everything derived is saved as PNG (D-008)
        lab, stats, _, keep = strong_components(img)

        manual_json = (MANUAL_DIR / manual_filename(f)).with_suffix(".json")
        if manual_json.exists():
            source = "manual"
            items = load_manual(manual_json, img.shape[:2])
        else:
            source = "auto"
            item_cores, used = [], set()
            for cls, seeds in spec["items"]:
                ids = {component_at(lab, keep, s) for s in seeds}
                used |= ids
                item_cores.append(np.isin(lab, list(ids)).astype(np.uint8))
            blocked = np.isin(lab, [i for i in keep if i not in used]).astype(np.uint8)
            masks = grow_instances(img, item_cores, blocked=blocked) if item_cores else []
            items = [(cls, m) for (cls, _), m in zip(spec["items"], masks)]

        overlay = img.copy()
        for k, (cls, m) in enumerate(items, start=1):
            iid = f"scan{n:02d}_i{k}"
            x, y, w, h = cv2.boundingRect(m)
            cv2.imwrite(str(OUT_DIR / "masks" / f"{iid}.png"), m * 255)
            x0, y0 = max(x - CUTOUT_MARGIN, 0), max(y - CUTOUT_MARGIN, 0)
            x1, y1 = min(x + w + CUTOUT_MARGIN, img.shape[1]), min(y + h + CUTOUT_MARGIN, img.shape[0])
            crop, cm = img[y0:y1, x0:x1].copy(), m[y0:y1, x0:x1]
            crop[cm == 0] = 255
            cv2.imwrite(str(OUT_DIR / "cutouts" / f"{iid}.png"), crop)
            cv2.imwrite(str(OUT_DIR / "cutout_masks" / f"{iid}.png"), cm * 255)
            col = palette[(k - 1) % len(palette)]
            overlay[m > 0] = (0.4 * overlay[m > 0] + 0.6 * np.array(col)).astype(np.uint8)
            cv2.rectangle(overlay, (x, y), (x + w, y + h), col, 1)
            cv2.putText(overlay, f"{k}:{cls}", (x, max(y - 5, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
            instances.append({"instance_id": iid, "scan": n, "file": f.name, "class": cls,
                              "class_id": CLASS_IDS[cls], "included": 1, "exclude_reason": "",
                              "mask_source": source, "bbox_x": x, "bbox_y": y, "bbox_w": w, "bbox_h": h,
                              "area_px": int(m.sum()), "mask": f"masks/{iid}.png", "cutout": f"cutouts/{iid}.png",
                              "cutout_mask": f"cutout_masks/{iid}.png", "note": spec.get("note", "")})
        for j, (what, seed, reason) in enumerate(spec.get("excluded", []), start=1):
            cid = component_at(lab, keep, seed)
            x, y, w, h = (int(v) for v in stats[cid, :4])
            cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 0, 0), 1)
            cv2.putText(overlay, f"excluded:{what}", (x, max(y - 5, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            instances.append({"instance_id": f"scan{n:02d}_x{j}", "scan": n, "file": f.name, "class": what,
                              "class_id": CLASS_IDS.get(what, ""), "included": 0, "exclude_reason": reason,
                              "mask_source": "", "bbox_x": x, "bbox_y": y, "bbox_w": w, "bbox_h": h, "area_px": "",
                              "mask": "", "cutout": "", "cutout_mask": "", "note": ""})
        cv2.putText(overlay, f"masks: {source}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
        cv2.imwrite(str(OUT_DIR / "overlays" / f"scan{n:02d}.jpg"), overlay, [cv2.IMWRITE_JPEG_QUALITY, 92])

        classes = sorted({c for c, _ in items})
        manifest.append({"scan": n, "file": f.name, "classes": ";".join(classes),
                         "n_included": len(items), "n_excluded": len(spec.get("excluded", [])),
                         "usable": "yes" if items else "no", "mask_source": source if items else "",
                         "note": spec.get("note", "")})

        # Overview tile: crop to the bag/items region.
        ys, xs = np.nonzero(lab > 0)
        if len(xs):
            x0, x1 = max(xs.min() - 30, 0), min(xs.max() + 30, img.shape[1])
            y0, y1 = max(ys.min() - 30, 0), min(ys.max() + 30, img.shape[0])
        else:
            x0, y0, x1, y1 = 0, 0, img.shape[1], img.shape[0]
        c = overlay[y0:y1, x0:x1]
        s = min(480 / c.shape[1], 320 / c.shape[0])
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        t = np.full((345, 480, 3), 255, np.uint8)
        t[: c.shape[0], : c.shape[1]] = c
        cv2.putText(t, f"scan {n} ({source})", (4, 338), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
        tiles.append(t)

    cols = 6
    tiles += [np.full_like(tiles[0], 255)] * (-len(tiles) % cols)
    sheet = np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)])
    cv2.imwrite(str(OUT_DIR / "overlays" / "overview.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])

    for name, rows in [("manifest.csv", manifest), ("instances.csv", instances)]:
        with open(OUT_DIR / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    inc = [r for r in instances if r["included"] == 1]
    counts = {c: sum(r["class"] == c for r in inc) for c in CLASS_IDS}
    n_manual = sum(m["mask_source"] == "manual" for m in manifest)
    print(f"scans: {len(manifest)}  usable: {sum(m['usable'] == 'yes' for m in manifest)}  "
          f"manual: {n_manual}  instances: {len(inc)} {counts}  excluded: {len(instances) - len(inc)}")


if __name__ == "__main__":
    if "--init-manual" in sys.argv:
        init_manual()
    else:
        main()
