"""Generate the team notebooks in notebooks/team/: every function of the project, in pipeline order,
with a markdown explanation before each piece of code.

Code cells are copied from src/ and scripts/ when this script runs (see scripts/nbgen.py), so the
notebooks always match the code: edit the source, then regenerate. The generator fails if any
top-level function or class in src/ or scripts/ is missing from the notebooks.

Each notebook has a settings cell at the top. Slow or file-writing steps (training, rebuilding
data, overwriting results) are off by default; with the defaults a notebook reads the existing
data and runs and writes only to runs/notebooks/ (git-ignored).

Usage (from the repo root):
    python scripts/make_team_notebooks.py            # write the notebooks (no outputs)
    python scripts/make_team_notebooks.py --check    # also run each one with the default settings
                                                     # (outputs are not saved)
"""
from __future__ import annotations

import argparse

from nbgen import ROOT, SETUP, check_coverage, code, execute, header_cell, md, mention, notebook, script_body, \
    src_cell

OUT = ROOT / "notebooks" / "team"
SHOW = "from IPython.display import Image, Markdown, display"


def run_settings(text: str):
    return code("# Settings. Steps marked False are slow or overwrite files in the repo; switch them on deliberately.", text)


# ============================================================================= 00 overview

def nb00() -> list:
    return [
        md("""
        # 00 · Project overview, environment and configuration

        **COSC 635 Project 3: Style-Adaptive X-ray Threat Image Synthesis.** We insert lab-scanned threat items (knife, wrench, scissors) into benign PIDray X-ray bags, label them automatically, and test whether the synthetic images help a detector on **real** PIDray test images.

        ```
        lab isolated item (JPEG) + hand-drawn mask        PIDray benign bag (train split)
                         \\                                 /
                          pairing file (item, bag, rotation, flip, scale, position)
                                            |
                 B: multiplicative TIP   C: RWSC-Fusion   D: concat ablation
                                            |
                     synthetic image + automatic YOLO label (3,000 per method)
                                            |
                 detector (YOLO26s) trained on real + synthetic  ->  real PIDray test sets
        ```

        ## How these notebooks work
        - One notebook per pipeline stage, in the order the work is done (table below).
        - **Code cells are exact copies** of `src/xray_tip/*.py` and `scripts/*.py`, made by `scripts/make_team_notebooks.py`. To change the code, edit the source file and regenerate; edits made here are lost.
        - Each notebook starts with a **settings cell**. Slow steps and steps that overwrite repo files are `False` by default. With the defaults a notebook reads existing data and runs and writes only to `runs/notebooks/` (git-ignored).
        - Kernel: **Python (xray-tip)**. The first code cell finds the repo root and makes it the working directory, so paths match the scripts.
        - Short runnable versions for presenting are in `notebooks/demo/`.

        | # | Notebook | Code it covers | What it produces |
        |---|---|---|---|
        | 00 | overview (this) | configs, CUDA check | — |
        | 01 | lab item library | `scripts/build_lab_library.py` | `data/lab/` masks, cutouts, `instances.csv` |
        | 02 | PIDray dataset | `src/xray_tip/pidray.py` | `data/pidray_yolo/` (3-class YOLO) |
        | 03 | synthesis protocol | `src/xray_tip/synthesis.py`, `scripts/make_synthetic.py` (pairings) | `data/synth/pairings.csv` |
        | 04 | RWSC-Fusion model | `src/xray_tip/rwsc.py` | network, losses, training data, inference |
        | 05 | RWSC-Fusion training | `scripts/train_rwsc.py`, `scripts/eval_rwsc_colour.py` | `runs/rwsc/<name>/` |
        | 06 | render synthetic sets | `scripts/make_synthetic.py` (render), `scripts/preview_synthetic.py` | `data/synth/<method>/` |
        | 07 | synthesis quality | `scripts/analyze_synthesis.py` | style, FID/KID, background preservation |
        | 08 | detector + Experiment A | `src/xray_tip/detector.py` (+ the old `exp_A_real_only` notebook) | `runs/detect/expA_real_only/` |
        | 09 | Experiments B, C, D | `scripts/run_detector.py` | `runs/detect/exp{B,C,D}_*/` |
        | 10 | results comparison | `scripts/compare_runs.py`, `scripts/knife_confusion.py` | comparison tables and charts |
        | 11 | report figures | `scripts/make_report_assets.py` | `docs/figures/` |
        | 12 | midterm report | `scripts/make_midterm_report.py` | `docs/report/midterm_report.docx` |
        | 13 | archive | `src/xray_tip/lab_masks.py` (no longer used), notebook generators | — |
        | 14 | final comparison tools | `scripts/fit_item_calibration.py`, `check_synth_quality.py`, `check_rwsc_losses.py`, `compare_seeds.py`, `analyze_fusion_metrics.py` | `configs/calibration.yaml`, gates, seed tables, fusion metrics |

        ## Fixed project facts (see `docs/decisions.md`)
        | | |
        |---|---|
        | Route (D-001) | Lab scans give isolated threats only; PIDray gives benign backgrounds and all real train/val/test images |
        | Classes (D-002) | `0 knife, 1 wrench, 2 scissors` |
        | Splits (D-005) | Official test sets for final evaluation only; validation from PIDray train; synthesis uses train backgrounds only |
        | Experiments (D-006) | A real only · B + multiplicative composites · C + RWSC-Fusion · D + RWSC ablation (concat). Same detector settings; same pairings for B–D |
        | JPEG (D-008) | Lab JPEGs decoded once, everything derived saved as PNG; JPEG-compression augmentation on all training images |
        | Compute (D-009) | One RTX 5070 (12 GB), PyTorch for CUDA 12.8 |
        """),
        code(SETUP),
        md("## Environment check\n`check_cuda` (from `src/xray_tip/detector.py`, explained in notebook 08) fails loudly if PyTorch cannot use the GPU. On Windows an unpinned `torch` installs the CPU-only wheel; `environment.yml` pins the `+cu128` build."),
        code('''\
        import platform
        import torch, ultralytics, cv2
        from xray_tip.detector import check_cuda

        print("python", platform.python_version(), "| torch", torch.__version__, "| ultralytics", ultralytics.__version__,
              "| opencv", cv2.__version__)
        check_cuda()'''),
        md("""
        ## Portable paths and device selection (`src/xray_tip/paths.py`)
        Files that are tracked or shared (the pairing files, `backgrounds_train.txt`, the `meta.csv` of a synthetic set) store paths relative to the repository root with forward slashes; the first pairing file stored absolute paths of one machine and could not be used anywhere else (L-023).

        - `to_repo_path` is used when writing such a file, `from_repo_path` when reading it (absolute paths from earlier files are still accepted).
        - `pick_device` returns `cuda`, `mps` (Apple Silicon) or `cpu`, whichever is available first; `yolo_device` gives the same choice in the form Ultralytics expects (`0` for the first GPU). The fusion network, the analyses and the detector functions use them instead of a fixed GPU. Full detector training still calls `check_cuda` first.
        """),
        src_cell("src/xray_tip/paths.py", "to_repo_path", "from_repo_path", "pick_device", "yolo_device"),
        code('''\
        print(to_repo_path(ROOT / "pidray/train/xray_00001.png"), "->", from_repo_path("pidray/train/xray_00001.png"))
        print("device:", pick_device(), "| for Ultralytics:", yolo_device())'''),
        md("## Data and runs present on this machine\nPIDray (`pidray/`), the YOLO dataset, synthetic sets, `runs/` and weights are git-ignored, so a fresh clone has only the lab library and the pairing file. `docs/summaries/11_reproduce.md` lists the commands that recreate the rest."),
        code('''\
        need = {"raw lab scans (read-only)": "data/lab/raw", "hand-drawn labels": "data/lab/manual",
                "lab library": "data/lab/instances.csv", "PIDray release": "pidray/annotations",
                "PIDray YOLO dataset": "data/pidray_yolo/split_info.json", "pairing file": "data/synth/pairings.csv",
                "synthetic set B": "data/synth/multiplicative/meta.csv", "synthetic set C": "data/synth/rwsc/meta.csv",
                "synthetic set D": "data/synth/concat/meta.csv", "RWSC weights (C)": "runs/rwsc/rwsc/weights/last.pt",
                "concat weights (D)": "runs/rwsc/concat/weights/last.pt",
                **{f"detector {e}": f"runs/detect/{r}/weights/best.pt" for e, r in
                   [("A", "expA_real_only"), ("B", "expB_multiplicative"), ("C", "expC_rwsc"), ("D", "expD_concat")]}}
        for name, p in need.items():
            print(f"{'ok     ' if (ROOT / p).exists() else 'MISSING'}  {name:28s} {p}")'''),
        md("""
        ## Configuration files
        All hyperparameters live in `configs/`, never in code, so every result has a reproducible setting.

        **`configs/detector.yaml`** — shared by experiments A–D and frozen before A (D-013).

        | key | value | why |
        |---|---|---|
        | `model` | `yolo26s.pt` | newest Ultralytics family, small size fits 12 GB |
        | `imgsz` / `epochs` / `batch` | 640 / 50 / 16 | PIDray images are ~620×450 |
        | `seed`, `deterministic` | 0, true | reproducibility |
        | `patience` | 100 | effectively no early stopping: same budget for every condition |
        | `hsv_h` / `hsv_s` / `hsv_v` | 0.0 / 0.3 / 0.4 | colour encodes material in X-ray: no hue shift, small saturation jitter (D-011) |
        | `jpeg_aug` | quality 60–95, p 0.5 | lab scans are JPEG, PIDray is PNG: stop the detector from using compression as a cue (D-008) |
        | `data.*` | val 10% of train, negatives 25% of positives, seed 0 | PIDray conversion (notebook 02) |

        **`configs/synthesis.yaml`** — the synthesis protocol (D-017): 1,000 images per class, zoom 0.4–1.5×, ≥ 90% of the item on the bag, seed 0, pairing file path.

        **`configs/rwsc.yaml`** — RWSC-Fusion training (D-018): 64 feature channels (32 into the EA-Dense block), 256×256 crops, batch 8, 12,000 iterations, Adam lr 1e-4, bf16 autocast, `w1 = w2 = 1`, `lambda_ll = 30` (L-016). Since 2026-11-21 it holds the **v3** loss settings (D-024): calibrated items, luminance windows 1/3/7, log-gradient term (λ 10), pointwise saturation term, background term (λ 10). **`configs/rwsc_v2.yaml`** keeps the v2 settings of the first C and D (one 7×7 window, the paper's global L_CSD, no extra terms, raw items).

        **`configs/calibration.yaml`** — per-class, per-channel item exponents (D-021), written by `scripts/fit_item_calibration.py`. **`configs/final_runs.yaml`** — the detector runs of each condition and seed for the final comparison (D-023).
        """),
        code('''\
        import yaml
        for f in ["detector", "synthesis", "rwsc", "rwsc_v2", "calibration", "final_runs"]:
            print(f"--- configs/{f}.yaml\\n" + (ROOT / "configs" / f"{f}.yaml").read_text())'''),
        md("## Pipeline figure"),
        code(SHOW + '\ndisplay(Image(filename=str(ROOT / "docs/figures/01_pipeline/pipeline_diagram.png"), width=1000))'),
        md("""
        ## Headline results so far (one seed, pairing file v2; `docs/summaries/07_results.md`)
        Overall mAP@0.5:0.95 on the real test sets:

        | exp | training data | test_easy | test_hard | test_hidden |
        |---|---|---|---|---|
        | A | real only | 0.713 | 0.752 | 0.598 |
        | B | + 3,000 multiplicative TIP | **0.778** | **0.780** | **0.616** |
        | C | + 3,000 RWSC-Fusion | 0.731 | 0.760 | 0.599 |
        | D | + 3,000 concat ablation | 0.752 | 0.776 | 0.611 |

        Almost all of the gain is on knives, the weakest class (L-012). Notebook 10 rebuilds these tables from the run files.
        """),
    ]


# ============================================================================= 01 lab library

def nb01() -> list:
    P = "scripts/build_lab_library.py"
    return [
        md("""
        # 01 · Lab threat-item library (`scripts/build_lab_library.py`)

        **Input:** the lab scans of isolated items. The raw scans in `data/lab/raw/` are **read-only**. The team copied the usable scans to `data/lab/manual/<n>.jpg` (sequential names, D-015) and drew one polygon per item in labelme / X-AnyLabeling (`<n>.json`, D-012).

        **Output** (`data/lab/`): `manifest.csv` (one row per scan), `instances.csv` (one row per item), full-size `masks/`, white-background `cutouts/` + `cutout_masks/` (crops used for synthesis), `overlays/` for visual checks.

        **Rules**
        - Only scans with a hand-drawn label are used; nothing is generated automatically (D-016). The old automatic masks are in notebook 12.
        - The JPEG is decoded once; every derived file is PNG (D-008, L-001).
        - Labels: exactly `knife`, `wrench`, `scissors`; an optional `hole` polygon is cut out of the item that contains it. In practice no holes were drawn (L-014), which is harmless for multiplicative blending (white = full transmission).

        **Result:** 37 scans, 44 items: 19 knives, 8 wrenches, 17 scissors.
        """),
        code(SETUP),
        run_settings('''\
        REBUILD = False   # True: rerun main(), which deletes and rewrites data/lab/{masks,cutouts,cutout_masks,overlays}
                          # and the two CSVs (tracked in git; identical output if the labels did not change)
        EXAMPLE = "1"     # a scan copy in data/lab/manual/ to walk through'''),
        md("## Imports and constants\n`CLASS_IDS` follows the class order of D-002. `CUTOUT_MARGIN` is the white border (px) kept around each item crop."),
        header_cell(P),
        md("## File names\nManual copies are named `1.jpg`, `2.jpg`, …; `manual_filename_map.csv` maps them back to the raw scan names (`2011-01-01-004734-6.jpg`: the scanner clock was never set, L-006). The number after the last dash is the scan number used in instance ids (`scan06_i1`)."),
        src_cell(P, "raw_names", "scan_number"),
        md("""
        ## Rasterising the hand-drawn polygons
        `load_manual` reads one labelme JSON and returns `[(class, mask)]`, one binary mask per item at full scan resolution:
        1. Every shape must be a polygon with ≥ 3 points; any other shape type or label is an error (the script refuses to guess).
        2. `cv2.fillPoly` fills each polygon into its own 0/1 mask.
        3. Each `hole` polygon is assigned to the item it overlaps most and set to 0 there.
        """),
        src_cell(P, "load_manual"),
        md("### Try it on one scan"),
        code('''\
        import matplotlib.pyplot as plt

        names = raw_names()
        img = cv2.imread(str(MANUAL_DIR / f"{EXAMPLE}.jpg"))
        items = load_manual(MANUAL_DIR / f"{EXAMPLE}.json", img.shape[:2])
        raw = names[f"{EXAMPLE}.jpg"]
        print(f"{EXAMPLE}.jpg = raw {raw} = scan {scan_number(raw)}; items: {[(c, int(m.sum())) for c, m in items]}")
        fig, axes = plt.subplots(1, 1 + len(items), figsize=(5 * (1 + len(items)), 4))
        axes = np.atleast_1d(axes)
        axes[0].imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); axes[0].set_title("scan copy")
        for ax, (cls, m) in zip(axes[1:], items):
            ax.imshow(m, cmap="gray"); ax.set_title(f"{cls} mask")
        for ax in axes:
            ax.axis("off")
        plt.show()'''),
        md("""
        ## Building the library: `main()`
        For every labelled scan (sorted by manual number):
        1. Decode the JPEG once and rasterise its polygons.
        2. For each item `k`: save the full mask; crop the bounding box plus `CUTOUT_MARGIN`; set everything outside the mask to white (255) — white means "no attenuation" in an X-ray image, so the cutout can be multiplied into a bag; save crop and crop mask as PNG.
        3. Draw a coloured overlay with box and label per scan, and a tile for `overlays/overview.jpg`.
        4. Write `manifest.csv` and `instances.csv` and print the class counts.

        It first deletes the four generated folders, so stale items never survive a relabel. `manual/` is never written.
        """),
        src_cell(P, "main"),
        code('''\
        if REBUILD:
            main()'''),
        md("## What the library contains"),
        code(SHOW, '''
        import pandas as pd

        inst = pd.read_csv(ROOT / "data/lab/instances.csv")
        print(inst["class"].value_counts().to_dict(), "items from", inst.scan.nunique(), "scans")
        display(inst.head())
        display(inst.groupby("class")[["bbox_w", "bbox_h", "area_px"]].median().rename(columns=lambda c: "median " + c))
        display(Image(filename=str(ROOT / "data/lab/overlays/overview.jpg"), width=1100))'''),
    ]


# ============================================================================= 02 pidray

def nb02() -> list:
    P = "src/xray_tip/pidray.py"
    return [
        md("""
        # 02 · PIDray → 3-class YOLO dataset (`src/xray_tip/pidray.py`)

        PIDray (IJCV 2023) is the source of all **real** images: training/validation data, the official test sets, and the benign bags we insert items into.

        **Input:** `pidray/` (git-ignored; `pidray.zip` from the authors' Google Drive): `annotations/xray_train.json`, `xray_test_{easy,hard,hidden}.json` (COCO format) and the PNG folders `train/`, `easy/`, `hard/`, `hidden/`.

        **Output:** `data/pidray_yolo/` with `images/<split>/` (hard links, no extra disk), `labels/<split>/*.txt` (YOLO; an empty file = no target), `data.yaml` (train/val) + `data_test_*.yaml`, `splits/*.txt` (including `backgrounds_train.txt`, the synthesis bag pool) and `split_info.json`.

        **Rules (D-002, D-005)**
        - Only knife, wrench and scissors are labelled. Images with other PIDray classes stay in; those objects become ordinary bag clutter.
        - Validation = fixed random 10% of the official train split (seed 0). It is random by image, so it is optimistic (L-011).
        - Training = every remaining train image with a target + negatives (no target) equal to 25% of that number, so the detector also sees clean bags.
        - The three official test sets are converted untouched and used only for final evaluation. Synthesis backgrounds come only from train-split negatives.
        """),
        code(SETUP),
        run_settings('''\
        REBUILD = False   # True: delete and rebuild data/pidray_yolo/ (~20 s). False: reuse it if it was built with the same settings'''),
        md("## Imports and constants\n`TEST_SETS` maps our split names to the annotation file and image folder of each official test set."),
        header_cell(P),
        md("## Helpers\n- `_link`: hard-link an image into the dataset (falls back to copying across drives).\n- `_load`: read one COCO file and keep only our classes. PIDray category names are matched case-insensitively and remapped to our ids; crowd annotations are skipped. Returns the image list and `{image_id: [(class, [x, y, w, h])]}`."),
        src_cell(P, "_link", "_load"),
        md("""
        ## Writing one split
        For each image: link it, then convert each COCO box (top-left `x, y`, width, height in pixels) to a YOLO line (`class cx cy w h`, normalised by image size). Boxes are clipped to the image first; boxes thinner than 1 px after clipping are dropped. Returns per-class counts.
        """),
        src_cell(P, "_write_split"),
        md("""
        ## Building the dataset
        1. If `split_info.json` exists with the **same settings**, return it (no rebuild). Different settings raise an error unless `rebuild=True`, so a stale dataset is never used silently.
        2. Shuffle the train images (sorted by id first, so the order is reproducible), take `val_fraction` for validation.
        3. Split the rest into positives and negatives; keep `neg_ratio × positives` negatives for training.
        4. Write train, val and the three test sets; write the split lists. **All** train negatives not used for validation go to `backgrounds_train.txt`; notebook 03 additionally removes the ones already used as real training negatives.
        5. Write the YOLO yaml files (one per test set, so Ultralytics can evaluate each with `split="test"`).
        """),
        src_cell(P, "build_yolo_dataset"),
        code('''\
        import pandas as pd
        import yaml

        d = yaml.safe_load((ROOT / "configs/detector.yaml").read_text())["data"]
        DATA_DIR = ROOT / d["out_dir"]
        info = build_yolo_dataset(ROOT / d["pidray_root"], DATA_DIR, d["val_fraction"], d["neg_ratio"], d["seed"],
                                  rebuild=REBUILD)
        stats = pd.DataFrame(info["splits"]).T[["images", "images_with_target"] + CLASSES].astype(int)
        stats["negatives"] = stats["images"] - stats["images_with_target"]
        print("synthesis background pool (train-split negatives not in val):", info["n_background_pool"])
        stats'''),
        md("## Check the labels on a few training images\nSame check as in the Experiment A notebook: boxes must sit on the objects."),
        code('''\
        import random
        import cv2
        import matplotlib.pyplot as plt

        colors = {0: (220, 50, 50), 1: (40, 120, 220), 2: (40, 170, 60)}
        labels_dir = DATA_DIR / "labels" / "train"
        positives = [p for p in sorted(labels_dir.glob("*.txt")) if p.read_text().strip()]
        fig, axes = plt.subplots(2, 3, figsize=(15, 8))
        for ax, lp in zip(axes.flat, random.Random(1).sample(positives, 6)):
            img = cv2.cvtColor(cv2.imread(str(DATA_DIR / "images" / "train" / (lp.stem + ".png"))), cv2.COLOR_BGR2RGB)
            h, w = img.shape[:2]
            for line in lp.read_text().splitlines():
                c, cx, cy, bw, bh = line.split()
                c, cx, cy, bw, bh = int(c), float(cx) * w, float(cy) * h, float(bw) * w, float(bh) * h
                p0, p1 = (int(cx - bw / 2), int(cy - bh / 2)), (int(cx + bw / 2), int(cy + bh / 2))
                cv2.rectangle(img, p0, p1, colors[c], 2)
                cv2.putText(img, CLASSES[c], (p0[0], max(p0[1] - 4, 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, colors[c], 2)
            ax.imshow(img); ax.set_title(lp.stem); ax.axis("off")
        fig.tight_layout()
        plt.show()'''),
    ]


# ============================================================================= 03 synthesis protocol

def nb03() -> list:
    P, M = "src/xray_tip/synthesis.py", "scripts/make_synthetic.py"
    return [
        md("""
        # 03 · Synthesis protocol: placing lab items into PIDray bags (`src/xray_tip/synthesis.py`)

        This is threat image projection (TIP). For every synthetic image we choose a bag, an item, a rotation, a flip, a scale and a position, and store all of it in **the pairing file** `data/synth/pairings.csv`. Experiments B, C and D render the same 3,000 rows and differ **only** in how item and bag are blended (D-006, D-017).

        | step | function | rule |
        |---|---|---|
        | items | `load_items` | the 44 hand-labelled lab items, cycled evenly within each class |
        | bags | `background_pool` | PIDray train images with none of our classes, minus the negatives already used as real training images: 14,861 bags, each used at most once |
        | where | `bag_mask` | ≥ 90% of the item must lie on the bag/contents region |
        | how big | `real_long_sides` + `rotated_long_side` | item long side drawn from real PIDray boxes of the same class, zoom limited to 0.4–1.5× |
        | geometry | `transform_item` | random rotation 0–360°, horizontal flip, ~1 px feathered edge |
        | blend | `blend` | B: multiplicative (bag × item / 255); alpha paste for figures only; C/D: a network (notebook 04) |
        | label | `place` + `yolo_line` | box from the transformed mask, so labels are automatic |

        1,000 images per class, one item per image, seed 0 (`configs/synthesis.yaml`).
        """),
        code(SETUP),
        run_settings('''\
        REGENERATE_PAIRINGS = False   # True: overwrite data/synth/pairings.csv (tracked in git; deterministic, seed 0)
        SAMPLE_ID = "syn_00024"       # a pairing row to walk through'''),
        md("## Imports and constants"),
        header_cell(P),
        md("## Inputs\n`Item` holds one lab cutout (BGR, white outside the item) and its 0/1 mask. `load_items` reads all 44 from `data/lab/instances.csv` (notebook 01)."),
        src_cell(P, "Item", "load_items"),
        code('''\
        import matplotlib.pyplot as plt
        items = load_items()
        by_id = {i.instance_id: i for i in items}
        print({c: sum(i.cls == c for i in items) for c in CLASSES})
        fig, axes = plt.subplots(1, 6, figsize=(18, 3))
        for ax, it in zip(axes, items[::8]):
            ax.imshow(cv2.cvtColor(it.image, cv2.COLOR_BGR2RGB)); ax.set_title(f"{it.instance_id} ({it.cls})"); ax.axis("off")
        plt.show()'''),
        md("""
        ## Where an item may go: `bag_mask`
        The PIDray background is near-white; the bag and its contents are darker. Steps: grey + 5×5 median filter (PIDray bags have fine speckle that would otherwise join into one region covering the whole image) → threshold `< 225` → open (remove specks) → close with a 31 px disk (join the bag) → keep the largest component → fill holes → dilate 31 px to include the bag's faint outer layers.
        """),
        src_cell(P, "bag_mask"),
        md("""
        ## How big: the real size distribution
        `real_long_sides` collects the long side (px) of every real training box per class. Each synthetic item draws its target size from this list, so synthetic and real objects have similar sizes (medians: knife 177, wrench 188, scissors 168 px). Reads every positive training image's size, so it takes ~30 s.
        """),
        src_cell(P, "real_long_sides"),
        code('''\
        real = ROOT / "data/pidray_yolo"
        sizes = real_long_sides(real / "labels" / "train", real / "images" / "train")
        {c: (len(v), round(float(np.median(v)), 1)) for c, v in sizes.items()}'''),
        md("""
        ## Geometry: `transform_item` and `rotated_long_side`
        `transform_item` flips, scales (area interpolation when shrinking), and rotates onto a square canvas big enough for any angle (white border, so the background stays neutral), then crops to the item with 3 px padding. The mask becomes a soft alpha: a Gaussian blur of σ 0.7 px gives a ~1 px feathered edge (D-008: hide the JPEG-blocky mask border); pixels inside the mask keep alpha ≥ 0.5 and faint blur outside below 0.25 is dropped.

        `rotated_long_side` predicts the long side after rotation **before** scaling, by rotating the mask's pixel coordinates; the scale is then `target / rotated_long_side`. It mirrors first when `flip` is set — ignoring the flip was the v1 bug that gave ±11% size errors (L-015, fixed in pairing file v2).
        """),
        src_cell(P, "transform_item", "rotated_long_side"),
        code('''\
        it = by_id["scan41_i2"]
        fig, axes = plt.subplots(1, 4, figsize=(16, 4))
        for ax, (angle, flip) in zip(axes, [(0, False), (45, False), (45, True), (200, True)]):
            img, a = transform_item(it, angle, flip, 0.8)
            pred = rotated_long_side(it, angle, flip) * 0.8
            ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            ax.set_title(f"angle {angle}, flip {flip}: long side {max(a.shape) - 6} px (predicted {pred:.0f})", fontsize=9)
            ax.axis("off")
        plt.show()'''),
        md("""
        ## The pairing file
        `make_pairings` creates the rows:
        - class order: 1,000 of each class, shuffled; within a class the items are shuffled once and then cycled, so every item is used about equally often (wrench items ~125× each, L-014);
        - bags: shuffled once and consumed in order, each at most once;
        - per row: random angle and flip, target size from the real distribution, scale clamped to `scale_range`; up to `max_tries` random positions until ≥ `min_inside` of the item is on the bag; if the item does not fit or no position works, the next bag is tried.

        `save_pairings` / `load_pairings` write and read the CSV (numbers parsed back to int/float).
        """),
        src_cell(P, "PAIR_FIELDS", "make_pairings", "save_pairings", "load_pairings"),
        md("""
        `background_pool` lists the bags that may be used: `backgrounds_train.txt` minus the images already in the real training split (D-005: no image appears as both a real negative and a synthetic background). The pairing file and `backgrounds_train.txt` store paths relative to the repository root; `load_pairings` and `background_pool` return absolute paths for this machine (L-023, notebook 00).
        """),
        src_cell(P, "background_pool"),
        md("### Try it: a mini pairing file (2 per class on 30 bags; not saved)"),
        code('''\
        import pandas as pd

        pool = background_pool(real)
        print("background pool:", len(pool))
        pd.DataFrame(make_pairings(items, pool[:30], 2, sizes, seed=1))'''),
        md("""
        ## Script: `scripts/make_synthetic.py pairings`
        - `cmd_pairings` loads items, pool and real sizes, calls `make_pairings` with `configs/synthesis.yaml`, and writes `data/synth/pairings.csv`.

        Command line: `python scripts/make_synthetic.py pairings`. The rendering half of the script is in notebook 06.
        """),
        header_cell(M),
        src_cell(M, "cmd_pairings"),
        code('''\
        cfg = yaml.safe_load((ROOT / "configs/synthesis.yaml").read_text())
        if REGENERATE_PAIRINGS:
            cmd_pairings(cfg)
        pairs = load_pairings(ROOT / cfg["pairings"])
        df = pd.DataFrame(pairs)
        print(len(df), "pairings;", df.cls.value_counts().to_dict(), "; flipped:", int(df.flip.sum()),
              "; distinct bags:", df.background.nunique())
        df.head()'''),
        md("""
        ## Item calibration (D-021): making lab metal as dense as PIDray metal
        Real PIDray metal is near-black; our lab scanner renders the same metal mid-blue (L-003). `calibrate_item` raises the item image to a per-channel exponent, `255·(item/255)^k`: this is the paper's item exponent `w1` (Eq. 12) applied to the image. k > 1 darkens the item; white (full transmission) stays white, so the canvas background is untouched. `load_calibration` reads the per-class exponents from `configs/calibration.yaml`, which `scripts/fit_item_calibration.py` fits on train-split statistics (notebook 14): knife R/G/B 3.5 / 2.5 / 2.0, wrench 3.25 / 2.5 / 3.0, scissors 1 / 1 / 1 (L-018).

        Calibration is **off unless a calibration is passed** (`place(..., calibration)`, `make_synthetic.py render --calibration`), so the original B, C and D sets are reproduced unchanged. The calibrated sets are B+ (`multiplicative_cal`), C3 and D3.
        """),
        src_cell(P, "load_calibration", "calibrate_item"),
        code('''\
        calib = load_calibration(ROOT / "configs/calibration.yaml")
        print(calib)   # class -> (k_B, k_G, k_R), OpenCV channel order
        knife, wrench = (next(i for i in items if i.cls == c) for c in ["knife", "wrench"])
        fig, axes = plt.subplots(1, 4, figsize=(16, 4))
        for ax, (it, on) in zip(axes, [(knife, False), (knife, True), (wrench, False), (wrench, True)]):
            ax.imshow(cv2.cvtColor(calibrate_item(it.image, calib[it.cls] if on else None), cv2.COLOR_BGR2RGB))
            ax.set_title(f"{it.instance_id} ({it.cls}): {'calibrated' if on else 'raw lab item'}", fontsize=9)
            ax.axis("off")
        plt.show()'''),
        md("""
        ## Compositing one row
        - `place` loads the bag, transforms the item, and puts it on a white **item canvas** and an **alpha canvas** of the bag's size. The label box is the extent of alpha ≥ 0.5. With a `calibration` the item canvas holds the calibrated item (the label is the same either way).
        - `blend` mixes inside the alpha: `multiplicative` = bag × item / 255. X-ray transmission multiplies for stacked objects (I = I₀·e^(−μh), RWSC-Fusion Eq. 4), so white item pixels (full transmission) leave the bag unchanged and dense parts darken it. `alpha` = plain copy-paste (figures only: it pastes the white inside scissor loops, L-014).
        - `yolo_line` writes the YOLO label; `overlap_density` = mean darkness of the bag under the item (0 empty bag area … 1 dense contents), saved in `meta.csv` for analysis.
        - `write_dataset` writes the `data.yaml` that trains on real PIDray train **plus** this synthetic folder, validating on real val.
        """),
        src_cell(P, "place", "blend", "yolo_line", "overlap_density", "write_dataset"),
        code('''\
        pair = next(p for p in pairs if p["sample_id"] == SAMPLE_ID)
        bag, item_canvas, alpha, box = place(pair, by_id)
        H, W = bag.shape[:2]
        mult = blend(bag, item_canvas, alpha, "multiplicative")
        labelled = mult.copy()
        cv2.rectangle(labelled, box[:2], box[2:], (0, 0, 230), 2)
        print(pair["instance_id"], pair["cls"], "| label:", yolo_line(pair["cls"], box, W, H),
              "| overlap density:", round(overlap_density(bag, alpha), 3))
        fig, axes = plt.subplots(1, 4, figsize=(20, 4.5))
        for ax, im, t in zip(axes, [bag, blend(bag, item_canvas, alpha, "alpha"), mult, labelled],
                             ["bag", "alpha paste", "multiplicative (B)", "B + automatic box"]):
            ax.imshow(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); ax.set_title(t); ax.axis("off")
        plt.show()'''),
    ]


# ============================================================================= 04 rwsc model

def nb04() -> list:
    P = "src/xray_tip/rwsc.py"
    return [
        md("""
        # 04 · RWSC-Fusion: our reimplementation (`src/xray_tip/rwsc.py`)

        RWSC-Fusion (Duan et al., CVPR 2023) learns to fuse a threat item into a bag so the result looks like a real scan from the bag's scanner. **No official code or weights exist (L-013)**: everything here is implemented from the paper's text and figures; gaps the paper leaves open are filled in and listed in L-013.

        Inputs (all 256×256 during training, any size at inference — the network never down-samples):
        - `I_f` the item on a white canvas, `I_b` the bag, `M` the item mask.

        Output: the fused image `I_fb`, plus reconstructions of `I_f` and `I_b` (used only by the reconstruction loss).

        Training is **unsupervised**: there are no ground-truth fused images. The losses (below) encode physics (luminance should multiply) and colour (saturation should combine sensibly).

        Experiment D's ablation (`ConcatFusion`) replaces the RWSC module by plain concatenation; everything else is identical.
        """),
        code(SETUP),
        run_settings('''\
        SAMPLE_ID = "syn_00024"   # pairing used for the inference example
        WEIGHTS = ROOT / "runs/rwsc/rwsc/weights/last.pt"   # trained network for experiment C'''),
        md("## Imports"),
        header_cell(P),
        md("""
        ## Encoder / decoder building blocks
        - **Edge attention (Eq. 5–6):** `w = sigmoid(mean_c |AvgPool3×3(F) − F|)`, `F̃ = w·F`. A pixel that differs from its neighbourhood (an edge) gets a larger weight, so thin metal edges are emphasised.
        - **EA-Dense block:** four densely connected 3×3 conv layers (growth 16, LeakyReLU 0.2); each sees all earlier outputs **and** the edge-attended input. Output channels = input + 4×16.
        - `_stage` = Conv → EA-Dense → Conv: used for the shared encoder (3 → 32 → 64 channels) and both decoders (64 → 64 → 3).
        """),
        src_cell(P, "EdgeAttention", "EADense", "_stage"),
        md("""
        ## Fusion: region-wise style control (Eq. 8–9)
        1. `F_fb = conv1×1(F_f ‖ F_b)` mixes item and bag features.
        2. **Mask average pooling:** the mean of `F_fb` inside the item mask (`masked_mean`) is broadcast to a "mean map"; `F_fb − mean` is the "deviation map". The same is done for the bag features **outside** the mask.
        3. Separate 3×3 convs on `[mean ‖ deviation]` predict `γ^fb, β^fb` (item region) and `γ^b, β^b` (bag region).
        4. `γ = M·γ^fb + (1−M)·γ^b` (same for β); output = `γ · InstanceNorm(F_b) + β`.

        So the bag's normalised features are re-styled: inside the item region with statistics of the mixed features, outside with the bag's own statistics — the bag keeps its style, the item takes it on. Instance norm instead of the paper's (unspecified) normalisation: stable for single-image inference (L-013).

        `ConcatFusion` (ablation, experiment D): conv1×1 + conv3×3 on `F_f ‖ F_b`, no mask, no style statistics.
        """),
        src_cell(P, "masked_mean", "RWSCModule", "ConcatFusion"),
        md("## The full network\nShared encoder on both inputs → fusion → `dec_fused` gives `I_fb`; one shared `dec_rec` reconstructs `I_f` and `I_b` from their own features (keeps the encoder informative). Sigmoid outputs in [0, 1]."),
        src_cell(P, "FusionNet"),
        code('''\
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        for fusion in ["rwsc", "concat"]:
            net = FusionNet(fusion).to(dev).eval()
            x = torch.rand(1, 3, 256, 256, device=dev)
            m = torch.zeros(1, 1, 256, 256, device=dev); m[..., 96:160, 64:192] = 1
            with torch.no_grad():
                outs = net(x, x, m)
            print(f"{fusion:6s}: {sum(p.numel() for p in net.parameters()) / 1e6:.2f} M parameters; output shapes",
                  [tuple(o.shape) for o in outs])'''),
        md("""
        ## Losses (Eq. 14–18): `L = λ_LL·L_LL + L_CSD + L_recon (+ λ_bg·L_bg)`
        - **Luminance loss `L_LL`.** With local 7×7 means μ: `l(x, y, w) = (2μ_xμ_y + ε) / (μ_x^(4w) + μ_y² + ε)`, `L_LL = 1 − [log l(I_f, I_fb, w1) + log l(I_b, I_fb, w2)]`. Its optimum is `μ_fb = μ_f^w1 · μ_b^w2`; with `w1 = w2 = 1` (we do not reproduce the paper's per-channel estimate of w) that is exactly the multiplicative X-ray rule.
        - **Colour-saturation loss `L_CSD`.** S = HSV saturation. `D_b = (1−S_fb)/(1−S_f)` should correlate with `1−S_b`, and `D_f = (1−S_fb)/(1−S_b)` with `1−S_f` (correlation coefficient `_cc`). The denominators are clamped at 0.05 for stability.
        - **Reconstruction `L_recon`** = L1 of both reconstructions.
        - **Our deviations (L-016):** with the paper's equal weights the network recoloured bag and item (S and CC are hue-blind). We weight `L_LL` by `λ_LL = 30` (`configs/rwsc.yaml`). `L_bg` (L1 to the bag > 3 px outside the item) exists but is off (`λ_bg = 0`) in v2.

        ### v3 options (D-020; all off by default, so the v2 values are reproduced bit for bit)
        The v2 losses see only 7×7 local means and a scale-invariant saturation correlation, so the network could fill the item with a dot pattern and over-saturate it (L-017). Options of `losses`, set from `configs/rwsc.yaml` through `loss_options`:
        - `ll_windows = (1, 3, 7)`: the luminance loss averaged over window sizes; window 1 is the pixel itself.
        - `ll_eps`: the ε inside `L_LL`. With 10⁻⁴ the per-pixel optimum for dark item values is several times brighter than `I_f·I_b` (L-019); a smaller ε moves it back to the composite.
        - `lam_grad` with `_log_grad`: L1 between the spatial gradients of `log(I_fb + ε)` and `log(I_f·I_b + ε)` on the item mask dilated by `region_dilate` px (`_dilate`). From the paper's Eq. 3–4 (`log I_fb = log I_f + log I_b`). It is exactly zero for the multiplicative composite and ties edges and texture to the item and the bag.
        - `csd = "masked"`: the paper's correlation computed on the dilated item region only (`_cc_masked`); `csd = "pointwise"`: `|(1 − S_fb) − (1 − S_f)(1 − S_b)|` on that region, which does not reward a stronger saturation contrast.
        - `I_f` is the item the network is given: the **calibrated** item when calibration is on (D-021), so with `w1 = w2 = 1` the luminance target is the calibrated composite (B+).

        `scripts/check_rwsc_losses.py` (notebook 14) checks all of this on the CPU.
        """),
        src_cell(P, "_local_mean", "_log_l", "_saturation", "_cc", "_cc_masked", "_dilate", "_log_grad", "losses",
                 "loss_options"),
        md("""
        ## Training data: random (item, bag, mask) triplets
        `TripletDataset` makes a new triplet for every index, deterministically from `seed` and the index: random train-split bag ≥ 256 px, random lab item, random angle/flip, scale 0.5–1.3× (capped so the item fits in the crop), a position with ≥ 90% on the bag (same rules as the pairing file), then a 256×256 crop that contains the whole item with a little random offset. `synthesis` is imported inside the methods because Windows DataLoader workers cannot pickle modules.

        With a `calibration` (v3, D-021) every item is raised to its class's exponents before the triplet is built; the random choices do not depend on it, so the same seed gives the same triplets with raw or calibrated items.

        `to_tensor` / `to_bgr` convert between OpenCV BGR uint8 and RGB float tensors in [0, 1].
        """),
        src_cell(P, "TripletDataset", "to_tensor", "to_bgr"),
        md("""
        ### Optional: adversarial style term (not part of the v3 generators)
        An optional extra from the final-push brief (Phase 7), off in `configs/rwsc.yaml` (`lambda_adv` absent = 0). `PatchDiscriminator` scores 38×38-pixel neighbourhoods as real or fused; `RealItemDataset` supplies 256×256 crops of real PIDray **train-split** images around real knives, wrenches and scissors with their instance masks; `adversarial_losses` are least-squares GAN losses counted only on cells that contain item pixels. `scripts/train_rwsc.py --lambda-adv` adds the generator term after `adv_start` iterations. Whether it was used, and with what result, is in `docs/progress.md`.
        """),
        src_cell(P, "PatchDiscriminator", "adversarial_losses", "RealItemDataset"),
        md("""
        ### Sanity check of the losses on real triplets
        Before training, the losses should prefer a physically plausible composite. Compare three candidate "fused" images: the multiplicative composite `I_f·I_b`, an alpha paste, and the plain bag (reconstructions set to the inputs, so `L_recon = 0`). D-018 recorded this check on its own batch (L_LL 0.960 vs 0.971 / 0.964; L_CSD 0.315 vs 0.548 / 0.553); the numbers below are for this batch.
        """),
        code('''\
        from xray_tip.synthesis import background_pool

        ds = TripletDataset(background_pool(ROOT / "data/pidray_yolo"), 256, 10**6, seed=123)
        i_f, i_b, m = (torch.stack(t) for t in zip(*[ds[k] for k in range(16)]))
        candidates = {"multiplicative": i_f * i_b, "alpha paste": m * i_f + (1 - m) * i_b, "bag only": i_b}
        for name, y in candidates.items():
            L = losses(i_f, i_b, y, i_f, i_b)
            print(f"{name:15s} L_LL {float(L['ll']):.3f}   L_CSD {float(L['csd']):.3f}")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(3, 6, figsize=(15, 7.5))
        for k in range(6):
            for r, t in enumerate([i_f[k], i_b[k], i_f[k] * i_b[k]]):
                axes[r, k].imshow(t.permute(1, 2, 0)); axes[r, k].axis("off")
        axes[0, 0].set_title("rows: item, bag, multiplicative", loc="left")
        plt.show()'''),
        md("""
        ## Inference: `Fuser`
        Loads a checkpoint and fuses an item into a **full-resolution** bag:
        1. crop around the item (32 px padding, at least 256×256, inside the image) — the network is resolution-free, so it runs at native resolution;
        2. run the network on the crop;
        3. paste back with a weight that is 1 on the (7×7-dilated) item and fades out with a σ 1.5 px blur, so pixels more than a few px from the item keep the **original** bag values.

        `return_crop=True` also returns the raw network crop (used for the background-preservation measure in notebook 07). `save_checkpoint` stores weights, the constructor arguments, the iteration and the item calibration used in training; `Fuser.calibration` exposes it, and `make_synthetic.py render` refuses to render a network with other items than it was trained on.
        """),
        src_cell(P, "Fuser", "save_checkpoint"),
        code('''\
        from xray_tip import synthesis as S

        items = {i.instance_id: i for i in S.load_items()}
        pair = next(p for p in S.load_pairings(ROOT / "data/synth/pairings.csv") if p["sample_id"] == SAMPLE_ID)
        bag, item_canvas, alpha, box = S.place(pair, items)
        fuser = Fuser(WEIGHTS, device=dev)   # the class defined above, loading the trained weights
        fused, crop, sl = fuser(bag, item_canvas, alpha, return_crop=True)
        mult = S.blend(bag, item_canvas, alpha, "multiplicative")
        x0, y0, x1, y1 = box
        z = lambda im: cv2.cvtColor(im[max(y0 - 40, 0):y1 + 40, max(x0 - 40, 0):x1 + 40], cv2.COLOR_BGR2RGB)
        fig, axes = plt.subplots(1, 4, figsize=(18, 4.5))
        for ax, im, t in zip(axes, [z(bag), z(mult), z(fused), cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)],
                             ["bag", "multiplicative (B)", "RWSC-Fusion (C), pasted back", "raw network crop"]):
            ax.imshow(im); ax.set_title(t); ax.axis("off")
        plt.show()'''),
    ]


# ============================================================================= 05 rwsc training

def nb05() -> list:
    P, E = "scripts/train_rwsc.py", "scripts/eval_rwsc_colour.py"
    return [
        md("""
        # 05 · Training RWSC-Fusion (`scripts/train_rwsc.py`) and checking its colours (`scripts/eval_rwsc_colour.py`)

        | run (`runs/rwsc/<name>/`) | command | used for |
        |---|---|---|
        | `rwsc` | `python scripts/train_rwsc.py --name rwsc --config configs/rwsc_v2.yaml` | experiment C v2 (λ_LL 30, 12,000 it., ~50 min) |
        | `concat` | `... --name concat --fusion concat --config configs/rwsc_v2.yaml` | experiment D v2 (~40 min) |
        | `rwsc_v1_paperloss` | `... --name rwsc_v1_paperloss --lambda-ll 1 --config configs/rwsc_v2.yaml` | the paper's weights: recolours images (L-016) |
        | `t_ll10`, `t_ll30`, `t_bg1`, `t_ll10_bg1` | `--iterations 1500` + loss weights (v2 config) | short loss-weight tests that chose λ_LL 30 |
        | `t3L_*` | `--iterations 6000` + v3 loss options | tests of the v3 losses on calibrated items (D-020, D-024; notebook 14) |
        | `rwsc_v3` | `python scripts/train_rwsc.py --name rwsc_v3` | the final generator for C3 (settings of `configs/rwsc.yaml`) |
        | `concat_v3` | `python scripts/train_rwsc.py --name concat_v3 --fusion concat` | the final generator for D3 |

        The runs made before 2026-11-21 used the settings now kept in `configs/rwsc_v2.yaml`; `configs/rwsc.yaml` holds the v3 settings.

        Each run directory has `config.yaml` (the exact settings), `losses.csv` (every 50 iterations), `samples/iter_*.jpg` (rows: item as the network sees it, bag, multiplicative composite of the two, network output), `weights/last.pt`, `timings.json`, `status.txt`, and `calibration.yaml` when calibration is on.

        Compute: the full-resolution EA-Dense encoder needs 10.7 GB at batch 8 in fp32, so training runs under **bf16 autocast** (losses in fp32): 0.26 s/iteration (L-013). It cannot share the GPU with a detector run.
        """),
        code(SETUP),
        run_settings('''\
        RUN_SMOKE = True    # 20 iterations, no DataLoader workers, into runs/rwsc/nb_smoke/ (~30 s)
        RUN_FULL = False    # the real 12,000-iteration training (~50 min, GPU-exclusive)
        FULL_ARGS = ["--name", "rwsc_v3_rerun"]        # a new name; e.g. ["--name", "concat_v3_rerun", "--fusion", "concat"]
        RUN_COLOUR_CHECK = True                        # eval_rwsc_colour.py on the trained checkpoints (~1 min)'''),
        md("## Imports\nThe network, dataset and losses come from `src/xray_tip/rwsc.py` (notebook 04); the bag pool from `make_synthetic.py` (notebook 03)."),
        header_cell(P),
        md("## Sample grid\nFor up to 6 triplets of the current batch: item, bag, the multiplicative composite (`I_b·I_f`, the physics reference) and the network output, stacked in a column. Comparing rows 3 and 4 is the quickest visual check for recolouring."),
        src_cell(P, "sample_grid"),
        md("""
        ## Training loop: `main()`
        1. Read `configs/rwsc.yaml`; command-line flags override fusion type, iterations and every loss option (`--help`). An existing run of the same name is **not** replaced unless `--overwrite` is given; the effective config is saved.
        2. `FusionNet` + Adam (lr 1e-4) + cosine decay to 0 over all iterations; seed 0.
        3. `TripletDataset` of length `iterations × batch` (with the item calibration if `calibration` is set), read in order (it is already random per index), `drop_last`.
        4. Each iteration: forward under bf16 autocast → losses in fp32 (`loss_options(cfg)`) → stop if the loss is not finite → backward → gradient clipping at norm 1 → step.
        5. Log every 50 iterations; every `sample_every` iterations save a sample grid and `weights/last.pt` (so an interrupted run still leaves a usable checkpoint).
        6. `status.txt` says training / done / failed.
        """),
        src_cell(P, "main"),
        md("### Smoke test\nSame code path, on a temporary config with 20 iterations and no worker processes."),
        code('''\
        if RUN_SMOKE:
            smoke_cfg = yaml.safe_load((ROOT / "configs/rwsc.yaml").read_text()) | {"iterations": 20, "workers": 0,
                                                                                    "sample_every": 10}
            cfg_path = ROOT / "runs/notebooks/rwsc_smoke.yaml"
            cfg_path.parent.mkdir(parents=True, exist_ok=True)
            cfg_path.write_text(yaml.safe_dump(smoke_cfg))
            sys.argv = ["train_rwsc.py", "--name", "nb_smoke", "--config", str(cfg_path), "--overwrite"]
            main()
        if RUN_FULL:
            sys.argv = ["train_rwsc.py", *FULL_ARGS]
            main()'''),
        md("## The trained runs: loss curves, settings and time"),
        code(SHOW, '''
        import json
        import matplotlib.pyplot as plt
        import pandas as pd

        RUNS = [r for r in ["rwsc_v1_paperloss", "rwsc", "concat", "rwsc_v3", "concat_v3"]
                if (ROOT / f"runs/rwsc/{r}/timings.json").exists()]
        fig, axes = plt.subplots(1, 3, figsize=(16, 3.8))
        for r in RUNS:
            df = pd.read_csv(ROOT / f"runs/rwsc/{r}/losses.csv")
            for ax, k in zip(axes, ["ll", "csd", "recon"]):
                ax.plot(df.iteration, df[k], label=r)
                ax.set_title(f"L_{k}"); ax.set_xlabel("iteration")
        axes[0].legend()
        plt.show()
        pd.DataFrame({r: {k: str(v) for k, v in {**yaml.safe_load((ROOT / f"runs/rwsc/{r}/config.yaml").read_text()),
                                                 **json.loads((ROOT / f"runs/rwsc/{r}/timings.json").read_text())}.items()}
                      for r in RUNS})'''),
        code('''\
        for r in [r for r in ["rwsc_v1_paperloss", "rwsc", "rwsc_v3"] if r in RUNS]:
            print(r, "- last sample grid (rows: item as the network sees it, bag, multiplicative composite, network)")
            display(Image(filename=str(ROOT / f"runs/rwsc/{r}/samples/iter_012000.jpg"), width=900))'''),
        md("""
        ## Colour check of the trained networks (`scripts/eval_rwsc_colour.py`)
        On 48 random triplets (dataset seed 999: new combinations from the same item and background pools as training) it prints for each checkpoint, in grey levels:
        - **outMAE**: change to the bag more than 3 px outside the item (gate G4: ≤ 3);
        - **inMAE**: difference to the reference composite inside the item;
        - **R, G, B**: per-channel mean inside the item relative to the reference (gate G5: 0.93–1.07);
        - **HF / HF_ref** and **bright / bright_ref**: high-frequency energy and share of pixels with V > 200 inside the item, for the network output and for the reference (a dot pattern raises both);
        - the L_LL and L_CSD values.

        Each checkpoint is checked on the items it was trained on (`triplets`): raw items for v1/v2, calibrated items for networks trained with calibration (stored in the checkpoint). The reference is the multiplicative composite of that item and the bag; the rows named `reference ...` are the composite itself. `fuse` runs a checkpoint in chunks; `measures` computes one row.

        This is how λ_LL = 30 was chosen (L-016): the paper weights shift the colour balance (G 1.21, B 0.77), λ_LL 30 brings it close to 1. The v3 loss options were chosen with the same check plus the gates of notebook 14.
        """),
        code('''\
        WEIGHTS = [f"runs/rwsc/{r}/weights/last.pt" for r in
                   ["rwsc_v1_paperloss", "t_bg1", "t_ll10", "t_ll10_bg1", "t_ll30", "rwsc", "concat", "rwsc_v3", "concat_v3"]]
        WEIGHTS = [w for w in WEIGHTS if (ROOT / w).exists()]'''),
        header_cell(E),
        src_cell(E, "triplets", "fuse", "measures", "main"),
        code('''\
        if RUN_COLOUR_CHECK:
            sys.argv = ["eval_rwsc_colour.py", *WEIGHTS]
            main()'''),
    ]


# ============================================================================= 06 render

def nb06() -> list:
    M, V = "scripts/make_synthetic.py", "scripts/preview_synthetic.py"
    return [
        md("""
        # 06 · Rendering the synthetic training sets (`scripts/make_synthetic.py render`)

        Every method renders **the same 3,000 rows** of `data/synth/pairings.csv` (notebook 03), so B, C and D differ only in blending:

        | command | output | experiment |
        |---|---|---|
        | `python scripts/make_synthetic.py render multiplicative` | `data/synth/multiplicative/` | B (~1 min) |
        | `python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc/weights/last.pt` | `data/synth/rwsc/` | C |
        | `python scripts/make_synthetic.py render concat --weights runs/rwsc/concat/weights/last.pt` | `data/synth/concat/` | D |
        | `python scripts/make_synthetic.py render alpha --limit 200` | `data/synth/alpha/` | figures only |
        | `... render multiplicative --calibration configs/calibration.yaml --out multiplicative_cal` | `data/synth/multiplicative_cal/` | B+ (calibrated items, D-021/D-022) |
        | `... render rwsc --weights runs/rwsc/rwsc_v3/weights/last.pt --calibration configs/calibration.yaml --out rwsc_v3` | `data/synth/rwsc_v3/` | C3 |
        | `... render concat --weights runs/rwsc/concat_v3/weights/last.pt --calibration configs/calibration.yaml --out concat_v3` | `data/synth/concat_v3/` | D3 |

        Each set: `images/syn_*.png`, `labels/syn_*.txt` (YOLO), `meta.csv` (pairing row + method, pixel box, image size, overlap density) and `data.yaml` (real PIDray train + this set; real val); calibrated sets also hold a copy of `calibration.yaml`. `data/synth/*/` is git-ignored. Older v1 sets (made with the pairing-file flip bug, L-015) are kept as `*_v1`.

        `render` writes into `data/synth/<method>/` unless `--out` names another folder, so a new set always needs `--out`. The labels are byte-identical across all sets (same pairings).
        """),
        code(SETUP),
        run_settings('''\
        DEMO_LIMIT = 6                                 # render this many rows per method into data/synth/nb_demo_<method>/
        DEMO_METHODS = ["multiplicative", "rwsc"]      # [] to skip
        RENDER_FULL = []                               # e.g. ["multiplicative"]: overwrite the real set (all 3,000 rows)
        WEIGHTS = {"rwsc": "runs/rwsc/rwsc/weights/last.pt", "concat": "runs/rwsc/concat/weights/last.pt"}'''),
        md("## Imports"),
        header_cell(M),
        md("""
        ## `cmd_render`
        For each pairing row (optionally only the first `limit`): `place` the item (calibrated if `calibration` is given), blend it (`S.blend` for multiplicative/alpha, a `Fuser` for rwsc/concat), save the PNG, write the one-line YOLO label, collect metadata. At the end write `meta.csv` and `data.yaml`. Labels come from the placed mask, so they are identical for every set. For a network, the calibration must equal the one stored in its checkpoint (assertion).
        """),
        src_cell(M, "cmd_render"),
        code('''\
        cfg = yaml.safe_load((ROOT / "configs/synthesis.yaml").read_text())
        for method in DEMO_METHODS:
            cmd_render(cfg, method, WEIGHTS.get(method), f"nb_demo_{method}", DEMO_LIMIT)
        for method in RENDER_FULL:
            cmd_render(cfg, method, WEIGHTS.get(method), None, None)'''),
        md("## Contact sheet with labels (`scripts/preview_synthetic.py`)\nA plain script, shown with its command-line arguments replaced by notebook variables: draws the YOLO boxes on the first `n` images of a set and tiles them. The sheet goes to `runs/notebooks/`."),
        code('''\
        SET_DIR = ROOT / "data/synth/multiplicative"
        N_IMAGES = 10
        PREVIEW_OUT = ROOT / "runs/notebooks/preview_multiplicative.jpg"
        PREVIEW_OUT.parent.mkdir(parents=True, exist_ok=True)'''),
        code("# Copied from scripts/preview_synthetic.py (command-line arguments -> notebook variables)\n"
             + script_body(V, {"d = Path(sys.argv[1])": "d = Path(SET_DIR)",
                               "n = int(sys.argv[2]) if len(sys.argv) > 2 else 20": "n = N_IMAGES",
                               'out = Path(sys.argv[3]) if len(sys.argv) > 3 else d / "preview.jpg"':
                                   "out = Path(PREVIEW_OUT)"})),
        code(SHOW + "\ndisplay(Image(filename=str(PREVIEW_OUT), width=1000))"),
        md("## The three rendered sets: same rows, different blending"),
        code('''\
        import matplotlib.pyplot as plt
        import pandas as pd

        metas = {m: pd.read_csv(ROOT / f"data/synth/{m}/meta.csv") for m in ["multiplicative", "rwsc", "concat"]}
        for m, df in metas.items():
            print(f"{m:15s} {len(df)} images  {df.cls.value_counts().to_dict()}  "
                  f"median overlap density {df.overlap_density.median():.3f}")
        r = metas["multiplicative"].iloc[3]
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        for ax, m in zip(axes, metas):
            img = cv2.imread(str(ROOT / f"data/synth/{m}/images/{r.sample_id}.png"))
            crop = img[max(r.box_y0 - 40, 0):r.box_y1 + 40, max(r.box_x0 - 40, 0):r.box_x1 + 40]
            ax.imshow(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)); ax.set_title(f"{m}: {r.sample_id} ({r.cls})"); ax.axis("off")
        plt.show()'''),
    ]


# ============================================================================= 07 synthesis quality

def nb07() -> list:
    P = "scripts/analyze_synthesis.py"
    return [
        md("""
        # 07 · Synthesis quality (`scripts/analyze_synthesis.py`)

        Four analyses, each a sub-command; results go to `runs/analysis/`:

        | command | measures | file |
        |---|---|---|
        | `style multiplicative rwsc concat` | HSV histograms and means of item pixels: lab items vs real PIDray items vs each synthetic set (the scanner-style gap, L-003) | `style_comparison.png/.csv` |
        | `fid multiplicative rwsc concat` | FID and KID of item crops vs real PIDray item crops (Inception-v3 features, GPU) | `fid_kid.csv` |
        | `background --weights W --name N` | how much a fusion network changes the bag > 8 px from the item (MAE, PSNR; the paper's Table 1 measure) | `background_preservation.csv` |
        | `panel --weights W --concat W2` | the side-by-side figure: same item/bag/position, every method | `synthesis_side_by_side.jpg` |

        In this notebook `OUT` is redirected to `runs/notebooks/analysis/`, so recomputing never overwrites the results used in the report. The saved results are shown at the end.
        """),
        code(SETUP),
        run_settings('''\
        SETS = ["multiplicative", "rwsc", "concat"]
        RECOMPUTE_STYLE = False        # ~2 min (reads ~900 PIDray images + 900 per set)
        RECOMPUTE_FID = False          # ~5 min on the GPU (3,000 real + 3,000 crops per set)
        RECOMPUTE_BACKGROUND = False   # ~1 min per network
        RECOMPUTE_PANEL = True         # a few seconds'''),
        md("## Imports and constants"),
        header_cell(P, extra='OUT = ROOT / "runs" / "notebooks" / "analysis"  # notebook only: keep runs/analysis/ untouched'),
        md("""
        ## Scanner style: colour statistics of item pixels
        - `real_item_pixels`: up to 300 real instances per class from PIDray **train**, pixels inside their segmentation polygons (every 4th pixel), as HSV.
        - `lab_item_pixels`: all pixels inside the 44 lab item masks.
        - `synth_item_pixels`: 300 random images per class of a synthetic set; the item mask is recovered by re-running `place` on the stored pairing.
        - `cmd_style` plots hue / saturation / value histograms per class and group and writes the means.

        Finding (L-003, `docs/summaries/07_results.md` 7.5): lab items are much paler and brighter than real PIDray items; RWSC and concat over-saturate; multiplicative is closest to real in brightness for all classes and in saturation for wrenches and scissors.
        """),
        src_cell(P, "real_item_pixels", "lab_item_pixels", "synth_item_pixels", "cmd_style"),
        code('''\
        lab = lab_item_pixels()
        pd.DataFrame({c: {"pixels": len(px), "sat_mean": px[:, 1].mean().round(1), "value_mean": px[:, 2].mean().round(1)}
                      for c, px in lab.items()}).T'''),
        code('''\
        if RECOMPUTE_STYLE:
            cmd_style(SETS)'''),
        md("""
        ## FID and KID on item crops
        - `_crop`: square crop around a box with 25% context on each side.
        - `real_crops`: 1,000 random real boxes per class from PIDray train. `synth_crops`: every image of a set, around its label box.
        - `_inception` / `_features`: ImageNet Inception-v3 with the classifier removed → 2048-d features of 299×299 crops.
        - `_fid`: Fréchet distance between Gaussian fits, ‖μ₁−μ₂‖² + Tr(Σ₁ + Σ₂ − 2(Σ₁Σ₂)^½).
        - `_kid`: unbiased MMD² with a cubic polynomial kernel, averaged over 50 random subsets of 500 (mean ± std; reported ×1000). KID is less biased than FID for small sets.
        - `cmd_fid` merges new rows into `fid_kid.csv`.
        """),
        src_cell(P, "_inception", "_features", "_fid", "_kid", "_crop", "real_crops", "synth_crops", "cmd_fid"),
        md("Quick behaviour check on random 64-d features: identical distributions give ~0, a shifted one does not."),
        code('''\
        rng = np.random.default_rng(0)
        a, b, c = rng.normal(size=(1500, 64)), rng.normal(size=(1500, 64)), rng.normal(0.3, 1, size=(1500, 64))
        print(f"same distribution: FID {_fid(a, b):.2f}, KID {_kid(a, b)[0]:.4f} | shifted: FID {_fid(a, c):.2f}, KID {_kid(a, c)[0]:.4f}")
        if RECOMPUTE_FID:
            cmd_fid(SETS)'''),
        md("## Background preservation and the side-by-side panel\n`cmd_background`: on the first 300 pairings, the raw network crop vs the bag on pixels more than 8 px (17×17 dilation) from the item: MAE, PSNR and SSIM (`ssim_map`: the standard 11×11 Gaussian-window SSIM on grey images, averaged over those pixels). The paper's Table 1 reports MAE 1.938 and PSNR 39.08 dB for this region. `cmd_panel`: two random pairings per class (seed 3), cropped around the item, one column per method; `more` adds further networks and `calibration` the calibrated composite (B+), each network with the items it was trained on.\n\nOn the command line `--tag _v3` writes `*_v3` files instead of replacing the earlier results, and for `fid` the set name `real_vs_real` stands for a second, disjoint set of real train crops (`real_crops(second=True)`), which gives the FID/KID values a scale."),
        src_cell(P, "ssim_map", "cmd_background", "cmd_panel"),
        code('''\
        from IPython.display import Image, display

        W_RWSC, W_CONCAT = "runs/rwsc/rwsc/weights/last.pt", "runs/rwsc/concat/weights/last.pt"
        if RECOMPUTE_BACKGROUND:
            cmd_background(W_RWSC, "rwsc_v2")
            cmd_background(W_CONCAT, "concat")
        if RECOMPUTE_PANEL:
            cmd_panel(W_RWSC, W_CONCAT)
            display(Image(filename=str(OUT / "synthesis_side_by_side.jpg"), width=1100))'''),
        md("## Saved results (`runs/analysis/`, used in the report)"),
        code('''\
        from IPython.display import Image, display
        A = ROOT / "runs/analysis"
        display(pd.read_csv(A / "fid_kid.csv"))
        display(pd.read_csv(A / "background_preservation.csv"))
        display(pd.read_csv(A / "style_comparison.csv").pivot(index="group", columns="class", values="sat_mean"))
        display(Image(filename=str(A / "style_comparison.png"), width=1100))'''),
    ]


# ============================================================================= 08 detector + experiment A

def nb08() -> list:
    P = "src/xray_tip/detector.py"
    return [
        md("""
        # 08 · The shared detector code (`src/xray_tip/detector.py`) and Experiment A

        One module trains and evaluates every detector, so experiments A–D share **exactly** the same settings (D-006, D-013): YOLO26s, 640 px, 50 epochs, batch 16, seed 0, reduced colour augmentation (D-011), JPEG-compression augmentation (D-008). Only the training images change.

        The second half of this notebook is a copy of `notebooks/exp_A_real_only.ipynb` (Experiment A: real PIDray only, the baseline), with its steps switched off by default because `runs/detect/expA_real_only/` already exists.

        Every run directory `runs/detect/<run>/` gets:

        | path | contents |
        |---|---|
        | `summary.md` | one-page overview: settings, versions, timings, best epoch, metric tables, file index — **start debugging here** |
        | `snapshot/` | exact config, data yaml, split counts, versions, `pip freeze`, git commit and uncommitted changes |
        | `logs/` | full train/eval logs, GPU samples (`gpu_*.csv`), `timings.json`, `error_*.txt` tracebacks |
        | `plots/` | training curves, GPU usage, label check |
        | `eval/<split>/`, `eval/errors_<split>.*` | per-test-set curves/confusion/predictions; worst-error galleries |
        | `test_metrics.csv/json`, `weights/` | all metrics per split and class; checkpoints |
        """),
        code(SETUP),
        run_settings('''\
        RUN_SMOKE = False    # 1 epoch on 5% of the data (~2 min) into runs/detect/expA_real_only_smoke/
        FULL_RUN = False     # full Experiment A training (~80 min); creates expA_real_only2, 3, ... (never overwrites)
        RUN_EVAL = False     # re-evaluate run_dir (rewrites its test_metrics and eval/ plots, ~3 min)
        RUN_ERRORS = False   # rebuild the error galleries of run_dir (~1 min)
        RUN_NAME = "expA_real_only"
        NOTES = "Experiment A: real PIDray training data only (baseline for B-D)."'''),
        md("## Imports and constants\n`SPLITS` = validation + the three official test sets, in report order."),
        header_cell(P),
        md("""
        ## Config, CUDA and run bookkeeping
        - `load_config` reads `configs/detector.yaml`.
        - `check_cuda` asserts that PyTorch sees the GPU and can multiply on it, and returns device facts (name, compute capability, memory, compiled architectures — the RTX 5070 needs sm_120, i.e. a CUDA ≥ 12.8 build).
        - `new_run_dir` picks the directory **before** training (`name`, `name2`, …) so logs can be written while training runs.
        - `snapshot` copies config, data yaml and split info and records versions, `pip freeze` and the git state (commit + uncommitted changes), so any result can be traced to its exact code. Settings given on the command line instead of the config file (only the seed, `run_detector.py --seed`, D-023) are saved as `snapshot/overrides.json` and shown in `summary.md`.
        """),
        src_cell(P, "load_config", "check_cuda", "new_run_dir", "snapshot"),
        md("""
        ## Logging every stage
        - `_GpuSampler` runs `nvidia-smi` every 5 s into a CSV while a stage runs (mean utilisation well below ~85% = the GPU waits for data).
        - `recorded(run_dir, stage)` is a context manager around train/eval: it routes Ultralytics and Python warnings into `logs/<stage>_log.txt`, samples the GPU, records wall time and status in `logs/timings.json`, and writes the traceback to `logs/error_<stage>.txt` if the stage crashes (then re-raises).
        """),
        src_cell(P, "_GpuSampler", "recorded"),
        md("""
        ## Training and evaluation
        - `jpeg_augmentations`: an Albumentations `ImageCompression` (quality 60–95, p 0.5) passed to Ultralytics as a custom augmentation, applied to **every** training image, real and synthetic (D-008).
        - `train`: one `YOLO(model).train(...)` with the shared settings; `overrides` exist only for smoke tests. Afterwards it plots training curves and GPU use.
        - `evaluate`: loads `weights/best.pt` (best validation mAP50-95) and runs `model.val` on val and on each official test set (`data_test_*.yaml`, `split="test"`). Collects mAP50, mAP50-95, precision and recall overall and per class into `test_metrics.csv/json`. Test images without targets are included, so false alarms lower precision.
        """),
        src_cell(P, "jpeg_augmentations", "train", "evaluate"),
        md("## Plots\n`plot_training_curves`: each loss (train solid, val dashed), validation metrics with the best epoch marked, and the learning rate, from Ultralytics' `results.csv`. `plot_gpu`: utilisation, memory and temperature over time."),
        src_cell(P, "plot_training_curves", "plot_gpu"),
        md("""
        ## Error galleries
        `error_gallery` predicts on 300 random images of a split (confidence ≥ 0.25), greedily matches predictions to ground truth (same class, IoU ≥ 0.5, highest score first), counts misses (FN) and false alarms (FP) per image, and saves the 12 worst images: ground truth green, correct detections blue, false alarms red, misses marked `MISS`. Per-image counts go to `eval/errors_<split>.csv`.
        """),
        src_cell(P, "_iou", "error_gallery"),
        md("## Run summary\n`write_summary` builds `summary.md` from the snapshot, timings, `results.csv` (best epoch) and `test_metrics.csv` (one table per metric: splits × classes)."),
        src_cell(P, "write_summary"),
        md("""
        ---
        # Experiment A: real-only detector (copy of `notebooks/exp_A_real_only.ipynb`)

        Trains on `data/pidray_yolo/` (notebook 02). ~2 min smoke test, ~80 min training, ~3 min evaluation on the RTX 5070. With the default settings the cells below only display the existing run.
        """),
        code('''\
        import json
        import pandas as pd
        from IPython.display import Image, Markdown, display
        from xray_tip.pidray import CLASSES, build_yolo_dataset

        gpu = check_cuda()  # raises if PyTorch cannot use the GPU
        CFG_PATH = ROOT / "configs" / "detector.yaml"
        cfg = load_config(CFG_PATH)
        DATA_DIR = ROOT / cfg["data"]["out_dir"]
        d = cfg["data"]
        info = build_yolo_dataset(ROOT / d["pidray_root"], DATA_DIR, d["val_fraction"], d["neg_ratio"], d["seed"])
        gpu, {k: v for k, v in cfg.items() if k != "data"}'''),
        md("## Smoke test and full training\nThe smoke test always writes to `runs/detect/<RUN_NAME>_smoke/` (overwritten). A full run gets a fresh directory and snapshots everything before training starts. If neither runs, `run_dir` points at the existing Experiment A run."),
        code('''\
        if RUN_SMOKE:
            smoke_dir = new_run_dir(f"{RUN_NAME}_smoke", overwrite=True)
            snapshot(smoke_dir, CFG_PATH, DATA_DIR)
            train(cfg, DATA_DIR / "data.yaml", smoke_dir, epochs=1, fraction=0.05)
        if FULL_RUN:
            run_dir = new_run_dir(RUN_NAME)
            snapshot(run_dir, CFG_PATH, DATA_DIR)
            print("Run directory:", run_dir)
            train(cfg, DATA_DIR / "data.yaml", run_dir)
        else:
            run_dir = ROOT / "runs" / "detect" / RUN_NAME
        run_dir'''),
        md("""
        ### Resume (only if training was interrupted)
        ```python
        from ultralytics import YOLO
        run_dir = ROOT / "runs" / "detect" / RUN_NAME
        with recorded(run_dir, "train_resume"):
            YOLO(str(run_dir / "weights" / "last.pt")).train(resume=True)
        plot_training_curves(run_dir)
        plot_gpu(run_dir / "logs" / "gpu_train_resume.csv", run_dir / "plots" / "gpu_train_resume.png")
        ```

        ## Training diagnostics
        - **Losses:** train and val should both fall; val rising while train falls = overfitting.
        - **Validation metrics:** still clearly rising at the last epoch → 50 epochs is too short (then change it for **all** experiments).
        - **GPU utilisation:** a low mean means the GPU waits for data; try `cache: ram`.
        """),
        code('''\
        display(Image(filename=str(run_dir / "plots" / "training_curves.png")))
        if (run_dir / "plots" / "gpu_train.png").exists():
            display(Image(filename=str(run_dir / "plots" / "gpu_train.png")))
        json.loads((run_dir / "logs" / "timings.json").read_text())'''),
        md("## Evaluation on the real test images"),
        code('''\
        results = pd.DataFrame(evaluate(run_dir, DATA_DIR, cfg)) if RUN_EVAL else pd.read_csv(run_dir / "test_metrics.csv")
        for metric in ["mAP50-95", "mAP50"]:
            print(metric)
            display(results.pivot(index="split", columns="class", values=metric)
                    .reindex(index=["val"] + TEST_SETS, columns=["all"] + CLASSES))'''),
        md("## Error analysis\n**Green** = ground truth, **blue** = correct detection, **red** = false alarm, **MISS** = missed object."),
        code('''\
        for split in TEST_SETS:
            out = error_gallery(run_dir, DATA_DIR, split, cfg) if RUN_ERRORS else run_dir / "eval" / f"errors_{split}.jpg"
            errs = pd.read_csv(run_dir / "eval" / f"errors_{split}.csv")
            print(f"{split}: {errs['misses'].sum()} misses, {errs['false_alarms'].sum()} false alarms on {len(errs)} sampled images")
            display(Image(filename=str(out), width=1100))'''),
        md("## Run summary (`summary.md`)"),
        code('''\
        summary = write_summary(run_dir, RUN_NAME, NOTES) if (RUN_EVAL or FULL_RUN) else run_dir / "summary.md"
        display(Markdown(summary.read_text(encoding="utf-8")))'''),
    ]


# ============================================================================= 09 experiments B-D

def nb09() -> list:
    P = "scripts/run_detector.py"
    return [
        md("""
        # 09 · Experiments B, C and D (`scripts/run_detector.py`)

        The command-line version of notebook 08's Experiment A flow, used for B–D so they run unattended (~95 min each):

        ```
        python scripts/run_detector.py --name expB_multiplicative --data data/synth/multiplicative/data.yaml --notes "Experiment B"
        python scripts/run_detector.py --name expC_rwsc           --data data/synth/rwsc/data.yaml           --notes "Experiment C"
        python scripts/run_detector.py --name expD_concat         --data data/synth/concat/data.yaml         --notes "Experiment D"
        ```

        Each `data.yaml` (written by `make_synthetic.py render`, notebook 06) trains on real PIDray train **plus** 3,000 synthetic images and validates on real val. Everything else is identical to A: same config, same functions, same evaluation on the real test sets.

        **Final comparison (D-022, D-023):** B+ (`expBp_multcal`, calibrated multiplicative composites), C3 (`expC_rwsc_v3`) and D3 (`expD_concat_v3`) are run the same way, and A, B, B+, C3 and D3 are repeated with `--seed 1` and `--seed 2` under the names `<run>_s1`, `<run>_s2` (A with `--data data/pidray_yolo/data.yaml`). `--seed` changes only the detector seed; the run lists are in `configs/final_runs.yaml` and the mean ± std tables come from `scripts/compare_seeds.py` (notebook 14). If a run name exists, `new_run_dir` appends 2, 3, …: check the printed run directory.
        """),
        code(SETUP),
        run_settings('''\
        RUN = False                  # train + evaluate one experiment (~95 min, GPU-exclusive)
        EXPERIMENT = "B"
        EXPERIMENTS = {"B": ("expB_multiplicative", "data/synth/multiplicative/data.yaml", "Experiment B"),
                       "C": ("expC_rwsc", "data/synth/rwsc/data.yaml", "Experiment C"),
                       "D": ("expD_concat", "data/synth/concat/data.yaml", "Experiment D")}'''),
        md("## Imports"),
        header_cell(P),
        md("""
        ## `main()`
        1. CUDA check, load the shared config (`--seed` replaces its seed, nothing else), new run directory, `status.txt` = training.
        2. Snapshot as in A, plus the training `data.yaml` and the synthetic set's `meta.csv` (so the run records exactly which synthetic images it saw).
        3. `train` → `evaluate` on val + the three real test sets → an error gallery per test set → `summary.md`; `status.txt` = done.
        """),
        src_cell(P, "main"),
        code('''\
        if RUN:
            name, data, notes = EXPERIMENTS[EXPERIMENT]
            sys.argv = ["run_detector.py", "--name", name, "--data", data, "--notes", notes]
            main()'''),
        md("## The finished runs\nStatus, the exact training data, and each run's `summary.md` (v1 runs, trained on the pairing file with the flip bug, are kept as `exp*_v1`)."),
        code('''\
        from IPython.display import Markdown, display
        for e, (name, _, _) in EXPERIMENTS.items():
            rd = ROOT / "runs/detect" / name
            print(f"{e}: {name} - status {(rd / 'status.txt').read_text().strip()}")
            print((rd / "snapshot/train_data.yaml").read_text())
        display(Markdown((ROOT / "runs/detect" / EXPERIMENTS[EXPERIMENT][0] / "summary.md").read_text(encoding="utf-8")))'''),
    ]


# ============================================================================= 10 comparison

def nb10() -> list:
    P, K = "scripts/compare_runs.py", "scripts/knife_confusion.py"
    return [
        md("""
        # 10 · Comparing the experiments (`scripts/compare_runs.py`, `scripts/knife_confusion.py`)

        ```
        python scripts/compare_runs.py   expA_real_only expB_multiplicative expC_rwsc expD_concat
        python scripts/knife_confusion.py expA_real_only expB_multiplicative expC_rwsc expD_concat
        ```

        Both only read `runs/detect/<run>/` (test_metrics.csv, eval/<split>/predictions.json). Here `OUT` is redirected to `runs/notebooks/analysis/`.

        **Reading the numbers:** one training seed per experiment. The v1 → v2 rerun moved numbers by up to about ±0.03, so differences of about 0.01–0.02 are unresolved (`docs/summaries/08_interpretation.md`).
        """),
        code(SETUP),
        run_settings('RUNS = ["expA_real_only", "expB_multiplicative", "expC_rwsc", "expD_concat"]   # first = baseline'),
        md("## Imports"),
        header_cell(P, extra='OUT = ROOT / "runs" / "notebooks" / "analysis"  # notebook only: keep runs/analysis/ untouched'),
        md("""
        ## `compare_runs.main`
        Concatenates the runs' `test_metrics.csv`; for each metric (mAP50-95, mAP50, precision, recall) and split writes a runs × classes table with the difference to the baseline in brackets (`comparison.md`) and a grouped bar chart per test set (`comparison_<metric>.png`).
        """),
        src_cell(P, "main"),
        code('''\
        from IPython.display import Image, Markdown, display
        main(RUNS)
        display(Image(filename=str(OUT / "comparison_mAP50-95.png"), width=1100))'''),
        md("""
        ## Where do the real test knives go? (`knife_confusion.py`)
        A plain script, shown with its run list replaced by `RUNS`. For every ground-truth knife in each test set it takes the highest-scoring prediction with IoU ≥ 0.5 and score ≥ 0.25 and records its class, or "missed". It reads Ultralytics' `predictions.json` (COCO format: `bbox` = x, y, w, h; `category_id` = class + 1).

        These counts use a score threshold, so they differ from Ultralytics' confusion matrix (L-012 quotes the latter).
        """),
        code("# Copied from scripts/knife_confusion.py (command-line arguments -> RUNS)\n"
             + script_body(K, {"sys.argv[1:]": "RUNS"})),
        md("""
        ## Scissors on test_hidden (`scripts/analyze_hidden_scissors.py`)
        Scissors on test_hidden score slightly lower with synthetic data than with real data only. For every real scissors box and run, the script records the outcome with the rule above (`outcomes`), then compares scissors that the baseline finds and another run does not ("lost"), the reverse ("gained") and those always found: box long side, darkness of the box region (a proxy for occlusion, from `ground_truth`) and number of labelled objects. `gallery` saves crops of the lost ones. It is a reporting analysis of finished runs; nothing is tuned on the test set (D-005).
        """),
        header_cell(H := "scripts/analyze_hidden_scissors.py",
                    extra='OUT = ROOT / "runs" / "notebooks" / "analysis"  # notebook only: keep runs/analysis/ untouched'),
        src_cell(H, "iou", "ground_truth", "outcomes", "gallery", "main"),
        code('''\
        sys.argv = ["analyze_hidden_scissors.py", *RUNS]
        main()'''),
    ]


# ============================================================================= 11 report

def nb11() -> list:
    P = "scripts/make_report_assets.py"
    return [
        md("""
        # 11 · Report and slide figures (`scripts/make_report_assets.py`)

        Collects and draws every figure, table and example image for the report and slides into `docs/figures/` (captions in `docs/figures/README.md`). It only **reads** runs, data and raw scans. Sections can be run on their own:

        ```
        python scripts/make_report_assets.py            # all sections
        python scripts/make_report_assets.py results    # pipeline, data, synthesis, style, rwsc, detector, results, qualitative, tables
        ```

        In this notebook `OUT` is redirected to `runs/notebooks/report_assets/`, so `docs/figures/` (tracked in git) does not change.
        """),
        code(SETUP),
        run_settings('''\
        SECTIONS_TO_RUN = []   # e.g. ["tables"]; all sections in order = list(SECTIONS). Writes to runs/notebooks/report_assets/'''),
        md("## Imports, paths and the chart style\nColour code for all charts: A grey, B blue, C orange, D green (checked for colour-vision deficiency). Boxes on images: knife red, wrench blue, scissors green."),
        header_cell(P, extra='OUT = ROOT / "runs" / "notebooks" / "report_assets"  # notebook only: keep docs/figures/ untouched'),
        md("## Helpers\nFolder creation, saving, copying, image grids with titles, box drawing, cropping, half-up rounding (so tables match `docs/`), bar labels, label reading, the merged metrics table, and Markdown/CSV/PNG table writing."),
        src_cell(P, "d", "save", "copy", "imwrite", "rgb", "photo_grid", "draw_box", "crop", "hu", "bar_labels",
                 "yolo_boxes", "metrics", "md_table", "write_table"),
        md("## Choosing example samples\n`chosen_samples` picks varied samples per class (spread over overlap density, distinct items); `renders` produces every method's image for one sample."),
        src_cell(P, "chosen_samples", "renders"),
        md("## 01 Pipeline figures\nThe schematic and one real example traced through the pipeline."),
        src_cell(P, "sec_pipeline"),
        md("## 02 Data figures\nRaw scans, hand-drawn masks, all 44 items, excluded scans, PIDray examples, the background pool with its bag region, split counts, real vs synthetic item sizes."),
        src_cell(P, "sec_data"),
        md("## 03 Before/after synthesis figures\nSame item, bag and position for every method; full images and zooms; contact sheets with labels; protocol statistics."),
        src_cell(P, "sec_synthesis"),
        md("## 04 Scanner style\nHistograms and per-group saturation/brightness bars from `runs/analysis/style_comparison.csv`."),
        src_cell(P, "sec_style"),
        md("## 05 RWSC training\nLoss curves, loss-variant colour fidelity, channel ratios, background preservation, sample grids."),
        src_cell(P, "sec_rwsc"),
        md("## 06 Detector training\nTraining/validation curves for A–D, augmentation examples, Ultralytics plots per run."),
        src_cell(P, "sec_detector"),
        md("## 07 Results\nOverall and per-class bars, delta heat map, knife confusion, FID vs detection gain, v1 vs v2."),
        src_cell(P, "sec_results", "knife_confusion"),
        md("## 08 Qualitative detections\nKnives fixed by B, by C or D, missed by all; B's predictions per test set; error galleries; train vs test knife crops. `_GT` / `_PR` cache ground truth and predictions."),
        src_cell(P, "_GT", "gt_boxes", "preds_by_image", "sec_qualitative"),
        md("## 09 Tables\nEvery report table as CSV, Markdown and PNG."),
        src_cell(P, "sec_tables"),
        md("## 10 Final comparison\nFigures and tables of the final experiments (`docs/figures/10_final/`, tables `09_tables/final_*`): detection over seeds 0–2 (`seeds_chart`: mean, seed range and every seed; the change against A with the reading rule), the calibration exponents, the loss-test table, item statistics and gates of every generator, FID/KID with the real-vs-real reference, background PSNR/SSIM, the fusion metrics, the v3 training curves and sample grids. It reads the outputs of the scripts in notebook 14 and skips what does not exist yet."),
        src_cell(P, "FINAL", "FINAL_COLOR", "OPTIONAL", "OPTIONAL_COLOR", "SET_LABEL", "SET_COLOR", "seeds_chart",
                 "sec_final", "SECTIONS"),
        code('''\
        for name in SECTIONS_TO_RUN:
            print("section", name)
            SECTIONS[name]()'''),
        md("Existing assets, for example:"),
        code('''\
        from IPython.display import Image, display
        for f in ["03_synthesis_before_after/before_after_overview_zoom.jpg", "07_results/overall_mAP50-95_A-D.png"]:
            display(Image(filename=str(ROOT / "docs/figures" / f), width=1000))'''),
    ]


# ============================================================================= 12 midterm report

def nb12() -> list:
    R = "scripts/make_midterm_report.py"
    return [
        md("""
        # 12 · The midterm report (`scripts/make_midterm_report.py`)

        Writes the IEEE two-column Word report `docs/report/midterm_report.docx` (`--pdf` also exports a PDF through Word). The report text lives in `build()`; every number in it comes from the logged runs (`docs/progress.md`, `docs/figures/09_tables/`), and the figures from `docs/figures/` (notebook 11).

        ```
        python scripts/make_midterm_report.py [--pdf]
        ```

        IEEE conference layout in python-docx: US Letter, Times New Roman 10 pt, two 3.5 in columns.
        - **Low-level helpers:** section columns and margins, fonts, paragraph format, `rich` (inline bold/italic and automatic subscripts such as `L_LL`, `I_fb` via `SUBSCRIPTED`), table cell borders/margins.
        - **`Report`:** headings with Roman numerals, paragraphs, bullets, numbered equations, figures and tables with captions, column switching.
        - **`rwsc_samples_figure`, `loss_curves_figure`, `qualitative_figure`:** figures assembled in memory from the RWSC sample grids, the loss curves and the detection panels.
        - **`build()`:** the whole report text, section by section. **Edit the report here**, then regenerate.
        - **`export_pdf`** (Microsoft Word on Windows or macOS) and the command-line `main`.

        In this notebook the report is written to `runs/notebooks/midterm_report.docx`, so `docs/report/` does not change.
        """),
        code(SETUP),
        run_settings('BUILD_REPORT = True   # write runs/notebooks/midterm_report.docx (a few seconds)'),
        header_cell(R),
        src_cell(R, "set_cols", "set_geometry", "font", "fmt", "SUBSCRIPTED", "rich", "cell_borders", "cell_margins"),
        src_cell(R, "Report"),
        src_cell(R, "rwsc_samples_figure"),
        src_cell(R, "loss_curves_figure"),
        src_cell(R, "qualitative_figure"),
        src_cell(R, "build"),
        src_cell(R, "export_pdf", "main"),
        code('''\
        if BUILD_REPORT:
            out = ROOT / "runs/notebooks/midterm_report.docx"
            out.parent.mkdir(parents=True, exist_ok=True)
            build().save(out)
            print("wrote", out)'''),
    ]


# ============================================================================= 13 archive

def nb13() -> list:
    P = "src/xray_tip/lab_masks.py"
    mention("scripts/make_exp_a_notebook.py")
    return [
        md("""
        # 13 · Archive: automatic lab masks (`src/xray_tip/lab_masks.py`) and notebook generators

        ## Automatic masks — no longer used
        Before the team drew masks by hand (D-012), items were segmented automatically. **D-016 removed this route**: the library is built only from hand-drawn labels. The code is kept for the record and for the report's limitations section (L-010).

        Idea: the scans show items in a thin, nearly transparent bag on white.
        - **Strong pixels** (`strong_mask`): saturated or dark = metal and dense parts.
        - **Weak pixels** (`weak_mask`): |R − B| > 12 = pale orange plastic/wood handles or pale blue thin metal; the bag fabric is greenish grey with R ≈ B, so it stays out.
        - `strong_components`: connected strong regions ≥ 150 px are item **cores**.
        - `grow_instances`: every weak pixel goes to its nearest core (distance transform with labels), only within `max_dist` px and outside blocked areas; small holes are filled (`_fill_specks`), large ones (scissor loops) are kept.
        - `mask_to_polygons`: outer contours as labelme-style polygons (holes are lost — one reason hand-drawn masks replaced this).
        """),
        code(SETUP),
        run_settings('EXAMPLE = "1"   # a scan copy in data/lab/manual/'),
        header_cell(P),
        src_cell(P, "_disk", "strong_mask", "weak_mask", "strong_components", "_fill_specks", "grow_instances",
                 "mask_to_polygons"),
        md("### Automatic vs hand-drawn on one scan"),
        code('''\
        import matplotlib.pyplot as plt
        import pandas as pd

        img = cv2.imread(str(ROOT / "data/lab/manual" / f"{EXAMPLE}.jpg"))
        lab, stats, cents, keep = strong_components(img)
        keep = sorted(keep, key=lambda i: -stats[i, cv2.CC_STAT_AREA])[:3]   # the largest cores
        auto = grow_instances(img, [(lab == i).astype(np.uint8) for i in keep])
        inst = pd.read_csv(ROOT / "data/lab/instances.csv")
        hand = [cv2.imread(str(ROOT / "data/lab" / m), 0) > 0 for m in inst[inst.manual_file == f"{EXAMPLE}.jpg"]["mask"]]
        colour = lambda masks: sum(m.astype(np.uint8) * (k + 1) for k, m in enumerate(masks))  # instance k -> value k+1
        fig, axes = plt.subplots(1, 4, figsize=(20, 4.5))
        for ax, im, t in zip(axes, [cv2.cvtColor(img, cv2.COLOR_BGR2RGB), 2 * strong_mask(img) + weak_mask(img),
                                    colour(auto), colour(hand)],
                             ["scan", "strong (2) + weak (1) pixels", f"automatic: {len(auto)} instances (largest cores)",
                              "hand-drawn (used)"]):
            ax.imshow(im, cmap=None if im.ndim == 3 else "viridis"); ax.set_title(t); ax.axis("off")
        plt.show()
        print("polygons from the automatic masks:", [len(mask_to_polygons(m)) for m in auto])'''),
        md("""
        ## Notebook generators
        - `scripts/make_exp_a_notebook.py` writes `notebooks/exp_A_real_only.ipynb` (the original Experiment A notebook; its content is duplicated in team notebook 08).
        - `scripts/make_team_notebooks.py` writes these team notebooks; `scripts/make_demo_notebooks.py` writes `notebooks/demo/`; `scripts/nbgen.py` holds their shared helpers (code extraction with `ast`, and the coverage check that fails if any function or class in `src/` or `scripts/` is missing from the team notebooks).

        ```
        python scripts/make_team_notebooks.py [--check]
        python scripts/make_demo_notebooks.py [--execute]
        ```
        """),
    ]


# ============================================================================= 14 final comparison tools

def nb14() -> list:
    C, Q, L = "scripts/fit_item_calibration.py", "scripts/check_synth_quality.py", "scripts/check_rwsc_losses.py"
    SD, FM = "scripts/compare_seeds.py", "scripts/analyze_fusion_metrics.py"
    redirect = 'OUT = ROOT / "runs" / "notebooks" / "analysis"  # notebook only: keep runs/analysis/ untouched'
    return [
        md("""
        # 14 · Tools of the final comparison: calibration, quality gates, loss check, seeds, fusion metrics

        The final experiments (`docs/plans/final_push_agent_brief.md`, D-020 to D-023) add a calibrated simple baseline (B+), retrained fusion networks (C3, D3) and three detector seeds per condition. This notebook shows the scripts that support them:

        | script | what it does | output |
        |---|---|---|
        | `scripts/fit_item_calibration.py` | fits the per-class, per-channel item exponents on train-split statistics (D-021) | `configs/calibration.yaml`, `runs/analysis/calibration_fit.*` |
        | `scripts/check_synth_quality.py` | item-region statistics of synthetic sets against real PIDray items, class panels, gates G1–G3 | `runs/analysis/synth_quality*.{csv,md}`, `synth_quality_panel_*.jpg` |
        | `scripts/check_rwsc_losses.py` | CPU checks of the fusion losses (v2 reproduced exactly; what each term prefers) | printed |
        | `scripts/compare_seeds.py` | mean ± std over detector seeds and the reading rule per pair of conditions (D-023) | `runs/analysis/seeds_*` |
        | `scripts/analyze_fusion_metrics.py` | Q^AB/F and edge intensity; analysis by class, overlap, scale and location | `runs/analysis/fusion_metrics_*` |
        | `scripts/check_run.py` | automatic checks after every detector run, generator training and render | printed; exit code |

        **Rule for all of it (D-005):** the generator and its settings are chosen on train-split images only (these checks), never on a test result.

        In this notebook every `OUT` is redirected to `runs/notebooks/analysis/`. Because the cells are copies of five scripts, names such as `main`, `OUT` and `parse_sets` are redefined from section to section: run the notebook top to bottom.
        """),
        code(SETUP),
        run_settings('''\
        RUN_FIT = False            # refit the exponents (~2 min CPU); writes runs/notebooks/calibration.yaml, not configs/
        RUN_QUALITY = False        # item statistics of the sets below (~1 min CPU)
        QUALITY_SETS = ["multiplicative", "multiplicative_cal", "rwsc", "concat"]
        RUN_LOSS_CHECK = True      # ~30 s CPU
        RUN_SEEDS = True           # reads the finished runs' test_metrics.csv (seconds)
        FUSION_LIMIT = 30          # pairings for the fusion-metrics demo (0 = skip); the full run uses all 3,000
        FUSION_SETS = ["B=multiplicative", "B+=multiplicative_cal", "C v2=rwsc", "D v2=concat"]'''),

        md("""
        ## 1 · Item calibration fit (`scripts/fit_item_calibration.py`)
        For each class and each of R, G, B, the exponent k on the grid 1.0, 1.25, …, 4.0 that makes the channel's values on composite item pixels, `bag × (item/255)^k`, closest to the same channel on real PIDray item-mask pixels. Closeness = 1-D Wasserstein distance between the two grey-level histograms (`wasserstein`: the area between the cumulative distributions, in grey levels). Channels are independent, so this is nine 1-D searches.

        - `real_histograms`: 300 real instances per class from `xray_train.json`, restricted to **our train split** (no validation image).
        - `composite_histograms`: 300 pairings per class, blended with the same `calibrate_item` and `blend` the renderer uses, for every k.
        - `band_shares`: share of dark / mid / bright pixels, to see the shape of a distribution (real scissors are bimodal, L-018).
        - `main` writes the config, the distance table and the plot; `--grid` runs a side check with other exponents without touching the config.

        Result: knife R/G/B 3.5 / 2.5 / 2.0, wrench 3.25 / 2.5 / 3.0, scissors 1 / 1 / 1 (L-018).
        """),
        header_cell(C, extra=redirect),
        src_cell(C, "channel_hist", "wasserstein", "band_shares", "real_histograms", "composite_histograms", "main"),
        code('''\
        a = np.bincount(np.clip(np.random.default_rng(0).normal(100, 20, 5000), 0, 255).astype(int), minlength=256)
        b = np.bincount(np.clip(np.random.default_rng(1).normal(130, 20, 5000), 0, 255).astype(int), minlength=256)
        print(f"toy check: two histograms 30 grey levels apart -> Wasserstein distance {wasserstein(a, b):.1f}")
        if RUN_FIT:
            sys.argv = ["fit_item_calibration.py", "--out", str(ROOT / "runs/notebooks/calibration.yaml")]
            main()
        print((ROOT / "configs/calibration.yaml").read_text())'''),
        code(SHOW, '''
        if (ROOT / "runs/analysis/calibration_fit.png").exists():
            display(Image(filename=str(ROOT / "runs/analysis/calibration_fit.png"), width=1100))'''),

        md("""
        ## 2 · Quality check and gates (`scripts/check_synth_quality.py`)
        On a fixed sample of 120 pairings per class (seed 0), inside the inserted item mask, for every set: mean saturation and value, share of bright (V > 200) and dark (V < 40) pixels (`hsv_stats`), and the high-frequency energy (`hf_energy`: mean |grey − Gaussian blur σ 1| in the mask eroded by 5×5; a dot or stripe pattern raises it). `real_reference` computes the same for 200 real PIDray train instances per class; by default only from our train split, with `--official-train` from the whole official train split (that reproduces the table of the 2026-11-21 review).

        - `parse_sets` / `set_statistics`: a set is a folder under `data/synth`, or `name=weights.pt`, which renders the sampled pairings on the fly with that checkpoint (for the short loss tests).
        - `save_panels`: one image per class with the bag, every set and real examples (gate G6 is this visual check).
        - `gates`: G1 high-frequency energy ≤ 1.3 × real; G2 bright share ≤ calibrated composite + 0.05; G3 saturation and value within 15 grey levels of the calibrated composite and no further from real than set B. Thresholds were fixed before any new detector result (`docs/plans/final_push_agent_brief.md`, section 5).
        """),
        src_cell("src/xray_tip/quality.py", "hsv_stats", "hf_energy",
                 note="shared with analyze_fusion_metrics.py, analyze_item_stats_by_split.py and eval_rwsc_colour.py"),
        header_cell(Q, extra=redirect),
        src_cell(Q, "real_reference", "parse_sets", "set_statistics", "_fit", "save_panels",
                 "gates", "main"),
        code('''\
        g = np.full((64, 64, 3), 120, np.uint8)
        dots = g.copy(); dots[::2, ::2] = 200          # a dot pattern like the one RWSC v2 produced
        m = np.ones((64, 64), np.uint8)
        print(f"high-frequency energy: flat patch {hf_energy(g, m):.1f}, dotted patch {hf_energy(dots, m):.1f}")
        if RUN_QUALITY:
            sys.argv = ["check_synth_quality.py", *QUALITY_SETS, "--reference", "multiplicative_cal",
                        "--baseline", "multiplicative", "--tag", "nb"]
            main()'''),
        code(SHOW, '''
        A = ROOT / "runs/analysis"
        for f in sorted(A.glob("synth_quality*.md")):
            print("=====", f.name)
            display(Markdown(f.read_text(encoding="utf-8")))
        for f in sorted(A.glob("synth_quality_panel_knife*.jpg"))[-1:]:
            display(Image(filename=str(f), width=1000))'''),

        md("""
        ## 3 · Loss check (`scripts/check_rwsc_losses.py`)
        1. With every v3 option off, `losses` equals `losses_v2` (a frozen copy of the loss used for the v2 generators) bit for bit on the same batch.
        2. Every term for six candidate "fused" images: the calibrated composite, an alpha paste, the plain bag, and the composite made 10% brighter, 10% darker or noisy. Each term must be lower for the composite than for the paste and the bag; the log-gradient term is exactly 0 for the composite.
        3. `ll_optimum_table`: a grid search of the per-pixel optimum of `L_LL`. With ε = 10⁻⁴ dark item values get an optimum several times brighter than the composite (L-019), which is also why the luminance loss scores the noisy composite lower than the clean one.
        """),
        header_cell(L),
        src_cell(L, "losses_v2", "main", "ll_optimum_table"),
        code('''\
        if RUN_LOSS_CHECK:
            main()'''),

        md("""
        ## 4 · Seeds (`scripts/compare_seeds.py`)
        `configs/final_runs.yaml` lists the runs of each condition (seeds 0, 1, 2). `load_runs` reads their `test_metrics.csv`; `summarise` gives mean, sample standard deviation, minimum, maximum and the per-seed values for every (condition, split, class, metric); `reading_rule` applies the rule used in the report: **a difference between two conditions is called supported only if their seed ranges do not overlap, otherwise inconclusive**. `bar_chart` draws means with the seed range as whiskers and each seed as a dot. `hu` prints every number with one rounding rule (half up on the decimal value), because the run files store four decimals and plain float formatting rounds ties such as 0.7595 either way.
        """),
        header_cell(SD, extra=redirect),
        src_cell(SD, "hu", "load_runs", "summarise", "cell", "reading_rule", "bar_chart", "main"),
        code(SHOW, '''
        if RUN_SEEDS:
            sys.argv = ["compare_seeds.py"]
            main()
            display(Image(filename=str(OUT / "seeds_mAP50-95.png"), width=1100))'''),

        md("""
        ## 5 · Fusion metrics and the analysis by class, overlap, scale and location (`scripts/analyze_fusion_metrics.py`)
        - `sobel`, `qabf`: the Xydeas–Petrović edge-preservation measure Q^AB/F, with the item canvas (A) and the bag (B) as sources and the synthetic image as the fused image F, on the crop around the item. For each source the ratio of the weaker to the stronger gradient magnitude and the agreement of gradient orientation pass through sigmoids with the constants of the original paper, weighted by the source's own edge strength. `edge_intensity`: mean Sobel magnitude of the fused crop.
        - `parse_sets`: a set rendered with calibration (its folder holds `calibration.yaml`) is scored against the calibrated item, the others against the raw item.
        - `per_sample`: one row per (pairing, set) with both measures, the item-region statistics of section 2, and the bin variables. `inner_half`: is the item centre deeper inside the bag region than the median bag pixel?
        - `add_bins`, `binned`, `bin_order`: class; terciles of overlap density and of the item's long side; inner or outer half. `plot_binned` and `example_figure` draw the bar chart and one example per bin.
        """),
        header_cell(FM, extra=redirect),
        src_cell(FM, "sobel", "qabf", "edge_intensity", "inner_half", "parse_sets", "per_sample", "add_bins", "binned",
                 "bin_order", "plot_binned", "example_figure", "main"),
        code(SHOW, '''
        if FUSION_LIMIT:
            sys.argv = ["analyze_fusion_metrics.py", *FUSION_SETS, "--limit", str(FUSION_LIMIT), "--tag", "_nb"]
            main()
            display(Image(filename=str(OUT / "fusion_metrics_bin_examples_nb.jpg"), width=1000))
        full = ROOT / "runs/analysis/fusion_metrics_binned.md"
        if full.exists():
            print("===== full run (3,000 pairings)")
            display(Markdown(full.read_text(encoding="utf-8")))'''),

        md("""
        ## 6 · Checks after every job (`scripts/check_run.py`)
        The final experiments are a long queue of jobs, so each job is followed by an automatic check that stops the queue if something is off (exit code 1):
        - `check_detector`: status, error files, tracebacks / NaN / out-of-memory in the logs (`log_problems`), 50 epochs, the number of training images (14,650, or 11,650 for A), unchanged settings with only the seed overridden, duration, and the **canaries** every earlier run satisfied: validation mAP50-95 in 0.87–0.90, wrench ≥ 0.90 on test_easy and test_hard, a repeated seed within 0.04 of the seed-0 run, and knife not more than 0.04 below Experiment A on two test sets. A violated canary means a bug until shown otherwise; a merely disappointing test number is a result, not a failure.
        - `check_generator`: `losses.csv` complete and finite, reconstruction loss below 0.05, no term rising over the last third.
        - `check_rendered`: 3,000 images, labels and meta rows; labels byte-identical to the multiplicative set; image sizes; pixels more than 16 px from the item identical to the background.

        `Report` collects and prints the results; `metric` reads one number from a run's `test_metrics.csv`. All three only read.
        """),
        header_cell(K := "scripts/check_run.py"),
        src_cell(K, "Report", "log_problems", "metric", "check_detector", "check_generator", "check_rendered", "main"),
        code('''\
        check_detector("expB_multiplicative", seed0=None, real_only=False)
        check_generator("rwsc")'''),

        md("""
        ## 7 · The table of loss tests (`scripts/summarise_loss_tests.py`)
        Every loss variant tested for v3 (`runs/rwsc/t3L_*`, 6,000 iterations each) is followed by the colour check and the gate check of section 2, written to `runs/analysis/t3/`. This script joins them into one table: `settings` lists the options that differ from the v2 losses (`DEFAULTS`), `variant_row` collects the numbers, `main` writes `runs/analysis/loss_tests.csv/.md`. The final loss configuration was chosen from this table, on train-split images only.

        Why 6,000 iterations: the dot pattern of v2 appears only after about 2,000 iterations at a high learning rate, so the 1,500-iteration tests used for v2 could not show it (L-017).
        """),
        header_cell(T := "scripts/summarise_loss_tests.py", extra=redirect),
        src_cell(T, "settings", "variant_row", "main"),
        code(SHOW, '''\
        if any((ROOT / "runs/analysis/t3").glob("colour_*.csv")):
            main([])
        f = ROOT / "runs/analysis/loss_tests.md"
        if f.exists():
            display(Markdown(f.read_text(encoding="utf-8")))'''),

        md("""
        ## 8 · Real item statistics per split (`scripts/analyze_item_stats_by_split.py`)
        **Reporting only.** Compares the item-pixel statistics of real threats in our train split and in the three official test sets, next to the synthetic sets, to help explain finished detector results (for example why calibrating to the train statistics does or does not help on the test knives). It reads test images, so it is run only after the generator and the calibration are frozen, and nothing is tuned on it (D-005). `real_rows` and `synth_rows` compute the same statistics as section 2; `main` writes `runs/analysis/item_stats_by_split.csv/.md`. The notebook only shows the saved result.
        """),
        header_cell(IS := "scripts/analyze_item_stats_by_split.py", extra=redirect),
        src_cell(IS, "real_rows", "synth_rows", "main"),
        code(SHOW, '''
        f = ROOT / "runs/analysis/item_stats_by_split.md"
        if f.exists():
            display(Markdown(f.read_text(encoding="utf-8")))'''),

        md("""
        ## 9 · How much do two sets differ pixel by pixel? (`scripts/compare_sets_pixelwise.py`)
        All sets render the same pairings, so their images are aligned. For 300 sampled pairings the script reports the mean absolute and mean signed difference to a reference set inside the item mask and in a ring 1–6 px outside it, and the high-frequency energy of that ring (`ring_hf`), which would reveal a halo around the item. Used to say how far the v3 network outputs (C3, D3) are from the calibrated composite (B+) they were trained toward.
        """),
        header_cell(PX := "scripts/compare_sets_pixelwise.py", extra=redirect),
        src_cell(PX, "ring_hf", "main"),
        code('''\
        if all((ROOT / "data/synth" / s / "meta.csv").exists() for s in ["multiplicative_cal", "rwsc_v3", "concat_v3"]):
            sys.argv = ["compare_sets_pixelwise.py", "multiplicative_cal", "rwsc_v3", "concat_v3", "--n", "60"]
            main()'''),
    ]


NOTEBOOKS = {
    "00_overview_and_setup.ipynb": nb00,
    "01_lab_item_library.ipynb": nb01,
    "02_pidray_dataset.ipynb": nb02,
    "03_synthesis_protocol.ipynb": nb03,
    "04_rwsc_fusion_model.ipynb": nb04,
    "05_rwsc_training.ipynb": nb05,
    "06_render_synthetic_sets.ipynb": nb06,
    "07_synthesis_quality.ipynb": nb07,
    "08_detector_and_experiment_A.ipynb": nb08,
    "09_experiments_B_C_D.ipynb": nb09,
    "10_results_comparison.ipynb": nb10,
    "11_report_figures.ipynb": nb11,
    "12_midterm_report.ipynb": nb12,
    "13_archive_automatic_masks.ipynb": nb13,
    "14_final_comparison_tools.ipynb": nb14,
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="run each notebook with its default settings (outputs not saved)")
    ap.add_argument("--only", nargs="*", help="notebook name prefixes to write/check, e.g. 03 08")
    a = ap.parse_args()
    built = {}
    for name, build in NOTEBOOKS.items():
        cells = build()  # always build all, so the coverage check sees every notebook
        if a.only and not any(name.startswith(p) for p in a.only):
            continue
        built[name] = cells
    missing = check_coverage()
    assert not missing, f"not shown in any team notebook: {missing}"
    for name, cells in built.items():
        path = OUT / name
        notebook(cells, path)
        print("wrote", path.relative_to(ROOT).as_posix(), flush=True)
        if a.check:
            execute(path, save=False)
            print("  ran ok", flush=True)


if __name__ == "__main__":
    main()
