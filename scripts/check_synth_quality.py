"""Item-region quality check of synthetic sets against real PIDray items (train split only; L-017).

For each set under data/synth and each class, on a fixed sample of 120 pairings per class (seed 0), inside
the inserted item mask:
    S, V        mean HSV saturation and value
    bright      share of pixels with V > 200
    dark        share of pixels with V < 40
    HF          high-frequency energy: mean |grey - Gaussian blur (sigma 1)| in the mask eroded by 5x5
The same numbers are computed for 200 real PIDray train instances per class (instance masks from
pidray/annotations/xray_train.json). By default only instances in our own train split are used (no image of
our validation split, D-005); --official-train samples from the whole official train split, which reproduces
the table of the 2026-11-21 review (runs/analysis/review_2026-11-21/diag.py). The pairing sample is the same
in both modes.

With --reference (the calibrated composite) and --baseline (set B) the gates G1-G3 of
docs/final_push_agent_brief.md section 5 are evaluated for every set:
    G1  HF <= 1.3 x real
    G2  bright <= reference + 0.05
    G3  S and V within 15 grey levels of the reference, and no further from real than the baseline is

Usage (from the repo root):
    python scripts/check_synth_quality.py multiplicative rwsc concat --official-train --tag review
    python scripts/check_synth_quality.py multiplicative multiplicative_cal rwsc_v3 concat_v3 \
        --reference multiplicative_cal --baseline multiplicative --tag v3
    python scripts/check_synth_quality.py multiplicative multiplicative_cal \
        t3_base=runs/rwsc/t3_base/weights/last.pt --reference multiplicative_cal --baseline multiplicative \
        --tag t3      # a checkpoint rendered on the fly for the sampled pairings (GPU), no set on disk needed
Writes runs/analysis/synth_quality[_<tag>].csv / .md and synth_quality_panel_<class>[_<tag>].jpg
(columns: bag, each set; bottom row: real PIDray examples).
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
from xray_tip import synthesis as S  # noqa: E402

OUT = ROOT / "runs" / "analysis"
CLASSES = S.CLASSES
PIDRAY_NAMES = {"knife": "Knife", "wrench": "Wrench", "scissors": "Scissors"}
REAL = "real PIDray"


def hsv_stats(px: np.ndarray) -> dict:
    """Mean saturation and value and the bright / dark shares of an (N, 3) HSV pixel array."""
    px = px.astype(np.float32)
    return {"S": px[:, 1].mean(), "V": px[:, 2].mean(), "dark": (px[:, 2] < 40).mean(),
            "bright": (px[:, 2] > 200).mean()}


def hf_energy(img: np.ndarray, m: np.ndarray) -> float:
    """Mean |grey - Gaussian blur (sigma 1)| in the mask interior (eroded 5x5, so the outline is excluded).
    Dither and stripe patterns raise it; a smooth item lowers it."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lap = np.abs(g - cv2.GaussianBlur(g, (0, 0), 1.0))
    inner = cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    return float(lap[inner].mean()) if inner.sum() > 20 else np.nan


def real_reference(rng: random.Random, n: int, official: bool, seed: int):
    """Statistics rows and example crops of real PIDray train items.

    `rng` is always advanced by sampling from the whole official train split, exactly as the 2026-11-21
    review did, so the pairing sample drawn afterwards is the same in both modes. Unless `official`, the
    instances actually measured are drawn (own generator, same seed) from our train split only."""
    d = json.loads((ROOT / "pidray" / "annotations" / "xray_train.json").read_text())
    cats = {c["id"]: c["name"] for c in d["categories"]}
    ims = {i["id"]: i for i in d["images"]}
    ours = set((ROOT / "data" / "pidray_yolo" / "splits" / "train.txt").read_text().split())
    rng2 = random.Random(seed)
    rows, crops = [], {}
    for cls in CLASSES:
        anns = [a for a in d["annotations"] if cats[a["category_id"]] == PIDRAY_NAMES[cls] and a["segmentation"]]
        chosen = rng.sample(anns, n)
        if not official:
            chosen = rng2.sample([a for a in anns if ims[a["image_id"]]["file_name"] in ours], n)
        px, hfs, crops[cls] = [], [], []
        for a in chosen:
            img = cv2.imread(str(ROOT / "pidray" / "train" / ims[a["image_id"]]["file_name"]))
            m = np.zeros(img.shape[:2], np.uint8)
            for poly in a["segmentation"]:
                cv2.fillPoly(m, [np.round(np.array(poly).reshape(-1, 2)).astype(np.int32)], 1)
            px.append(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[m > 0][::4])
            hfs.append(hf_energy(img, m))
            if len(crops[cls]) < 6:
                x, y, w, h = map(int, a["bbox"])
                crops[cls].append(img[max(y - 15, 0):y + h + 15, max(x - 15, 0):x + w + 15])
        rows.append({"cls": cls, "set": REAL, **hsv_stats(np.concatenate(px)), "HF": np.nanmean(hfs)})
    return rows, crops


def parse_sets(specs: list[str]) -> tuple[list[str], dict]:
    """Split the command-line sets into names and, for `name=weights.pt` entries, loaded Fusers.
    A Fuser entry is rendered on the fly for the sampled pairings only (no files written), with the item
    calibration stored in its checkpoint: a quick gate check of a short training test."""
    names, fusers = [], {}
    for s in specs:
        name, _, weights = s.partition("=")
        names.append(name)
        if weights:
            from xray_tip.rwsc import Fuser
            fusers[name] = Fuser(weights)
    return names, fusers


def set_statistics(sets: list[str], sub: dict[str, list[dict]], n_panel: int = 4, fusers: dict | None = None):
    """Item-region statistics of every set on the pairing sample, and the tiles for the class panels."""
    items = {i.instance_id: i for i in S.load_items()}
    fusers = fusers or {}
    rows, panel = [], {c: [] for c in CLASSES}
    for cls in CLASSES:
        acc = {s: ([], []) for s in sets}
        for k, p in enumerate(sub[cls]):
            bag, _, alpha, box = S.place(p, items)
            m = alpha >= 0.5
            x0, y0, x1, y1 = box
            sl = (slice(max(y0 - 15, 0), y1 + 15), slice(max(x0 - 15, 0), x1 + 15))
            tiles = [bag[sl]]
            for s in sets:
                if s in fusers:  # same code path as make_synthetic.py render
                    img = fusers[s](bag, S.place(p, items, fusers[s].calibration)[1], alpha)
                else:
                    img = cv2.imread(str(ROOT / "data" / "synth" / s / "images" / f"{p['sample_id']}.png"))
                assert img is not None and img.shape == bag.shape, f"{s}/{p['sample_id']}: missing or wrong size"
                acc[s][0].append(cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[m][::2])
                acc[s][1].append(hf_energy(img, m))
                tiles.append(img[sl])
            if k < n_panel:
                panel[cls].append(tiles)
        for s in sets:
            rows.append({"cls": cls, "set": s, **hsv_stats(np.concatenate(acc[s][0])), "HF": np.nanmean(acc[s][1])})
    return rows, panel


def _fit(img: np.ndarray, s: int = 230) -> np.ndarray:
    h, w = img.shape[:2]
    r = min(s / h, s / w)
    im = cv2.resize(img, None, fx=r, fy=r, interpolation=cv2.INTER_CUBIC if r > 1 else cv2.INTER_AREA)
    t = np.full((s, s, 3), 255, np.uint8)
    t[:im.shape[0], :im.shape[1]] = im
    return t


def save_panels(sets: list[str], panel: dict, crops: dict, suffix: str) -> list[Path]:
    """One image per class: rows = pairings, columns = bag and every set; last row = real PIDray items."""
    paths = []
    for cls in CLASSES:
        grid = [np.hstack([_fit(t) for t in tiles]) for tiles in panel[cls]]
        width = max(grid[0].shape[1], 6 * 230)
        pad = lambda im: np.hstack([im, np.full((im.shape[0], width - im.shape[1], 3), 255, np.uint8)])  # noqa: E731
        head = np.full((28, width, 3), 255, np.uint8)
        for k, name in enumerate(["bag"] + sets):
            cv2.putText(head, name[:22], (k * 230 + 5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        real = np.hstack([_fit(c) for c in crops[cls]])
        head2 = np.full((28, width, 3), 255, np.uint8)
        cv2.putText(head2, f"real PIDray train {cls}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
        path = OUT / f"synth_quality_panel_{cls}{suffix}.jpg"
        cv2.imwrite(str(path), np.vstack([head] + [pad(g) for g in grid] + [head2, pad(real)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 92])
        paths.append(path)
    return paths


def gates(df: pd.DataFrame, reference: str, baseline: str) -> pd.DataFrame:
    """Gates G1-G3 (brief section 5) per set and class. `reference` = calibrated composite, `baseline` = set B."""
    rows = []
    for cls in CLASSES:
        t = df[df.cls == cls].set_index("set")
        real, ref, base = t.loc[REAL], t.loc[reference], t.loc[baseline]
        for s in t.index:
            if s == REAL:
                continue
            r = t.loc[s]
            g1 = r.HF <= 1.3 * real.HF
            g2 = r.bright <= ref.bright + 0.05
            near_ref = abs(r.S - ref.S) <= 15 and abs(r.V - ref.V) <= 15
            near_real = abs(r.S - real.S) <= abs(base.S - real.S) and abs(r.V - real.V) <= abs(base.V - real.V)
            rows.append({"cls": cls, "set": s, "G1_HF": bool(g1), "HF_limit": round(1.3 * real.HF, 2),
                         "G2_bright": bool(g2), "bright_limit": round(ref.bright + 0.05, 3),
                         "G3_near_reference": bool(near_ref), "G3_not_further_from_real": bool(near_real),
                         "G3": bool(near_ref and near_real)})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sets", nargs="+", help="folders under data/synth, or name=weights.pt to render on the fly")
    ap.add_argument("--official-train", action="store_true",
                    help="real reference from the whole official train split (reproduces the 2026-11-21 review)")
    ap.add_argument("--reference", help="calibrated composite set for the gates")
    ap.add_argument("--baseline", help="set B for gate G3")
    ap.add_argument("--tag", default="", help="suffix of the output files")
    ap.add_argument("--n", type=int, default=120, help="pairings per class")
    ap.add_argument("--n-real", type=int, default=200, help="real instances per class")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out-dir", help="output folder (default runs/analysis)")
    a = ap.parse_args()
    if a.out_dir:
        global OUT
        OUT = ROOT / a.out_dir
    OUT.mkdir(parents=True, exist_ok=True)
    suffix = f"_{a.tag}" if a.tag else ""
    rng = random.Random(a.seed)
    real_rows, crops = real_reference(rng, a.n_real, a.official_train, a.seed)
    pairs = S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")
    sub = {c: rng.sample([p for p in pairs if p["cls"] == c], a.n) for c in CLASSES}
    a.sets, fusers = parse_sets(a.sets)
    set_rows, panel = set_statistics(a.sets, sub, fusers=fusers)
    df = pd.DataFrame(real_rows + set_rows)
    df.round(3).to_csv(OUT / f"synth_quality{suffix}.csv", index=False)
    real_src = "the official train split" if a.official_train else "our train split (no validation images)"
    lines = ["# Synthetic-set quality check (item region)", "",
             f"{a.n} pairings per class (seed {a.seed}); real reference: {a.n_real} instances per class from "
             f"{real_src}. S, V = mean saturation / value; bright = share V > 200; dark = share V < 40; "
             "HF = high-frequency energy in the mask interior.", ""]
    for cls in CLASSES:
        t = df[df.cls == cls].drop(columns="cls").set_index("set")
        lines += [f"## {cls}", "", t.to_markdown(floatfmt=("", ".1f", ".1f", ".3f", ".3f", ".2f")), ""]
    if a.reference and a.baseline:
        g = gates(df, a.reference, a.baseline)
        g.to_csv(OUT / f"synth_quality_gates{suffix}.csv", index=False)
        lines += [f"## Gates G1-G3 (reference `{a.reference}`, baseline `{a.baseline}`)", "",
                  g.to_markdown(index=False), ""]
    (OUT / f"synth_quality{suffix}.md").write_text("\n".join(lines), encoding="utf-8")
    paths = save_panels(a.sets, panel, crops, suffix)
    print("\n".join(lines))
    print("panels:", ", ".join(p.name for p in paths))


if __name__ == "__main__":
    main()
