"""Generate the demo notebooks in notebooks/demo/: short, runnable, one example each, for showing the code.

They import the real code from src/ and scripts/ (nothing is copied) and use the data, weights and
runs that already exist; each runs in under a minute on the RTX 5070 and writes nothing to the repo.
Change the parameter cell at the top of a notebook (sample id, seed, image) to show another example.

Usage (from the repo root):
    python scripts/make_demo_notebooks.py             # write the notebooks
    python scripts/make_demo_notebooks.py --execute   # write and run them, saving the outputs
"""
from __future__ import annotations

import argparse

from nbgen import ROOT, SETUP, code, execute, md, notebook

OUT = ROOT / "notebooks" / "demo"

# Shared drawing helpers, defined in each notebook so every demo runs on its own.
DRAW = '''\
import cv2
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CLASSES = ["knife", "wrench", "scissors"]
COLORS = {0: (230, 60, 60), 1: (40, 120, 230), 2: (40, 170, 60)}  # RGB: knife red, wrench blue, scissors green


def rgb(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def yolo_boxes(label_text, W, H):
    """YOLO lines (class cx cy w h, normalised) -> [(class, [x0, y0, x1, y1] in pixels)]."""
    out = []
    for line in label_text.splitlines():
        if line.strip():
            c, cx, cy, w, h = line.split()
            cx, cy, w, h = float(cx) * W, float(cy) * H, float(w) * W, float(h) * H
            out.append((int(c), [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]))
    return out


def draw(img_rgb, boxes, scores=None, thick=2):
    """Draw boxes on a copy of an RGB image; scores (optional) are written next to the class name."""
    img = img_rgb.copy()
    for k, (c, b) in enumerate(boxes):
        p0, p1 = (int(b[0]), int(b[1])), (int(b[2]), int(b[3]))
        cv2.rectangle(img, p0, p1, COLORS[c], thick)
        text = CLASSES[c] + (f" {scores[k]:.2f}" if scores is not None else "")
        cv2.putText(img, text, (p0[0], max(p0[1] - 4, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS[c], 2)
    return img


def show(images, titles, size=4.2):
    fig, axes = plt.subplots(1, len(images), figsize=(size * len(images), size * 0.85))
    for ax, im, t in zip(np.atleast_1d(axes), images, titles):
        ax.imshow(im, cmap="gray" if im.ndim == 2 else None)
        ax.set_title(t, fontsize=10)
        ax.axis("off")
    plt.tight_layout()
    plt.show()'''

INTRO_RUN = "Kernel: **Python (xray-tip)**. Run all cells top to bottom; change the parameter cell to show another example."


def nb00() -> list:
    return [
        md(f"""
        # Demo 0: the whole pipeline on one example

        One lab-scanned knife goes into one PIDray bag, gets fused with the simple method (B) and with RWSC-Fusion (C), gets its detection label automatically, and a trained detector is run on the result and on a real test image.

        ```
        lab item (hand-drawn mask) + PIDray bag  ->  composite (B multiplicative / C RWSC-Fusion)  ->  automatic YOLO label  ->  detector
        ```

        {INTRO_RUN} Takes about 20 s.
        """),
        code(SETUP),
        code('''\
        SAMPLE_ID = "syn_00024"   # any row of data/synth/pairings.csv (syn_00000 ... syn_02999)
        TEST_IMAGE = "xray_easy06541.png"   # a real test_easy image; this one is a knife that A misses and B finds
                                            # (found by the search in 05_detectors, seed 0)'''),
        code(DRAW),
        md("## 1. Inputs: the lab item and the bag\nThe pairing file fixes the bag, item, rotation, flip, scale and position for every synthetic image, so experiments B, C and D insert the same item at the same place."),
        code('''\
        from xray_tip import synthesis as S

        items = {i.instance_id: i for i in S.load_items()}
        pair = next(p for p in S.load_pairings(ROOT / "data/synth/pairings.csv") if p["sample_id"] == SAMPLE_ID)
        print({k: pair[k] for k in ["sample_id", "instance_id", "cls", "angle", "flip", "scale", "x0", "y0"]})
        item = items[pair["instance_id"]]
        bag = cv2.imread(pair["background"])
        show([rgb(item.image), item.mask, rgb(bag)],
             [f"lab item {item.instance_id} ({item.cls})", "hand-drawn mask", "PIDray bag (train split, no threats)"])'''),
        md("## 2. Composite with the simple method (B) and RWSC-Fusion (C)\nB multiplies bag and item inside the mask (X-ray transmission multiplies for stacked objects). C uses our trained RWSC-Fusion network."),
        code('''\
        from xray_tip.rwsc import Fuser

        bag, item_canvas, alpha, box = S.place(pair, items)
        mult = S.blend(bag, item_canvas, alpha, "multiplicative")
        fused = Fuser(ROOT / "runs/rwsc/rwsc/weights/last.pt")(bag, item_canvas, alpha)
        show([rgb(S.blend(bag, item_canvas, alpha, "alpha")), rgb(mult), rgb(fused)],
             ["naive paste (figures only)", "B: multiplicative", "C: RWSC-Fusion"], size=5)'''),
        md("## 3. Automatic label\nThe box comes from the transformed mask, so no one has to annotate synthetic images."),
        code('''\
        H, W = bag.shape[:2]
        label = S.yolo_line(pair["cls"], box, W, H)
        print("YOLO label:", label)
        show([draw(rgb(mult), yolo_boxes(label, W, H))], ["B composite + automatic label"], size=6)'''),
        md("## 4. Detector on a real test image\nExperiment A trains on real PIDray images only; B adds the 3,000 multiplicative composites. Both are evaluated on the **real** PIDray test sets. The default image is a picked example of B's gain on knives, not a typical one; `05_detectors` searches for such images and shows all four detectors, and `06_results` has the measured numbers."),
        code('''\
        from ultralytics import YOLO

        D = ROOT / "data/pidray_yolo"
        img = cv2.imread(str(D / "images/test_easy" / TEST_IMAGE))
        H, W = img.shape[:2]
        panels, titles = [draw(rgb(img), yolo_boxes((D / "labels/test_easy" / TEST_IMAGE).with_suffix(".txt").read_text(), W, H))], ["ground truth"]
        for name, run in [("A real only", "expA_real_only"), ("B + multiplicative", "expB_multiplicative")]:
            r = YOLO(ROOT / f"runs/detect/{run}/weights/best.pt").predict(img, conf=0.25, device=0, verbose=False)[0]
            boxes = [(int(c), b.tolist()) for c, b in zip(r.boxes.cls.cpu(), r.boxes.xyxy.cpu())]
            panels.append(draw(rgb(img), boxes, r.boxes.conf.cpu().tolist()))
            titles.append(f"{name}: {len(boxes)} detections")
        show(panels, titles, size=5)'''),
        md("More: `01_lab_items` → `06_results` go through each stage; `notebooks/team/` explains every line of code."),
    ]


def nb01() -> list:
    return [
        md(f"""
        # Demo 1: the lab threat-item library

        The lab scanner gave us isolated knives, wrenches and scissors (JPEG). The team drew one polygon per item (labelme JSON, `data/lab/manual/`); `scripts/build_lab_library.py` turns them into masks and white-background cutouts (PNG). Result: **37 scans, 44 items (19 knives, 8 wrenches, 17 scissors)**.

        {INTRO_RUN}
        """),
        code(SETUP),
        code('MANUAL = "32"   # any labelled scan copy: data/lab/manual/<MANUAL>.jpg + .json (32 = three scissors, 1 = one knife)'),
        code(DRAW),
        md("## One scan: hand-drawn polygons → masks → cutouts"),
        code('''\
        import json
        from build_lab_library import MANUAL_DIR, load_manual, raw_names, scan_number

        img = cv2.imread(str(MANUAL_DIR / f"{MANUAL}.jpg"))
        raw = raw_names()[f"{MANUAL}.jpg"]
        shapes = json.loads((MANUAL_DIR / f"{MANUAL}.json").read_text(encoding="utf-8"))["shapes"]
        poly = rgb(img)
        for s in shapes:
            cv2.polylines(poly, [np.round(np.array(s["points"])).astype(np.int32)], True, (230, 0, 0), 3)
        items = load_manual(MANUAL_DIR / f"{MANUAL}.json", img.shape[:2])
        print(f"manual {MANUAL}.jpg = raw scan {raw} (scan {scan_number(raw)}); labels: {[s['label'] for s in shapes]}")
        x, y, w, h = cv2.boundingRect(np.bitwise_or.reduce([m for _, m in items]))   # zoom to the items
        z = lambda im: im[max(y - 60, 0):y + h + 60, max(x - 60, 0):x + w + 60]
        show([z(rgb(img)), z(poly)] + [z(m) for _, m in items],
             ["scan (JPEG), zoomed", "hand-drawn polygons"] + [f"mask {k}: {c}" for k, (c, _) in enumerate(items, 1)])'''),
        code('''\
        inst = pd.read_csv(ROOT / "data/lab/instances.csv")
        rows = inst[inst.manual_file == f"{MANUAL}.jpg"]
        display(rows[["instance_id", "class", "bbox_w", "bbox_h", "area_px", "cutout"]])
        show([rgb(cv2.imread(str(ROOT / "data/lab" / c))) for c in rows.cutout], list(rows.instance_id))'''),
        md("## The whole library"),
        code('''\
        print(inst["class"].value_counts().to_dict(), "from", inst.scan.nunique(), "scans")
        for cls in CLASSES:
            sub = inst[inst["class"] == cls]
            cols = 10
            fig, axes = plt.subplots(-(-len(sub) // cols), cols, figsize=(16, 1.8 * -(-len(sub) // cols)))
            for ax in axes.flat:
                ax.axis("off")
            for ax, r in zip(axes.flat, sub.itertuples()):
                ax.imshow(rgb(cv2.imread(str(ROOT / "data/lab" / r.cutout))))
                ax.set_title(r.instance_id, fontsize=7)
            fig.suptitle(f"{cls}: {len(sub)} items")
            plt.show()'''),
    ]


def nb02() -> list:
    return [
        md(f"""
        # Demo 2: PIDray as a 3-class detection dataset

        `src/xray_tip/pidray.py` converts the PIDray release (COCO JSON) into YOLO format with three classes: **0 knife, 1 wrench, 2 scissors**. Other PIDray classes are dropped from the labels; their images stay in as ordinary bag contents. Validation is a fixed 10% of the official train split; the official easy / hard / hidden test sets are used only for final evaluation.

        {INTRO_RUN}
        """),
        code(SETUP),
        code("SEED = 0   # change to see other images"),
        code(DRAW),
        md("## Split sizes (`data/pidray_yolo/split_info.json`)"),
        code('''\
        import json
        D = ROOT / "data/pidray_yolo"
        info = json.loads((D / "split_info.json").read_text())
        stats = pd.DataFrame(info["splits"]).T[["images", "images_with_target"] + CLASSES].astype(int)
        stats["negatives"] = stats["images"] - stats["images_with_target"]
        from make_synthetic import background_pool
        print("train images with none of our classes, not in val:", info["n_background_pool"],
              "| synthesis background pool (minus the real training negatives):", len(background_pool(D)))
        stats'''),
        md("## One training image per class, and one image from each test set"),
        code('''\
        import random

        def example(split, cls=None, seed=SEED):
            labels = sorted((D / "labels" / split).glob("*.txt"))
            rng = random.Random(seed)
            rng.shuffle(labels)
            for lp in labels:
                text = lp.read_text()
                if text.strip() and (cls is None or any(l.split()[0] == str(cls) for l in text.splitlines())):
                    img = rgb(cv2.imread(str(D / "images" / split / f"{lp.stem}.png")))
                    return draw(img, yolo_boxes(text, img.shape[1], img.shape[0])), f"{split}: {lp.stem}"

        show(*zip(*[example("train", c) for c in range(3)]), size=5)
        show(*zip(*[example(s) for s in ["test_easy", "test_hard", "test_hidden"]]), size=5)'''),
    ]


def nb03() -> list:
    return [
        md(f"""
        # Demo 3: synthetic image generation (threat image projection)

        `src/xray_tip/synthesis.py` places a lab item into a PIDray bag: random rotation and flip, size matched to real PIDray boxes of the same class, at least 90% of the item on the bag. The label comes from the transformed mask. Every choice is stored in the pairing file, so B, C and D insert the same item at the same place.

        {INTRO_RUN}
        """),
        code(SETUP),
        code('''\
        SAMPLE_ID = "syn_00024"   # an existing pairing (part 1)
        SEED = 7                  # new random pairings (part 2)'''),
        code(DRAW),
        md("## 1. One pairing, step by step"),
        code('''\
        from xray_tip import synthesis as S

        items = {i.instance_id: i for i in S.load_items()}
        pairs = S.load_pairings(ROOT / "data/synth/pairings.csv")
        pair = next(p for p in pairs if p["sample_id"] == SAMPLE_ID)
        item = items[pair["instance_id"]]
        bag = cv2.imread(pair["background"])

        bm = S.bag_mask(bag)                     # where an item may go
        outline = rgb(bag)
        cnts, _ = cv2.findContours(bm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(outline, cnts, -1, (240, 200, 0), 3)
        timg, ta = S.transform_item(item, pair["angle"], bool(pair["flip"]), pair["scale"])
        show([outline, rgb(item.image), rgb(timg), ta],
             ["bag region (yellow)", f"lab item {item.instance_id}",
              f"rotated {pair['angle']:.0f} deg, flip {pair['flip']}, x{pair['scale']:.2f}", "feathered alpha"])'''),
        code('''\
        bag, item_canvas, alpha, box = S.place(pair, items)
        H, W = bag.shape[:2]
        label = S.yolo_line(pair["cls"], box, W, H)
        mult = S.blend(bag, item_canvas, alpha, "multiplicative")
        print("label:", label, "| overlap density:", round(S.overlap_density(bag, alpha), 3))
        show([rgb(S.blend(bag, item_canvas, alpha, "alpha")), rgb(mult), draw(rgb(mult), yolo_boxes(label, W, H))],
             ["alpha paste (figures only)", "multiplicative TIP (experiment B)", "with automatic label"], size=5)'''),
        md("## 2. Fresh random pairings\nThe same `make_pairings` that built the 3,000-image pairing file, here for one image per class on a few random backgrounds. Target sizes are drawn from the real PIDray box sizes stored in the pairing file."),
        code('''\
        import random
        from make_synthetic import background_pool

        pool = background_pool(ROOT / "data/pidray_yolo")
        sizes = {c: np.array([float(p["target_long_side"]) for p in pairs if p["cls"] == c]) for c in CLASSES}
        rows = S.make_pairings(list(items.values()), random.Random(SEED).sample(pool, 20), 1, sizes, seed=SEED)
        panels, titles = [], []
        for p in rows:
            bag, item_canvas, alpha, box = S.place(p, items)
            img = rgb(S.blend(bag, item_canvas, alpha, "multiplicative"))
            panels.append(draw(img, yolo_boxes(S.yolo_line(p["cls"], box, img.shape[1], img.shape[0]), img.shape[1], img.shape[0])))
            titles.append(f"{p['cls']} {p['instance_id']}")
        show(panels, titles, size=5)'''),
    ]


def nb04() -> list:
    return [
        md(f"""
        # Demo 4: RWSC-Fusion vs the simple composite

        Our reimplementation of RWSC-Fusion (Duan et al., CVPR 2023; `src/xray_tip/rwsc.py`) learns to fuse the item into the bag, with region-wise style control inside the item mask. Experiment D's ablation replaces the RWSC module with plain feature concatenation. Both are trained without ground truth, using the paper's luminance / colour-saturation / reconstruction losses (L_LL weighted 30×, L-016).

        {INTRO_RUN}
        """),
        code(SETUP),
        code('SAMPLE_ID = "syn_00024"   # any row of data/synth/pairings.csv'),
        code(DRAW),
        code('''\
        from xray_tip import synthesis as S
        from xray_tip.rwsc import Fuser

        items = {i.instance_id: i for i in S.load_items()}
        pair = next(p for p in S.load_pairings(ROOT / "data/synth/pairings.csv") if p["sample_id"] == SAMPLE_ID)
        bag, item_canvas, alpha, box = S.place(pair, items)
        fusers = {"C: RWSC-Fusion": Fuser(ROOT / "runs/rwsc/rwsc/weights/last.pt"),
                  "D: concat ablation": Fuser(ROOT / "runs/rwsc/concat/weights/last.pt")}
        outs = {"bag": bag, "alpha paste": S.blend(bag, item_canvas, alpha, "alpha"),
                "B: multiplicative": S.blend(bag, item_canvas, alpha, "multiplicative")}
        crops = {}
        for name, f in fusers.items():
            outs[name], crops[name], sl = f(bag, item_canvas, alpha, return_crop=True)

        x0, y0, x1, y1 = box
        m = 40
        zoom = lambda im: rgb(im[max(y0 - m, 0):y1 + m, max(x0 - m, 0):x1 + m])
        show([zoom(v) for v in outs.values()], list(outs), size=3.6)'''),
        md("## How much does the network change the bag?\nThe network sees a crop around the item; this map is |network output − bag| on that crop. Far from the item it should be dark (the paper's background-preservation measure). When rendering, the Fuser keeps the original bag outside the item anyway."),
        code('''\
        diffs = [np.abs(c.astype(np.float32) - bag[sl].astype(np.float32)).mean(2) for c in crops.values()]
        fig, axes = plt.subplots(1, 2, figsize=(13, 5))
        for ax, dmap, name in zip(axes, diffs, crops):
            im = ax.imshow(dmap, cmap="magma", vmin=0, vmax=60)
            ax.set_title(f"{name}\\nmean |out - bag| = {dmap.mean():.1f} grey levels", fontsize=10)
            ax.axis("off")
        fig.colorbar(im, ax=axes, shrink=0.8, label="grey levels")
        plt.show()'''),
        md("## Training samples (last iteration)\nRows: item, bag, multiplicative composite, network output."),
        code('''\
        from IPython.display import Image, display
        display(Image(filename=str(ROOT / "runs/rwsc/rwsc/samples/iter_012000.jpg"), width=900))'''),
    ]


def nb05() -> list:
    return [
        md(f"""
        # Demo 5: the four detectors on one real test image

        Same YOLO26s settings for every experiment; only the training images differ:
        **A** real PIDray only, **B** + 3,000 multiplicative composites, **C** + 3,000 RWSC-Fusion composites, **D** + 3,000 concat-ablation composites. All are tested on **real** PIDray test images.

        By default the notebook looks for a test image where B finds a knife that A misses (knives are the weakest class, L-012). Set `IMAGE` to pick one yourself.

        {INTRO_RUN}
        """),
        code(SETUP),
        code('''\
        SPLIT = "test_easy"   # test_easy, test_hard or test_hidden
        IMAGE = None          # e.g. "xray_easy00001.png"; None = search for an interesting knife image
        SEED = 0
        CONF = 0.25'''),
        code(DRAW),
        code('''\
        import random
        from ultralytics import YOLO

        D = ROOT / "data/pidray_yolo"
        RUNS = {"A real only": "expA_real_only", "B + multiplicative": "expB_multiplicative",
                "C + RWSC-Fusion": "expC_rwsc", "D + concat": "expD_concat"}
        models = {k: YOLO(ROOT / f"runs/detect/{v}/weights/best.pt") for k, v in RUNS.items()}


        def iou(a, b):
            ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
            iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
            u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - ix * iy
            return ix * iy / u if u > 0 else 0


        def predict(model, path):
            r = model.predict(str(path), conf=CONF, device=0, verbose=False)[0]
            return [(int(c), b.tolist()) for c, b in zip(r.boxes.cls.cpu(), r.boxes.xyxy.cpu())], r.boxes.conf.cpu().tolist()


        def gt(name):
            img = cv2.imread(str(D / "images" / SPLIT / name))
            return yolo_boxes((D / "labels" / SPLIT / name).with_suffix(".txt").read_text(), img.shape[1], img.shape[0])


        def knives_found(boxes, truth):
            return sum(any(c == 0 and iou(b, g) >= 0.5 for c, b in boxes) for gc, g in truth if gc == 0)


        if IMAGE is None:
            cands = [p.stem + ".png" for p in sorted((D / "labels" / SPLIT).glob("*.txt"))
                     if any(l.startswith("0 ") for l in p.read_text().splitlines())]
            random.Random(SEED).shuffle(cands)
            IMAGE = cands[0]
            for name in cands[:80]:
                truth = gt(name)
                a = knives_found(predict(models["A real only"], D / "images" / SPLIT / name)[0], truth)
                b = knives_found(predict(models["B + multiplicative"], D / "images" / SPLIT / name)[0], truth)
                if b > a:
                    IMAGE = name
                    break
        print("image:", SPLIT, IMAGE)'''),
        code('''\
        img = rgb(cv2.imread(str(D / "images" / SPLIT / IMAGE)))
        truth = gt(IMAGE)
        panels, titles = [draw(img, truth)], [f"ground truth ({len(truth)} objects)"]
        for name, model in models.items():
            boxes, scores = predict(model, D / "images" / SPLIT / IMAGE)
            panels.append(draw(img, boxes, scores))
            titles.append(f"{name}: {knives_found(boxes, truth)}/{sum(c == 0 for c, _ in truth)} knives")
        show(panels, titles, size=4.4)'''),
    ]


def nb06() -> list:
    return [
        md(f"""
        # Demo 6: results at a glance

        Read straight from the saved runs (`runs/detect/<run>/test_metrics.csv`, `runs/analysis/`). One run per experiment, seed 0, pairing file v2. Nothing is recomputed here.

        {INTRO_RUN}
        """),
        code(SETUP),
        code('''\
        import matplotlib.pyplot as plt
        import numpy as np
        import pandas as pd

        EXPS = {"A real only": "expA_real_only", "B + multiplicative": "expB_multiplicative",
                "C + RWSC-Fusion": "expC_rwsc", "D + concat": "expD_concat"}
        SPLITS = ["val", "test_easy", "test_hard", "test_hidden"]
        m = pd.concat([pd.read_csv(ROOT / f"runs/detect/{r}/test_metrics.csv").assign(exp=e) for e, r in EXPS.items()])'''),
        md("## Overall mAP@0.5:0.95 (and change vs A)"),
        code('''\
        overall = m[m["class"] == "all"].pivot(index="exp", columns="split", values="mAP50-95").reindex(index=list(EXPS), columns=SPLITS)
        display(overall.round(3))
        display((overall - overall.loc["A real only"]).round(3).iloc[1:])'''),
        md("## Per class on the test sets (knife is the hard class)"),
        code('''\
        per = m[m.split != "val"].pivot_table(index=["split", "exp"], columns="class", values="mAP50-95")[["knife", "wrench", "scissors"]]
        display(per.round(3))

        fig, axes = plt.subplots(1, 3, figsize=(15, 3.8), sharey=True)
        for ax, split in zip(axes, SPLITS[1:]):
            t = m[m.split == split].pivot(index="exp", columns="class", values="mAP50-95").reindex(index=list(EXPS))
            x = np.arange(4)
            for k, e in enumerate(EXPS):
                ax.bar(x + (k - 1.5) * 0.2, t.loc[e, ["all", "knife", "wrench", "scissors"]], 0.2, label=e)
            ax.set_xticks(x, ["all", "knife", "wrench", "scissors"])
            ax.set_title(f"{split}: mAP50-95")
            ax.set_ylim(0, 1)
            ax.grid(axis="y", alpha=0.3)
        axes[0].legend(fontsize=8)
        plt.tight_layout()
        plt.show()'''),
        md("## Synthesis quality\nFID/KID: item crops of each synthetic set vs real PIDray item crops (lower = closer to real). Background preservation: network output vs bag more than 8 px outside the item."),
        code('''\
        display(pd.read_csv(ROOT / "runs/analysis/fid_kid.csv"))
        display(pd.read_csv(ROOT / "runs/analysis/background_preservation.csv"))'''),
        md("""
        ## Takeaways (from `docs/summaries/07_results.md`, `docs/summaries/08_interpretation.md`)
        - All three synthetic sets improve overall mAP50-95 on test_easy and test_hard; almost all of the gain comes from knives.
        - Ranking B > D > C on all three test sets: the simple multiplicative composite (B) helps most.
        - Our RWSC-Fusion (C) preserves the bag better than the concat ablation (D) but over-saturates items, and does not improve detection.
        - One seed per experiment so far: treat differences of about 0.01–0.02 as unresolved (repeated seeds are pending).
        """),
    ]


NOTEBOOKS = {
    "00_pipeline_in_one_example.ipynb": nb00,
    "01_lab_items.ipynb": nb01,
    "02_pidray_dataset.ipynb": nb02,
    "03_synthesis.ipynb": nb03,
    "04_rwsc_fusion.ipynb": nb04,
    "05_detectors.ipynb": nb05,
    "06_results.ipynb": nb06,
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--execute", action="store_true", help="run each notebook and save its outputs")
    a = ap.parse_args()
    for name, build in NOTEBOOKS.items():
        path = OUT / name
        notebook(build(), path)
        if a.execute:
            print("running", name, flush=True)
            execute(path)
        print("wrote", path.relative_to(ROOT).as_posix(), flush=True)


if __name__ == "__main__":
    main()
