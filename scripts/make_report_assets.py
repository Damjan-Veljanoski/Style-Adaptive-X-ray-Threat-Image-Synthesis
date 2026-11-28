"""Collect and generate every figure, table and example image for the report and slides into report_assets/.

Usage (from the repo root, after experiments A-D, the synthetic sets and runs/analysis exist):
    python scripts/make_report_assets.py            # everything
    python scripts/make_report_assets.py results    # one section (pipeline, data, synthesis, style, rwsc,
                                                    # detector, results, qualitative, tables)
Only reads runs/, data/ and the raw scans; never modifies them. See report_assets/README.md for captions.
"""
from __future__ import annotations

import json
import re
from decimal import ROUND_HALF_UP, Decimal
import shutil
import sys
from collections import Counter, defaultdict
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
from xray_tip.paths import from_repo_path  # noqa: E402

OUT = ROOT / "report_assets"
RUNS = ROOT / "runs" / "detect"
YOLO = ROOT / "data" / "pidray_yolo"
SYNTH = ROOT / "data" / "synth"
LAB = ROOT / "data" / "lab"
RAW = ROOT / "Data Aug Project"
CLASSES = ["knife", "wrench", "scissors"]
SPLITS = ["test_easy", "test_hard", "test_hidden"]
EXPS = {"A": "expA_real_only", "B": "expB_multiplicative", "C": "expC_rwsc", "D": "expD_concat"}
EXP_LABEL = {"A": "A real only", "B": "B + multiplicative TIP", "C": "C + RWSC-Fusion", "D": "D + concat ablation"}
METHODS = {"multiplicative": "B", "rwsc": "C", "concat": "D"}

# Chart palette (validated with the dataviz checker: categorical slots 1-3 pass adjacent and all-pairs CVD
# checks; aqua is below 3:1 contrast, so bars carry direct value labels). A = baseline in neutral grey.
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
EXP_COLOR = {"A": "#8a8986", "B": "#2a78d6", "C": "#eb6834", "D": "#1baf7a"}
CLASS_COLOR = {"knife": "#e87ba4", "wrench": "#008300", "scissors": "#6250d6"}
GROUP_COLOR = {"lab items (our scanner)": "#c3c2b7", "real PIDray items": "#52514e",
               "synthetic: multiplicative": EXP_COLOR["B"], "synthetic: rwsc": EXP_COLOR["C"],
               "synthetic: concat": EXP_COLOR["D"]}
BOX_BGR = {"knife": (60, 60, 235), "wrench": (235, 140, 0), "scissors": (0, 170, 0)}

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": "#b5b4ae", "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10,
    "font.size": 9.5, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
})


# ----------------------------------------------------------------------------- helpers

def d(*parts) -> Path:
    p = OUT.joinpath(*parts)
    p.mkdir(parents=True, exist_ok=True)
    return p


def save(fig, path: Path, dpi: int = 200) -> None:
    kw = {"pil_kwargs": {"quality": 92}} if path.suffix == ".jpg" else {}
    fig.savefig(path, dpi=dpi, bbox_inches="tight", **kw)
    plt.close(fig)
    print("  ", path.relative_to(ROOT))


def copy(src: Path, dst: Path) -> None:
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print("  ", dst.relative_to(ROOT))
    else:
        print("   missing:", src.relative_to(ROOT))


def imwrite(path: Path, img: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 92] if path.suffix == ".jpg" else [])


def rgb(img: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def photo_grid(rows: list[list[np.ndarray]], path: Path, col_titles=None, row_titles=None, cell=2.6,
               titles=None) -> None:
    nr, nc = len(rows), max(len(r) for r in rows)
    fig, axes = plt.subplots(nr, nc, figsize=(cell * nc, cell * nr * 0.82), squeeze=False)
    for i in range(nr):
        for j in range(nc):
            ax = axes[i][j]
            ax.axis("off")
            if j < len(rows[i]) and rows[i][j] is not None:
                ax.imshow(rgb(rows[i][j]))
            if titles is not None and j < len(titles[i]) and titles[i][j]:
                ax.set_title(titles[i][j], fontsize=8, fontweight="normal", color=INK2)
            if i == 0 and col_titles:
                ax.set_title(col_titles[j], fontsize=9.5, fontweight="bold")
            if j == 0 and row_titles:
                ax.text(-0.04, 0.5, row_titles[i], transform=ax.transAxes, rotation=90, ha="right",
                        va="center", fontsize=8.5, color=INK2)
    fig.tight_layout(pad=0.4)
    save(fig, path, dpi=170)


def draw_box(img, box, color, text=None, thick=2):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    cv2.rectangle(img, (x0, y0), (x1, y1), color, thick)
    if text:
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        yt = max(y0, th + 4)
        cv2.rectangle(img, (x0, yt - th - 4), (x0 + tw + 4, yt), color, -1)
        cv2.putText(img, text, (x0 + 2, yt - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def crop(img, box, margin=40, square=True):
    H, W = img.shape[:2]
    x0, y0, x1, y1 = box
    if square:
        cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2 + margin
        x0, x1, y0, y1 = cx - s, cx + s, cy - s, cy + s
    else:
        x0, y0, x1, y1 = x0 - margin, y0 - margin, x1 + margin, y1 + margin
    x0, y0 = int(max(x0, 0)), int(max(y0, 0))
    x1, y1 = int(min(x1, W)), int(min(y1, H))
    return img[y0:y1, x0:x1].copy()


def hu(v: float, nd: int = 3) -> float:
    """Round half up on the printed decimal value (0.7595 -> 0.760), matching the tables in docs/."""
    return float(Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def bar_labels(ax, bars, fmt="{:.3f}", size=7.5, rot=0):
    m = re.search(r"\.(\d)f", fmt)
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h, fmt.format(hu(h, int(m.group(1))) if m else h), ha="center", va="bottom", fontsize=size,
                color=INK2, rotation=rot)


def yolo_boxes(split: str, stem: str):
    img = cv2.imread(str(YOLO / "images" / split / f"{stem}.png"))
    H, W = img.shape[:2]
    out = []
    lp = YOLO / "labels" / split / f"{stem}.txt"
    for line in lp.read_text().split("\n") if lp.exists() else []:
        if line.strip():
            c, x, y, w, h = line.split()
            x, y, w, h = float(x) * W, float(y) * H, float(w) * W, float(h) * H
            out.append((CLASSES[int(c)], (x - w / 2, y - h / 2, x + w / 2, y + h / 2)))
    return img, out


def metrics() -> pd.DataFrame:
    rows = []
    for e, run in EXPS.items():
        df = pd.read_csv(RUNS / run / "test_metrics.csv")
        df["exp"] = e
        rows.append(df)
    return pd.concat(rows, ignore_index=True)


def md_table(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False, disable_numparse=True)


def write_table(df: pd.DataFrame, name: str, title: str, png: bool = True, col_w=None, decimals=None) -> None:
    t = d("09_tables")
    if decimals is not None:
        df = df.copy()
        for c in df.columns:
            if pd.api.types.is_float_dtype(df[c]):
                df[c] = df[c].map(lambda v: f"{hu(v, decimals):.{decimals}f}")
    df.to_csv(t / f"{name}.csv", index=False)
    (t / f"{name}.md").write_text(f"# {title}\n\n{md_table(df)}\n", encoding="utf-8")
    print("  ", (t / f"{name}.md").relative_to(ROOT))
    if png:
        nr, nc = df.shape
        width = min(max(0.105 * sum(3 + max([len(str(c))] + [len(str(v)) for v in df[c]]) for c in df.columns), 4), 16)
        fig, ax = plt.subplots(figsize=(width, 0.36 * nr + 0.9))
        ax.axis("off")
        if col_w is None:
            lens = [max([len(str(c))] + [len(str(v)) for v in df[c]]) + 3 for c in df.columns]
            col_w = [l / sum(lens) for l in lens]
        tb = ax.table(cellText=df.astype(str).values, colLabels=list(df.columns), loc="center", cellLoc="center",
                      colWidths=col_w)
        tb.auto_set_font_size(False)
        tb.set_fontsize(8.5)
        tb.scale(1, 1.35)
        for (r, c), cell in tb.get_celld().items():
            cell.set_edgecolor(GRID)
            if r == 0:
                cell.set_facecolor("#efeee9")
                cell.set_text_props(fontweight="bold")
            else:
                cell.set_facecolor(SURFACE)
        ax.set_title(title, pad=6)
        save(fig, t / f"{name}.png", dpi=200)


# ----------------------------------------------------------------------------- sample selection

def chosen_samples(per_class: int = 5) -> list[dict]:
    """Varied samples per class: spread over overlap density (empty bag area -> dense contents), distinct items."""
    meta = pd.read_csv(SYNTH / "multiplicative" / "meta.csv")
    out = []
    for c in CLASSES:
        m = meta[meta.cls == c].sort_values("overlap_density").reset_index(drop=True)
        used = set()
        for q in np.linspace(0.08, 0.92, per_class):
            k = int(q * (len(m) - 1))
            for off in range(len(m)):
                for kk in (k + off, k - off):
                    if 0 <= kk < len(m) and m.instance_id[kk] not in used:
                        used.add(m.instance_id[kk])
                        out.append(m.iloc[kk].to_dict())
                        break
                else:
                    continue
                break
    return out


def renders(s: dict, items: dict):
    pair = {**s, "angle": float(s["angle"]), "scale": float(s["scale"]), "flip": int(s["flip"]),
            "x0": int(s["x0"]), "y0": int(s["y0"])}
    bag, item_canvas, alpha, box = S.place(pair, items)
    out = {"bag": bag, "item": item_canvas, "alpha": S.blend(bag, item_canvas, alpha, "alpha")}
    for m in METHODS:
        out[m] = cv2.imread(str(SYNTH / m / "images" / f"{s['sample_id']}.png"))
    return out, box


# ----------------------------------------------------------------------------- 01 pipeline

def sec_pipeline() -> None:
    print("pipeline")
    o = d("01_pipeline")
    # schematic
    fig, ax = plt.subplots(figsize=(14, 4.4))
    ax.axis("off")
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0.3, 4.0)

    def box(x, y, w, h, t, fc="#efeee9", tc=INK):
        ax.add_patch(matplotlib.patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.08",
                                                       fc=fc, ec="#b5b4ae", lw=1))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8.3, color=tc)

    def arrow(a, b):
        ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.1))

    box(0.1, 2.75, 2.2, 0.95, "Lab scanner\n52 isolated-item scans\n(JPEG, read-only)")
    box(2.65, 2.75, 2.3, 0.95, "Hand-drawn masks\n44 items: 19 knife,\n17 scissors, 8 wrench")
    box(0.1, 0.65, 2.2, 0.95, "PIDray train split\nbags without our classes\n(14,861 candidates)")
    box(5.3, 1.65, 2.4, 1.05, "Pairing file (shared)\n3,000 samples, 1,000/class\nitem, bag, angle, flip,\nscale, position")
    for y, e, t in [(2.95, "B", "B  multiplicative TIP"), (1.8, "C", "C  RWSC-Fusion"), (0.65, "D", "D  concat ablation")]:
        box(8.1, y, 2.0, 0.75, t, EXP_COLOR[e], "white")
    box(10.6, 2.85, 2.9, 0.95, "Synthetic images\n+ automatic YOLO labels\n(3,000 per method)")
    box(10.6, 1.65, 2.9, 0.95, "YOLO26s detector, same settings A-D\n11,650 real PIDray train images\n+ 3,000 synthetic (B/C/D) or none (A)")
    box(10.6, 0.45, 2.9, 0.95, "Evaluation on REAL PIDray test sets\neasy 9,482 / hard 3,733 /\nhidden 5,005 images")
    arrow((2.3, 3.22), (2.65, 3.22))
    arrow((4.95, 3.0), (5.5, 2.7))
    arrow((2.3, 1.12), (5.3, 1.9))
    for y in (3.32, 2.17, 1.02):
        arrow((7.7, 2.17), (8.1, y))
        arrow((10.1, y), (10.6, 3.3))
    arrow((12.05, 2.85), (12.05, 2.6))
    arrow((12.05, 1.65), (12.05, 1.4))
    save(fig, o / "pipeline_diagram.png")

    # illustrated pipeline with real images of one sample
    items = {i.instance_id: i for i in S.load_items()}
    inst = pd.read_csv(LAB / "instances.csv").set_index("instance_id")
    s = chosen_samples(5)[2]
    r, box = renders(s, items)
    ir = inst.loc[s["instance_id"]]
    ib = (ir.bbox_x, ir.bbox_y, ir.bbox_x + ir.bbox_w, ir.bbox_y + ir.bbox_h)
    raw = crop(cv2.imread(str(RAW / ir.raw_file)), ib, 60)
    ov = cv2.imread(str(LAB / "overlays" / f"scan{int(ir.scan):02d}.jpg"))
    ov = crop(cv2.resize(ov, (1440, 960)), ib, 60)
    cut = cv2.imread(str(LAB / inst.loc[s["instance_id"], "cutout"]))
    synth = draw_box(r["multiplicative"].copy(), box, BOX_BGR[s["cls"]], s["cls"])
    panels = [raw, ov, cut, r["bag"], r["multiplicative"], synth]
    titles = ["1 raw lab scan (zoom)", "2 hand-drawn mask (zoom)", "3 item cutout", "4 PIDray bag (train)",
              "5 multiplicative TIP", "6 automatic label"]
    fig, axes = plt.subplots(1, 6, figsize=(17, 3.2))
    for ax, im, t in zip(axes, panels, titles):
        ax.imshow(rgb(im))
        ax.set_title(t, fontsize=10)
        ax.axis("off")
    fig.tight_layout(pad=0.5)
    save(fig, o / "pipeline_illustrated.jpg", dpi=170)


# ----------------------------------------------------------------------------- 02 data

def sec_data() -> None:
    print("data")
    o = d("02_data")
    inst = pd.read_csv(LAB / "instances.csv")
    man = pd.read_csv(LAB / "manifest.csv")
    # raw scans: variety across classes
    pick = {"knife": [6, 13, 31, 36], "scissors": [19, 27, 41, 43], "wrench": [46, 48, 51, 55]}
    def scan_box(sc):
        r = inst[inst.scan == sc]
        return (r.bbox_x.min(), r.bbox_y.min(), (r.bbox_x + r.bbox_w).max(), (r.bbox_y + r.bbox_h).max())

    rows, rows_ov, titles = [], [], []
    for c, scans in pick.items():
        row, row_ov, tr = [], [], []
        for sc in scans:
            m = man[man.scan == sc]
            if len(m):
                row.append(crop(cv2.imread(str(RAW / m.raw_file.iloc[0])), scan_box(sc), 70))
                ov = cv2.resize(cv2.imread(str(LAB / "overlays" / f"scan{sc:02d}.jpg")), (1440, 960))
                row_ov.append(crop(ov, scan_box(sc), 70))
                tr.append(f"scan {sc} - {c} (zoom)")
        rows.append(row)
        rows_ov.append(row_ov)
        titles.append(tr)
    photo_grid(rows, o / "lab_raw_scans.jpg", titles=titles, cell=3.2)
    photo_grid(rows_ov, o / "lab_hand_drawn_masks.jpg", titles=titles, cell=3.2)
    full = [cv2.imread(str(RAW / man[man.scan == sc].raw_file.iloc[0])) for sc in (6, 41, 55)]
    photo_grid([full], o / "lab_raw_scans_full_frame.jpg", titles=[["scan 6 (full frame)", "scan 41 (full frame)",
                                                                     "scan 55 (full frame)"]], cell=4.2)
    copy(LAB / "overlays" / "overview.jpg", o / "lab_masks_overview_all.jpg")
    # excluded / unusable scans for the limitations slide
    raws = sorted(RAW.glob("*.jpg"))
    by_num = {int(p.stem.split("-")[-1]): p for p in raws}
    ex = [(n, t) for n, t in [(8, "scan 8 - empty bag"), (23, "scan 23 - stripe artifact"), (25, "scan 25 - blank"),
                              (57, "scan 57 - pliers + wrench"), (42, "scan 42 - overlapping items"),
                              (10, "scan 10 - edge-on knife (unlabelled)")] if n in by_num]
    photo_grid([[cv2.imread(str(by_num[n])) for n, _ in ex[:3]], [cv2.imread(str(by_num[n])) for n, _ in ex[3:]]],
               o / "lab_excluded_scans.jpg", titles=[[t for _, t in ex[:3]], [t for _, t in ex[3:]]], cell=3.6)
    # all 44 cutouts
    ims, tt = [], []
    for c in CLASSES:
        for _, r in inst[inst["class"] == c].iterrows():
            im = cv2.imread(str(LAB / r.cutout))
            h, w = im.shape[:2]
            s = max(h, w)
            canvas = np.full((s, s, 3), 255, np.uint8)
            canvas[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = im
            ims.append(cv2.resize(canvas, (220, 220), interpolation=cv2.INTER_AREA))
            tt.append(f"{c} {r.instance_id}")
    nc = 8
    photo_grid([ims[i:i + nc] for i in range(0, len(ims), nc)], o / "lab_items_all_44.jpg",
               titles=[tt[i:i + nc] for i in range(0, len(tt), nc)], cell=1.9)
    # PIDray examples with ground truth: train per class + test subsets
    rng = np.random.default_rng(0)
    rows, titles = [], []
    for c in CLASSES:
        stems = [p.stem for p in sorted((YOLO / "labels" / "train").glob("*.txt"))
                 if any(l.startswith(f"{CLASSES.index(c)} ") for l in p.read_text().splitlines())]
        row, tr = [], []
        for st in rng.choice(stems, 4, replace=False):
            img, bx = yolo_boxes("train", st)
            for cc, b in bx:
                draw_box(img, b, BOX_BGR[cc], cc)
            row.append(img)
            tr.append(f"train {st}")
        rows.append(row)
        titles.append(tr)
    photo_grid(rows, o / "pidray_train_examples_gt.jpg", titles=titles, cell=3.4)
    rows, titles = [], []
    for sp in SPLITS:
        stems = [p.stem for p in sorted((YOLO / "labels" / sp).glob("*.txt")) if p.read_text().strip()]
        row, tr = [], []
        for st in rng.choice(stems, 4, replace=False):
            img, bx = yolo_boxes(sp, st)
            for cc, b in bx:
                draw_box(img, b, BOX_BGR[cc], cc)
            row.append(img)
            tr.append(f"{sp} {st}")
        rows.append(row)
        titles.append(tr)
    photo_grid(rows, o / "pidray_test_examples_gt.jpg", titles=titles, cell=3.4)
    # background pool with placement region
    pool = [from_repo_path(p) for p in (YOLO / "splits" / "backgrounds_train.txt").read_text().split()]
    ims, tt = [], []
    for p in rng.choice(pool, 8, replace=False):
        bag = cv2.imread(p)
        m = S.bag_mask(bag)
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        vis = bag.copy()
        cv2.drawContours(vis, cnts, -1, (0, 200, 255), 2)
        ims.append(vis)
        tt.append(Path(p).stem)
    photo_grid([ims[:4], ims[4:]], o / "background_pool_with_bag_region.jpg", titles=[tt[:4], tt[4:]], cell=3.4)

    # split statistics chart
    info = json.loads((YOLO / "split_info.json").read_text())["splits"]
    sp = ["train", "val"] + SPLITS
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    x = np.arange(len(sp))
    for k, c in enumerate(CLASSES):
        b = ax.bar(x + (k - 1) * 0.26, [info[s][c] for s in sp], 0.24, color=CLASS_COLOR[c], label=c)
        bar_labels(ax, b, "{:,.0f}", 7)
    ax.set_xticks(x, [f"{s}\n({info[s]['images']:,} images)" for s in sp])
    ax.set_ylabel("instances")
    ax.set_title("PIDray instances of our three classes per split")
    ax.legend(ncol=3, loc="upper right")
    save(fig, o / "pidray_split_counts.png")
    # lab item counts
    cnt = inst["class"].value_counts()
    fig, ax = plt.subplots(figsize=(4.2, 3))
    b = ax.bar(CLASSES, [cnt.get(c, 0) for c in CLASSES], color=[CLASS_COLOR[c] for c in CLASSES], width=0.6)
    bar_labels(ax, b, "{:.0f}", 9)
    ax.set_ylabel("hand-labelled items")
    ax.set_title("Lab items per class (37 scans)")
    save(fig, o / "lab_item_counts.png")

    # size distributions: real PIDray boxes vs synthetic boxes
    real = S.real_long_sides(YOLO / "labels" / "train", YOLO / "images" / "train")
    meta = pd.read_csv(SYNTH / "multiplicative" / "meta.csv")
    meta["long"] = np.maximum(meta.box_x1 - meta.box_x0, meta.box_y1 - meta.box_y0)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.3), sharey=False)
    for ax, c in zip(axes, CLASSES):
        bins = np.linspace(0, 450, 46)
        ax.hist(real[c], bins, density=True, color="#52514e", alpha=0.55, label=f"real PIDray train (median {np.median(real[c]):.0f})")
        ax.hist(meta[meta.cls == c]["long"], bins, density=True, histtype="step", lw=2, color=EXP_COLOR["B"],
                label=f"synthetic (median {meta[meta.cls == c]['long'].median():.0f})")
        ax.set_title(c)
        ax.set_xlabel("box long side (px)")
        ax.legend(fontsize=7.5)
    axes[0].set_ylabel("density")
    fig.suptitle("Item size: synthetic boxes vs real PIDray training boxes (pairing file v2)", fontweight="bold")
    fig.tight_layout()
    save(fig, o / "item_size_real_vs_synthetic.png")


# ----------------------------------------------------------------------------- 03 synthesis before/after

def sec_synthesis() -> None:
    print("synthesis")
    o = d("03_synthesis_before_after")
    items = {i.instance_id: i for i in S.load_items()}
    inst = pd.read_csv(LAB / "instances.csv").set_index("instance_id")
    samples = chosen_samples(5)
    cols = ["PIDray bag (before)", "lab item", "alpha paste (naive)", "B multiplicative TIP", "C RWSC-Fusion",
            "D concat ablation"]
    for c in CLASSES:
        full, zoom, labels = [], [], []
        for s in [x for x in samples if x["cls"] == c]:
            r, box = renders(s, items)
            cut = cv2.imread(str(LAB / inst.loc[s["instance_id"], "cutout"]))
            full.append([r["bag"], cut, r["alpha"], r["multiplicative"], r["rwsc"], r["concat"]])
            zoom.append([crop(r[k], box, 36) for k in ["bag", "item", "alpha", "multiplicative", "rwsc", "concat"]])
            labels.append(f"{s['sample_id']}\n{s['instance_id']}\noverlap {s['overlap_density']:.2f}")
            sd = o / "individual" / f"{c}_{s['sample_id']}"
            imwrite(sd / "0_bag_before.jpg", r["bag"])
            imwrite(sd / "1_lab_item_cutout.png", cut)
            imwrite(sd / "2_alpha_paste.jpg", r["alpha"])
            for k, m in enumerate(METHODS, start=3):
                imwrite(sd / f"{k}_{METHODS[m]}_{m}.jpg", r[m])
                imwrite(sd / f"{k}_{METHODS[m]}_{m}_with_label.jpg", draw_box(r[m].copy(), box, BOX_BGR[c], c))
                imwrite(sd / f"zoom_{k}_{METHODS[m]}_{m}.png", crop(r[m], box, 36))
            imwrite(sd / "zoom_0_bag_before.png", crop(r["bag"], box, 36))
            imwrite(sd / "zoom_2_alpha_paste.png", crop(r["alpha"], box, 36))
        photo_grid(full, o / f"before_after_{c}_full.jpg", col_titles=cols, row_titles=labels, cell=3.0)
        zc = ["bag (before)", "item placed", "alpha paste", "B multiplicative", "C RWSC-Fusion", "D concat"]
        photo_grid(zoom, o / f"before_after_{c}_zoom.jpg", col_titles=zc, row_titles=labels, cell=2.4)
    # one compact overview: one sample per class, zoomed, all methods
    rows, rl = [], []
    for c in CLASSES:
        s = [x for x in samples if x["cls"] == c][2]
        r, box = renders(s, items)
        rows.append([crop(r[k], box, 36) for k in ["bag", "alpha", "multiplicative", "rwsc", "concat"]])
        rl.append(c)
    photo_grid(rows, o / "before_after_overview_zoom.jpg",
               col_titles=["bag (before)", "alpha paste", "B multiplicative", "C RWSC-Fusion", "D concat"],
               row_titles=rl, cell=2.8)
    # same item, different bags (overlap): shows background adaptation
    meta = pd.read_csv(SYNTH / "multiplicative" / "meta.csv")
    top = meta.instance_id.value_counts().index[0]
    m = meta[meta.instance_id == top].sort_values("overlap_density")
    pick = m.iloc[np.linspace(0, len(m) - 1, 4).astype(int)]
    rows, rl = [], []
    for _, s in pick.iterrows():
        r, box = renders(s.to_dict(), items)
        rows.append([crop(r[k], box, 36) for k in ["bag", "multiplicative", "rwsc", "concat"]])
        rl.append(f"overlap {s.overlap_density:.2f}")
    photo_grid(rows, o / f"same_item_different_bags_{top}.jpg",
               col_titles=["bag (before)", "B multiplicative", "C RWSC-Fusion", "D concat"], row_titles=rl, cell=2.8)
    # contact sheets with automatic labels, same 16 samples for every method
    rng = np.random.default_rng(1)
    ids = rng.choice(meta.sample_id.values, 16, replace=False)
    mi = meta.set_index("sample_id")
    for mth in METHODS:
        ims = []
        for sid in ids:
            im = cv2.imread(str(SYNTH / mth / "images" / f"{sid}.png"))
            r_ = mi.loc[sid]
            ims.append(draw_box(im, (r_.box_x0, r_.box_y0, r_.box_x1, r_.box_y1), BOX_BGR[r_.cls], r_.cls))
        photo_grid([ims[i:i + 4] for i in range(0, 16, 4)], o / f"contact_sheet_{METHODS[mth]}_{mth}_with_labels.jpg",
                   cell=3.2)
    copy(ROOT / "runs" / "analysis" / "synthesis_side_by_side.jpg", o / "synthesis_side_by_side_analysis_panel.jpg")

    # protocol statistics
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.2))
    for c in CLASSES:
        mm = meta[meta.cls == c]
        axes[0].hist(mm.scale, np.linspace(0.4, 1.5, 23), histtype="step", lw=1.8, color=CLASS_COLOR[c], label=c)
        axes[2].hist(mm.overlap_density, np.linspace(0, 1, 26), histtype="step", lw=1.8, color=CLASS_COLOR[c], label=c)
    axes[0].set_title("zoom factor (clipped to 0.4-1.5)")
    axes[0].legend()
    axes[1].hist(meta.angle, np.linspace(0, 360, 25), color="#8a8986")
    axes[1].set_title("rotation angle (deg)")
    axes[2].set_title("overlap density under item")
    axes[2].set_xlabel("0 = empty bag area, 1 = dense contents")
    cx = (meta.box_x0 + meta.box_x1) / 2 / meta.img_w
    cy = (meta.box_y0 + meta.box_y1) / 2 / meta.img_h
    hb = axes[3].hexbin(cx, cy, gridsize=18, cmap="Blues", extent=(0, 1, 0, 1))
    axes[3].invert_yaxis()
    axes[3].set_title("item centre position (normalised)")
    axes[3].grid(False)
    fig.colorbar(hb, ax=axes[3], label="samples")
    fig.suptitle("Synthesis protocol: 3,000 samples, shared by B, C and D", fontweight="bold")
    fig.tight_layout()
    save(fig, o / "synthesis_protocol_statistics.png")


# ----------------------------------------------------------------------------- 04 style

def sec_style() -> None:
    print("style")
    o = d("04_scanner_style")
    copy(ROOT / "runs" / "analysis" / "style_comparison.png", o / "style_comparison_histograms.png")
    st = pd.read_csv(ROOT / "runs" / "analysis" / "style_comparison.csv")
    groups = list(GROUP_COLOR)
    for metric, lab in [("sat_mean", "mean HSV saturation"), ("value_mean", "mean HSV value (brightness)")]:
        fig, ax = plt.subplots(figsize=(9, 3.4))
        x = np.arange(len(CLASSES))
        w = 0.16
        for k, g in enumerate(groups):
            vals = [st[(st["class"] == c) & (st.group == g)][metric].iloc[0] for c in CLASSES]
            b = ax.bar(x + (k - 2) * w, vals, w * 0.92, color=GROUP_COLOR[g], label=g)
            bar_labels(ax, b, "{:.0f}", 7)
        ax.set_xticks(x, CLASSES)
        ax.set_ylabel(lab)
        ax.set_ylim(0, 255)
        ax.set_title(f"Item pixels: {lab}")
        ax.legend(ncol=3, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.12))
        save(fig, o / f"item_{metric.split('_')[0]}_by_group.png")


# ----------------------------------------------------------------------------- 05 rwsc

def sec_rwsc() -> None:
    print("rwsc")
    o = d("05_rwsc_training")
    rr = ROOT / "runs" / "rwsc"
    runs = {"RWSC-Fusion, lambda_LL 30 (used for C)": ("rwsc", EXP_COLOR["C"], "-"),
            "concat ablation, lambda_LL 30 (used for D)": ("concat", EXP_COLOR["D"], "-"),
            "RWSC-Fusion, paper weights (v1, recolours)": ("rwsc_v1_paperloss", "#8a8986", "--")}
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.4))
    for lab, (name, col, ls) in runs.items():
        df = pd.read_csv(rr / name / "losses.csv")
        for ax, k, t in zip(axes, ["ll", "csd", "recon"], ["L_LL (log-luminance)", "L_CSD (saturation correlation)", "L_recon (L1)"]):
            ax.plot(df.iteration, df[k], color=col, lw=0.6, alpha=0.25)
            ax.plot(df.iteration, df[k].rolling(10, min_periods=1).mean(), color=col, ls=ls, lw=1.9, label=lab)
            ax.set_title(t)
            ax.set_xlabel("iteration")
    axes[2].set_yscale("log")
    axes[0].legend(fontsize=7.5)
    fig.suptitle("Fusion-network training losses (unweighted terms, logged every 50 iterations; bold = moving average of 10)",
                 fontweight="bold")
    fig.tight_layout()
    save(fig, o / "fusion_training_losses.png")
    for name, tag in [("rwsc", "C_rwsc_lambda30"), ("concat", "D_concat_lambda30"), ("rwsc_v1_paperloss", "rwsc_v1_paper_weights")]:
        for it in ["001000", "004000", "012000"]:
            copy(rr / name / "samples" / f"iter_{it}.jpg", o / "samples" / f"{tag}_iter{it}.jpg")
    # loss-variant colour check (measured, docs/progress.md 2026-10-24)
    var = pd.DataFrame([
        ("paper weights (v1)", 18.8, 39.5, 1.12, 1.21, 0.77), ("lambda_bg 1", 11.4, 48.7, 1.11, 1.51, 0.47),
        ("lambda_LL 10", 12.3, 30.9, 0.96, 1.22, 0.91), ("lambda_LL 10 + bg 1", 9.0, 28.9, 0.92, 1.22, 0.88),
        ("lambda_LL 30 (1.5k it)", 11.7, 19.2, 0.95, 1.11, 0.95), ("lambda_LL 30, final (C)", 6.2, 31.2, 0.97, 1.05, 0.96),
        ("concat, lambda_LL 30 (D)", 12.2, 23.9, 0.97, 1.05, 0.98)],
        columns=["variant", "outMAE", "inMAE_vs_mult", "R_ratio", "G_ratio", "B_ratio"])
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.6))
    y = np.arange(len(var))
    for ax, k, t in [(axes[0], "outMAE", "change to the bag outside the item (grey levels)"),
                     (axes[1], "inMAE_vs_mult", "difference to multiplicative TIP inside the item")]:
        b = ax.barh(y, var[k], color=["#8a8986"] * 5 + [EXP_COLOR["C"], EXP_COLOR["D"]], height=0.6)
        for bb, v in zip(b, var[k]):
            ax.text(v + 0.4, bb.get_y() + bb.get_height() / 2, f"{v:.1f}", va="center", fontsize=8, color=INK2)
        ax.set_yticks(y, var.variant)
        ax.invert_yaxis()
        ax.set_title(t, fontsize=10)
        ax.grid(axis="y", visible=False)
    axes[1].set_yticklabels([])
    fig.suptitle("RWSC-Fusion loss variants: colour fidelity on 48 random triplets (lower is better)", fontweight="bold")
    fig.tight_layout()
    save(fig, o / "loss_variants_colour_fidelity.png")
    fig, ax = plt.subplots(figsize=(9, 3.4))
    x = np.arange(len(var))
    for k, (ch, col) in enumerate([("R_ratio", "#e34948"), ("G_ratio", "#008300"), ("B_ratio", "#2a78d6")]):
        b = ax.bar(x + (k - 1) * 0.26, var[ch], 0.24, color=col, label=ch[0])
        bar_labels(ax, b, "{:.2f}", 6.5)
    ax.axhline(1, color=INK, lw=1)
    ax.set_xticks(x, var.variant, rotation=20, ha="right")
    ax.set_ylabel("ratio to multiplicative TIP")
    ax.set_title("Per-channel colour inside the item relative to multiplicative TIP (1.0 = same colour)")
    ax.legend(ncol=3)
    save(fig, o / "loss_variants_channel_ratios.png")
    write_table(var, "rwsc_loss_variants", "RWSC-Fusion loss variants (colour check, 48 random triplets)")
    # background preservation
    bp = pd.concat([pd.read_csv(ROOT / "runs" / "analysis_v1" / "background_preservation.csv").query("model == 'rwsc_v1_paperloss'"),
                    pd.read_csv(ROOT / "runs" / "analysis" / "background_preservation.csv")])
    names = {"rwsc_v1_paperloss": "RWSC paper weights (v1)", "rwsc_v2": "RWSC lambda_LL 30 (C)", "concat": "concat ablation (D)"}
    cols = {"rwsc_v1_paperloss": "#8a8986", "rwsc_v2": EXP_COLOR["C"], "concat": EXP_COLOR["D"]}
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    for ax, k, t in [(axes[0], "MAE_outside_item", "MAE outside the item (lower is better)"),
                     (axes[1], "PSNR_outside_item_dB", "PSNR outside the item, dB (higher is better)")]:
        b = ax.bar([names[m] for m in bp.model], bp[k], color=[cols[m] for m in bp.model], width=0.6)
        bar_labels(ax, b, "{:.1f}", 8.5)
        ax.set_title(t, fontsize=10)
        ax.tick_params(axis="x", labelsize=8)
    fig.suptitle("Background preservation of the fusion networks (300 pairings, > 8 px from the item)", fontweight="bold")
    fig.tight_layout()
    save(fig, o / "background_preservation.png")


# ----------------------------------------------------------------------------- 06 detector training

def sec_detector() -> None:
    print("detector")
    o = d("06_detector_training")
    res = {e: pd.read_csv(RUNS / r / "results.csv") for e, r in EXPS.items()}
    for df in res.values():
        df.columns = [c.strip() for c in df.columns]
    panels = [("metrics/mAP50-95(B)", "validation mAP50-95"), ("metrics/mAP50(B)", "validation mAP50"),
              ("metrics/precision(B)", "validation precision"), ("metrics/recall(B)", "validation recall"),
              ("train/box_loss", "train box loss"), ("train/cls_loss", "train class loss"),
              ("val/box_loss", "validation box loss"), ("val/cls_loss", "validation class loss")]
    fig, axes = plt.subplots(2, 4, figsize=(16, 6.4))
    for ax, (k, t) in zip(axes.flat, panels):
        for e, df in res.items():
            ax.plot(df.epoch, df[k], color=EXP_COLOR[e], lw=1.7, label=EXP_LABEL[e])
        ax.set_title(t)
        ax.set_xlabel("epoch")
    axes[0][0].legend(fontsize=7.5)
    fig.suptitle("Detector training and validation curves, experiments A-D (YOLO26s, identical settings)", fontweight="bold")
    fig.tight_layout()
    save(fig, o / "training_validation_curves_A-D.png")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for e, df in res.items():
        ax.plot(df.epoch, df["metrics/mAP50-95(B)"], color=EXP_COLOR[e], lw=1.9, label=EXP_LABEL[e])
        best = df["metrics/mAP50-95(B)"].idxmax()
        ax.plot(df.epoch[best], df["metrics/mAP50-95(B)"][best], "o", ms=8, color=EXP_COLOR[e], mec=SURFACE, mew=2)
    ax.set_ylim(0.6, 0.92)
    ax.set_xlabel("epoch")
    ax.set_ylabel("validation mAP50-95")
    ax.set_title("Validation mAP50-95 per epoch (dot = best epoch, used for testing)")
    ax.legend(fontsize=8)
    save(fig, o / "validation_mAP50-95_A-D.png")
    for e, r in EXPS.items():
        copy(RUNS / r / "results.png", o / "ultralytics" / f"{e}_results.png")
        copy(RUNS / r / "plots" / "training_curves.png", o / "per_run" / f"{e}_training_curves.png")
        copy(RUNS / r / "plots" / "gpu_train.png", o / "per_run" / f"{e}_gpu_usage_training.png")
        copy(RUNS / r / "labels.jpg", o / "ultralytics" / f"{e}_label_distribution.jpg")
        for k in range(3):
            copy(RUNS / r / f"train_batch{k}.jpg", o / "augmented_training_batches" / f"{e}_train_batch{k}.jpg")
        copy(RUNS / r / "val_batch0_labels.jpg", o / "validation_batches" / f"{e}_val_batch0_ground_truth.jpg")
        copy(RUNS / r / "val_batch0_pred.jpg", o / "validation_batches" / f"{e}_val_batch0_predictions.jpg")
    copy(RUNS / "expA_real_only" / "plots" / "labels_check.png", o / "ultralytics" / "A_labels_check.png")

    # illustration of the detector augmentation types on one real training image
    rng = np.random.default_rng(4)
    stems = [p.stem for p in sorted((YOLO / "labels" / "train").glob("*.txt")) if p.read_text().strip().startswith("0 ")]
    img, bx = yolo_boxes("train", rng.choice(stems))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)

    def hsv_mod(sg, vg):
        h = hsv.copy()
        h[..., 1] = np.clip(h[..., 1] * sg, 0, 255)
        h[..., 2] = np.clip(h[..., 2] * vg, 0, 255)
        return cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR)

    ok, enc = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 60])
    jpg = cv2.imdecode(enc, 1)
    b0 = bx[0][1]
    panels = [(img, "original"), (hsv_mod(1, 1.4), "brightness +40% (hsv_v 0.4)"), (hsv_mod(1, 0.6), "brightness -40%"),
              (hsv_mod(1.3, 1), "saturation +30% (hsv_s 0.3)"), (hsv_mod(0.7, 1), "saturation -30%"),
              (img[:, ::-1].copy(), "horizontal flip"), (crop(img, b0, 25), "original (zoom)"),
              (crop(jpg, b0, 25), "JPEG quality 60 (zoom, D-008)")]
    photo_grid([[p for p, _ in panels[:4]], [p for p, _ in panels[4:]]], o / "detector_augmentation_examples.jpg",
               titles=[[t for _, t in panels[:4]], [t for _, t in panels[4:]]], cell=3.4)


# ----------------------------------------------------------------------------- 07 results

def sec_results() -> None:
    print("results")
    o = d("07_results")
    m = metrics()
    allr = m[m["class"] == "all"]
    # overall per metric
    for metric, lab in [("mAP50-95", "mAP50-95"), ("mAP50", "mAP50"), ("precision", "precision"), ("recall", "recall")]:
        fig, ax = plt.subplots(figsize=(8.5, 3.5))
        x = np.arange(len(SPLITS) + 1)
        sp = ["val"] + SPLITS
        for k, e in enumerate(EXPS):
            vals = [allr[(allr.exp == e) & (allr.split == s)][metric].iloc[0] for s in sp]
            b = ax.bar(x + (k - 1.5) * 0.2, vals, 0.18, color=EXP_COLOR[e], label=EXP_LABEL[e])
            bar_labels(ax, b, "{:.3f}", 6.5, rot=90)
        ax.set_xticks(x, sp)
        lo = allr[metric].min()
        ax.set_ylim(max(0, lo - 0.12), 1.04)
        ax.set_ylabel(lab)
        ax.set_title(f"Overall {lab}, all three classes (single seed)")
        ax.legend(ncol=4, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
        save(fig, o / f"overall_{metric}_A-D.png")
    # per class small multiples
    for metric in ["mAP50-95", "mAP50", "recall"]:
        fig, axes = plt.subplots(1, 3, figsize=(15, 3.5), sharey=True)
        for ax, c in zip(axes, CLASSES):
            cc = m[m["class"] == c]
            x = np.arange(len(SPLITS))
            for k, e in enumerate(EXPS):
                vals = [cc[(cc.exp == e) & (cc.split == s)][metric].iloc[0] for s in SPLITS]
                b = ax.bar(x + (k - 1.5) * 0.2, vals, 0.18, color=EXP_COLOR[e], label=EXP_LABEL[e])
                bar_labels(ax, b, "{:.2f}", 6.5, rot=90)
            ax.set_xticks(x, [s.replace("test_", "") for s in SPLITS])
            ax.set_title(c)
            ax.set_ylim(0, 1.1)
        axes[0].set_ylabel(metric)
        axes[1].legend(ncol=4, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
        fig.suptitle(f"Per-class {metric} on the real PIDray test sets", fontweight="bold")
        fig.tight_layout()
        save(fig, o / f"per_class_{metric}_A-D.png")
    # delta heatmap vs A
    cols = [(s, c) for s in SPLITS for c in ["all"] + CLASSES]
    D = np.array([[m[(m.exp == e) & (m.split == s) & (m["class"] == c)]["mAP50-95"].iloc[0]
                   - m[(m.exp == "A") & (m.split == s) & (m["class"] == c)]["mAP50-95"].iloc[0] for s, c in cols]
                  for e in ["B", "C", "D"]])
    fig, ax = plt.subplots(figsize=(13, 2.6))
    lim = np.abs(D).max()
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("div", ["#e34948", "#f3f2ee", "#2a78d6"])
    im = ax.imshow(D, cmap=cmap, vmin=-lim, vmax=lim, aspect="auto")
    for i in range(D.shape[0]):
        for j in range(D.shape[1]):
            ax.text(j, i, f"{D[i, j]:+.3f}", ha="center", va="center", fontsize=8, color=INK)
    ax.set_xticks(range(len(cols)), [f"{s.replace('test_', '')}\n{c}" for s, c in cols], fontsize=8)
    ax.set_yticks(range(3), [EXP_LABEL[e] for e in "BCD"])
    ax.grid(False)
    for j in (3.5, 7.5):
        ax.axvline(j, color=SURFACE, lw=3)
    fig.colorbar(im, ax=ax, label="change in mAP50-95 vs A", fraction=0.02)
    ax.set_title("Change in mAP50-95 relative to the real-only baseline A (blue = better)")
    save(fig, o / "delta_vs_A_heatmap.png")
    # knife confusion
    kc = knife_confusion()
    kc.to_csv(o / "knife_confusion.csv", index=False)
    fig, axes = plt.subplots(1, 3, figsize=(15, 3.2), sharey=True)
    seg = [("knife", "#2a78d6", "detected as knife"), ("scissors", "#eb6834", "predicted as scissors"),
           ("wrench", "#6250d6", "predicted as wrench"), ("missed", "#c3c2b7", "missed")]
    for ax, sp in zip(axes, SPLITS):
        sub = kc[kc.split == sp].set_index("exp").loc[list(EXPS)]
        left = np.zeros(len(sub))
        for k, col, lab in seg:
            ax.barh(range(len(sub)), sub[k], left=left, color=col, label=lab, height=0.62, edgecolor=SURFACE, lw=1)
            for i, (l, v) in enumerate(zip(left, sub[k])):
                if v > 0.045 * sub[["knife", "scissors", "wrench", "missed"]].sum(axis=1).iloc[0]:
                    ax.text(l + v / 2, i, f"{v:.0f}", ha="center", va="center", fontsize=8,
                            color="white" if k != "missed" else INK)
            left += sub[k].values
        ax.set_yticks(range(len(sub)), [EXP_LABEL[e] for e in sub.index])
        ax.invert_yaxis()
        ax.set_title(f"{sp} ({int(left[0])} real knives)")
        ax.grid(axis="y", visible=False)
    axes[1].legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8)
    fig.suptitle("Where do the real test knives go? (best prediction with IoU >= 0.5, score >= 0.25)", fontweight="bold")
    fig.tight_layout()
    save(fig, o / "knife_confusion_A-D.png")
    # v1 vs v2
    v1 = pd.read_csv(ROOT / "runs" / "analysis_v1" / "comparison.csv")
    v2 = pd.read_csv(ROOT / "runs" / "analysis" / "comparison.csv")
    fig, ax = plt.subplots(figsize=(9, 3.4))
    pos = 0
    ticks = []
    for e in "BCD":
        for s in SPLITS:
            def g(df):
                r = df[(df.run == EXPS[e]) & (df.split == s) & (df["class"] == "all")]
                return float(r["mAP50-95"].iloc[0])
            a, b = g(v1), g(v2)
            ax.plot([pos, pos], [a, b], color="#b5b4ae", lw=2)
            ax.plot(pos, a, "o", color="#c3c2b7", ms=8, label="v1 (flip bug)" if pos == 0 else None)
            ax.plot(pos, b, "o", color=EXP_COLOR[e], ms=8, mec=SURFACE, mew=1.5, label=f"v2 {EXP_LABEL[e]}" if s == SPLITS[0] else None)
            ticks.append(f"{e}\n{s.replace('test_', '')}")
            pos += 1
        pos += 0.6
    xs = [i + 0.6 * (i // 3) for i in range(9)]
    ax.set_xticks(xs, ticks)
    ax.set_ylabel("mAP50-95")
    ax.set_title("Pairing file v1 (item-size bug) vs v2 (fixed): run-to-run movement")
    ax.legend(fontsize=7.5, ncol=2)
    save(fig, o / "v1_vs_v2_mAP50-95.png")
    # FID / KID
    fk = pd.read_csv(ROOT / "runs" / "analysis" / "fid_kid.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    cols_ = [EXP_COLOR[METHODS[s]] for s in fk.set]
    lbl = [f"{METHODS[s]} {s}" for s in fk.set]
    b = axes[0].bar(lbl, fk.FID, color=cols_, width=0.6)
    bar_labels(axes[0], b, "{:.2f}", 8.5)
    axes[0].set_title("FID (lower = closer to real)")
    b = axes[1].bar(lbl, fk.KID_x1000, yerr=fk.KID_std_x1000, color=cols_, width=0.6, capsize=4, ecolor=INK2)
    bar_labels(axes[1], b, "{:.2f}", 8.5)
    axes[1].set_title("KID x 1000 (+- std over 50 subsets)")
    fig.suptitle("Realism of synthetic item crops vs 3,000 real PIDray item crops (Inception v3)", fontweight="bold")
    fig.tight_layout()
    save(fig, o / "fid_kid.png")
    # image quality vs detection gain
    dq = []
    for s in fk.set:
        e = METHODS[s]
        g = allr[(allr.exp == e) & (allr.split == "test_easy")]["mAP50-95"].iloc[0] - \
            allr[(allr.exp == "A") & (allr.split == "test_easy")]["mAP50-95"].iloc[0]
        dq.append((e, s, float(fk[fk.set == s].FID.iloc[0]), g))
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    for e, s, f, g in dq:
        ax.plot(f, g, "o", ms=11, color=EXP_COLOR[e], mec=SURFACE, mew=2)
        ax.annotate(f"{e} {s}", (f, g), xytext=(8, 4), textcoords="offset points", fontsize=8.5)
    ax.set_xlabel("FID of item crops (lower = more realistic)")
    ax.set_ylabel("test_easy mAP50-95 gain over A")
    ax.set_title("Image realism vs detection gain")
    save(fig, o / "fid_vs_detection_gain.png")
    for p in (ROOT / "runs" / "analysis").glob("comparison_*.png"):
        copy(p, o / "compare_runs_script" / p.name)
    # Ultralytics confusion matrices and PR curves per experiment and split
    for e, r in EXPS.items():
        for s in ["val"] + SPLITS:
            for f in ["confusion_matrix_normalized.png", "BoxPR_curve.png", "BoxF1_curve.png"]:
                copy(RUNS / r / "eval" / s / f, o / "ultralytics_per_split" / e / f"{s}_{f}")


def knife_confusion() -> pd.DataFrame:
    def iou(a, b):
        iw = max(0, min(a[2], b[2]) - max(a[0], b[0]))
        ih = max(0, min(a[3], b[3]) - max(a[1], b[1]))
        i = iw * ih
        return i / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i + 1e-9)
    rows = []
    for sp in SPLITS:
        gts = gt_boxes(sp)
        for e, r in EXPS.items():
            preds = preds_by_image(r, sp)
            cm = Counter()
            for st, g in gts.items():
                for c, b in g:
                    if c != "knife":
                        continue
                    cand = [p for p in preds.get(st, []) if iou(b, p[1]) >= 0.5]
                    cm[max(cand, key=lambda p: p[2])[0] if cand else "missed"] += 1
            rows.append({"split": sp, "exp": e, **{k: cm[k] for k in ["knife", "scissors", "wrench", "missed"]}})
    return pd.DataFrame(rows)


_GT, _PR = {}, {}


def gt_boxes(sp):
    if sp not in _GT:
        out = {}
        for lp in (YOLO / "labels" / sp).glob("*.txt"):
            rows = [l.split() for l in lp.read_text().splitlines() if l.strip()]
            if not rows:
                continue
            h, w = cv2.imread(str(YOLO / "images" / sp / f"{lp.stem}.png"), cv2.IMREAD_GRAYSCALE).shape
            out[lp.stem] = [(CLASSES[int(c)], ((float(x) - float(bw) / 2) * w, (float(y) - float(bh) / 2) * h,
                                               (float(x) + float(bw) / 2) * w, (float(y) + float(bh) / 2) * h))
                            for c, x, y, bw, bh in rows]
        _GT[sp] = out
    return _GT[sp]


def preds_by_image(run, sp, thr=0.25):
    if (run, sp) not in _PR:
        out = defaultdict(list)
        for p in json.load(open(RUNS / run / "eval" / sp / "predictions.json")):
            if p["score"] >= thr:
                x, y, w, h = p["bbox"]
                out[p["image_id"]].append((CLASSES[p["category_id"] - 1], (x, y, x + w, y + h), p["score"]))
        _PR[(run, sp)] = out
    return _PR[(run, sp)]


# ----------------------------------------------------------------------------- 08 qualitative

def sec_qualitative() -> None:
    print("qualitative")
    o = d("08_qualitative_detections")

    def iou(a, b):
        iw = max(0, min(a[2], b[2]) - max(a[0], b[0]))
        ih = max(0, min(a[3], b[3]) - max(a[1], b[1]))
        i = iw * ih
        return i / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i + 1e-9)

    def outcome(run, sp, st, b):
        cand = [p for p in preds_by_image(run, sp).get(st, []) if iou(b, p[1]) >= 0.5]
        return max(cand, key=lambda p: p[2])[0] if cand else "missed"

    def render(run, sp, st):
        img = cv2.imread(str(YOLO / "images" / sp / f"{st}.png"))
        for c, b in gt_boxes(sp)[st]:
            draw_box(img, b, (255, 255, 255), None, 3)
        for c, b, s in preds_by_image(run, sp).get(st, []):
            draw_box(img, b, BOX_BGR[c], f"{c} {s:.2f}")
        return img

    rng = np.random.default_rng(7)
    cases = {"knife_fixed_by_B": [], "knife_missed_by_all_A-D": [], "knife_fixed_by_C_or_D": []}
    for sp in SPLITS:
        for st, g in gt_boxes(sp).items():
            for c, b in g:
                if c != "knife":
                    continue
                oa, ob = outcome(EXPS["A"], sp, st, b), outcome(EXPS["B"], sp, st, b)
                oc, od = outcome(EXPS["C"], sp, st, b), outcome(EXPS["D"], sp, st, b)
                if oa != "knife" and ob == "knife":
                    cases["knife_fixed_by_B"].append((sp, st))
                if ob != "knife" and oa != "knife" and oc != "knife" and od != "knife":
                    cases["knife_missed_by_all_A-D"].append((sp, st))
                if oa != "knife" and (oc == "knife" or od == "knife"):
                    cases["knife_fixed_by_C_or_D"].append((sp, st))
    for name, lst in cases.items():
        lst = sorted(set(lst))
        if not lst:
            continue
        sel = [lst[i] for i in rng.choice(len(lst), min(8, len(lst)), replace=False)]
        for part in range(0, len(sel), 4):
            rows, rl = [], []
            for sp, st in sel[part:part + 4]:
                rows.append([render(EXPS[e], sp, st) for e in EXPS])
                rl.append(f"{sp}\n{st}")
            photo_grid(rows, o / f"{name}_{part // 4 + 1}.jpg", col_titles=[EXP_LABEL[e] for e in EXPS],
                       row_titles=rl, cell=3.4)
    (o / "LEGEND.txt").write_text("White thick box = ground truth. Coloured boxes = predictions with score >= 0.25: "
                                  "red = knife, blue = wrench, green = scissors (label shows class and score).\n"
                                  f"Counts over all three test sets: knives fixed by B {len(set(cases['knife_fixed_by_B']))} images, "
                                  f"knives missed by all of A-D {len(set(cases['knife_missed_by_all_A-D']))} images.\n",
                                  encoding="utf-8")
    # examples of all classes on each test split with B predictions
    for sp in SPLITS:
        stems = sorted(gt_boxes(sp))
        sel = rng.choice(stems, 8, replace=False)
        ims = [render(EXPS["B"], sp, st) for st in sel]
        photo_grid([ims[:4], ims[4:]], o / f"B_predictions_examples_{sp}.jpg", cell=3.4)
    for e in "AB":
        for sp in SPLITS:
            copy(RUNS / EXPS[e] / "eval" / f"errors_{sp}.jpg", o / "error_galleries" / f"{e}_errors_{sp}.jpg")
    copy(RUNS / "expA_real_only" / "plots" / "knife_crops_train_vs_test.jpg", o / "knife_crops_train_vs_test.jpg")


# ----------------------------------------------------------------------------- 09 tables

def sec_tables() -> None:
    print("tables")
    m = metrics()
    rows = []
    for e in EXPS:
        r = {"experiment": EXP_LABEL[e]}
        for s in ["val"] + SPLITS:
            r[s] = hu(m[(m.exp == e) & (m.split == s) & (m["class"] == "all")]["mAP50-95"].iloc[0], 3)
        r["knife test_easy"] = hu(m[(m.exp == e) & (m.split == "test_easy") & (m["class"] == "knife")]["mAP50-95"].iloc[0], 3)
        rows.append(r)
    write_table(pd.DataFrame(rows), "main_results_mAP50-95", "Main result: mAP50-95 on the real PIDray sets (single seed)", decimals=3)
    for metric in ["mAP50-95", "mAP50", "precision", "recall"]:
        rows = []
        for s in SPLITS:
            for e in EXPS:
                r = {"split": s, "exp": e}
                for c in ["all"] + CLASSES:
                    r[c] = hu(m[(m.exp == e) & (m.split == s) & (m["class"] == c)][metric].iloc[0], 3)
                rows.append(r)
        write_table(pd.DataFrame(rows), f"per_class_{metric}", f"Per-class {metric}, experiments A-D", decimals=3)
    kc = knife_confusion()
    kc.insert(2, "total", kc[["knife", "scissors", "wrench", "missed"]].sum(axis=1))
    write_table(kc, "knife_confusion", "Real test knives by predicted class (IoU >= 0.5, score >= 0.25)")
    fk = pd.read_csv(ROOT / "runs" / "analysis" / "fid_kid.csv")
    bp = pd.read_csv(ROOT / "runs" / "analysis" / "background_preservation.csv").set_index("model")
    q = pd.DataFrame([
        {"method": "B multiplicative TIP", "FID": fk.FID[0], "KID x1000": f"{fk.KID_x1000[0]:.2f} +- {fk.KID_std_x1000[0]:.2f}",
         "bg MAE": "0 (bag kept)", "bg PSNR dB": "inf"},
        {"method": "C RWSC-Fusion", "FID": fk.FID[1], "KID x1000": f"{fk.KID_x1000[1]:.2f} +- {fk.KID_std_x1000[1]:.2f}",
         "bg MAE": bp.loc["rwsc_v2", "MAE_outside_item"], "bg PSNR dB": bp.loc["rwsc_v2", "PSNR_outside_item_dB"]},
        {"method": "D concat ablation", "FID": fk.FID[2], "KID x1000": f"{fk.KID_x1000[2]:.2f} +- {fk.KID_std_x1000[2]:.2f}",
         "bg MAE": bp.loc["concat", "MAE_outside_item"], "bg PSNR dB": bp.loc["concat", "PSNR_outside_item_dB"]}])
    write_table(q, "synthesis_quality", "Synthesis quality: FID/KID of item crops; network background preservation")
    st = pd.read_csv(ROOT / "runs" / "analysis" / "style_comparison.csv")
    st = st.round(1)
    write_table(st, "item_colour_statistics", "Item-pixel HSV statistics: lab vs real vs synthetic")
    info = json.loads((YOLO / "split_info.json").read_text())["splits"]
    ds = pd.DataFrame([{"split": s, "images": info[s]["images"], "with our classes": info[s]["images_with_target"],
                        **{c: info[s][c] for c in CLASSES}} for s in ["train", "val"] + SPLITS])
    write_table(ds, "dataset_splits", "PIDray splits used (3 classes)")
    inst = pd.read_csv(LAB / "instances.csv")
    li = pd.DataFrame([{"class": c, "items": int((inst["class"] == c).sum()),
                        "scans": int(inst[inst["class"] == c].scan.nunique()),
                        "scan numbers": ", ".join(str(s) for s in sorted(inst[inst["class"] == c].scan.unique()))}
                       for c in CLASSES])
    write_table(li, "lab_items", "Hand-labelled lab items", col_w=[0.12, 0.08, 0.08, 0.6])
    hp = pd.DataFrame([("model", "YOLO26s (COCO-pretrained), Ultralytics 8.4.175"), ("image size", "640"),
                       ("epochs / batch", "50 / 16"), ("seed", "0 (deterministic)"), ("early stopping", "none (patience 100)"),
                       ("checkpoint", "best validation mAP50-95"), ("colour augmentation", "hsv_h 0, hsv_s 0.3, hsv_v 0.4"),
                       ("JPEG augmentation", "quality 60-95, p 0.5, all training images"),
                       ("training data A", "11,650 real"), ("training data B/C/D", "11,650 real + 3,000 synthetic")],
                      columns=["detector setting", "value"])
    write_table(hp, "detector_settings", "Detector settings (identical for A-D)", col_w=[0.3, 0.6])
    rw = pd.DataFrame([("architecture", "shared encoder (Conv-EA-Dense-Conv), RWSC module or concat, 2 decoders"),
                       ("parameters", "0.67M (RWSC), 0.41M (concat)"), ("channels", "64 (32 into EA-Dense, growth 16)"),
                       ("training data", "96,000 random 256x256 triplets (44 items x PIDray backgrounds)"),
                       ("iterations / batch", "12,000 / 8"), ("optimiser", "Adam 1e-4, cosine decay, grad clip 1.0"),
                       ("precision", "bf16 autocast, losses fp32"), ("losses", "30 x L_LL + L_CSD + L_recon (w1 = w2 = 1)"),
                       ("training time", "50.5 min (RWSC), 40.4 min (concat), RTX 5070"),
                       ("inference", "native resolution crop around item, pasted back")],
                      columns=["RWSC-Fusion setting", "value"])
    write_table(rw, "rwsc_settings", "RWSC-Fusion reimplementation settings", col_w=[0.25, 0.7])
    pr = pd.DataFrame([("A", "76.5", "2.6"), ("B", "94.4", "2.5"), ("C", "92.5", "2.5"), ("D", "91.8", "2.5")],
                      columns=["experiment", "training (min)", "evaluation (min)"])
    write_table(pr, "run_times", "Detector run times on one RTX 5070")
    v1 = pd.read_csv(ROOT / "runs" / "analysis_v1" / "comparison.csv")
    v2 = pd.read_csv(ROOT / "runs" / "analysis" / "comparison.csv")
    rows = []
    for e in "BCD":
        for s in SPLITS:
            g = lambda df: float(df[(df.run == EXPS[e]) & (df.split == s) & (df["class"] == "all")]["mAP50-95"].iloc[0])  # noqa: E731
            rows.append({"exp": e, "split": s, "v1 (flip bug)": hu(g(v1)), "v2 (fixed)": hu(g(v2)),
                         "change": f"{g(v2) - g(v1):+.3f}"})
    write_table(pd.DataFrame(rows), "v1_vs_v2", "mAP50-95: pairing file v1 vs v2", decimals=3)


# ----------------------------------------------------------------------------- 10 final comparison

FINAL = {"A": "A real only", "B": "B + multiplicative", "B+": "B+ + calibrated mult.", "C3": "C3 + RWSC-Fusion v3",
         "D3": "D3 + concat v3", "C v2": "C v2 (first version)", "D v2": "D v2 (first version)"}
FINAL_COLOR = {"A": EXP_COLOR["A"], "B": EXP_COLOR["B"], "B+": "#6250d6", "C3": EXP_COLOR["C"], "D3": EXP_COLOR["D"],
               "C v2": "#f3b79e", "D v2": "#a3dcc6"}
# optional conditions (brief Phase 7 and the generator replicate): tables and their own chart only
OPTIONAL = {"C3-g1": "C3-g1 (second RWSC v3 instance)", "E": "E (C3 without edge attention)",
            "F": "F (noise-matched B+)"}
OPTIONAL_COLOR = {"C3-g1": "#b8451c", "E": "#e8a33a", "F": "#9b8cf0"}
SET_LABEL = {"real PIDray": "real PIDray (train)", "multiplicative": "B", "multiplicative_cal": "B+", "rwsc": "C v2",
             "concat": "D v2", "rwsc_v3": "C3", "concat_v3": "D3"}
SET_COLOR = {"real PIDray": "#52514e", "multiplicative": FINAL_COLOR["B"], "multiplicative_cal": FINAL_COLOR["B+"],
             "rwsc": FINAL_COLOR["C v2"], "concat": FINAL_COLOR["D v2"], "rwsc_v3": FINAL_COLOR["C3"],
             "concat_v3": FINAL_COLOR["D3"]}


def seeds_chart(s: pd.DataFrame, cls: str, path: Path, metric: str = "mAP50-95", labels: dict | None = None,
                colors: dict | None = None) -> None:
    """Mean over seeds (bar), seed range (whisker) and every seed (dot) per condition and test set.
    `labels` / `colors` choose the conditions (default: the main comparison)."""
    labels, colors = labels or FINAL, colors or FINAL_COLOR
    t = s[(s.metric == metric) & (s["class"] == cls) & s.condition.isin(list(labels))]
    conds = [c for c in labels if c in set(t.condition)]
    fig, ax = plt.subplots(figsize=(10.5, 3.8))
    x = np.arange(len(SPLITS))
    w = 0.8 / len(conds)
    for k, c in enumerate(conds):
        r = t[t.condition == c].set_index("split").reindex(SPLITS)
        pos = x + k * w - 0.4 + w / 2
        single = bool((r.n == 1).all())
        b = ax.bar(pos, r["mean"], w * 0.92, color=colors[c], label=labels[c] + (" (1 seed)" if single else ""),
                   hatch="//" if single else None, edgecolor=SURFACE)
        if not single:
            ax.errorbar(pos, r["mean"], yerr=[r["mean"] - r["min"], r["max"] - r["mean"]], fmt="none", ecolor=INK, lw=1,
                        capsize=2.5)
            for p, vals in zip(pos, r["values"]):
                ys = [float(v) for v in str(vals).split(" / ")]
                ax.plot([p] * len(ys), ys, "o", ms=2.6, color=INK, zorder=3)
        for bb, m in zip(b, r["mean"]):
            ax.text(bb.get_x() + bb.get_width() / 2, 0.02 + (t["min"].min() - 0.12 if cls == "all" else 0), f"{hu(m, 3):.3f}",
                    ha="center", va="bottom", fontsize=6.5, rotation=90, color="white" if c not in ("C v2", "D v2") else INK)
    ax.set_xticks(x, SPLITS)
    lo = max(0.0, t["min"].min() - 0.12) if cls == "all" else 0.0
    ax.set_ylim(lo, min(1.0, t["max"].max() + 0.06))
    ax.set_ylabel(metric)
    ax.set_title(f"{metric}, {'all classes' if cls == 'all' else cls}: mean over seeds 0-2, whisker = seed range, dots = seeds")
    ax.legend(ncol=4, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    save(fig, path)


def sec_final() -> None:
    """Figures and tables of the final comparison (seeds, calibration, v3 generators, gates, fusion metrics)."""
    print("final")
    o = d("10_final")
    A = ROOT / "runs" / "analysis"
    rr = ROOT / "runs" / "rwsc"
    pm = lambda r: (f"{hu(r['mean'], 3):.3f} ± {hu(r['std'], 3):.3f}" + ("" if r["n"] >= 3 else f" ({int(r['n'])} seeds)")  # noqa: E731
                    if r["n"] > 1 else f"{hu(r['mean'], 3):.3f} (1 seed)")

    # ---- detection over seeds
    if (A / "seeds_summary.csv").exists():
        s = pd.read_csv(A / "seeds_summary.csv")
        conds = [c for c in FINAL if c in set(s.condition)]
        for cls in ["all", "knife", "wrench", "scissors"]:
            seeds_chart(s, cls, o / f"seeds_mAP50-95_{cls}.png")
        m = s[s.metric == "mAP50-95"].set_index(["condition", "split", "class"])
        rows = []
        for c in conds:
            r = {"condition": FINAL[c], "seeds": int(m.loc[(c, "test_easy", "all")].n)}
            for sp in ["val"] + SPLITS:
                r[sp] = pm(m.loc[(c, sp, "all")])
            for sp in SPLITS:
                r[f"knife {sp.replace('test_', '')}"] = pm(m.loc[(c, sp, "knife")])
            rows.append(r)
        write_table(pd.DataFrame(rows), "final_main_results_mAP50-95",
                    "Final comparison: mAP50-95 on the real PIDray sets, mean ± std over seeds")
        for metric in ["mAP50-95", "mAP50", "precision", "recall"]:
            mm = s[s.metric == metric].set_index(["condition", "split", "class"])
            rows = [{"split": sp, "condition": c, **{k: pm(mm.loc[(c, sp, k)]) for k in ["all"] + CLASSES}}
                    for sp in SPLITS for c in conds]
            write_table(pd.DataFrame(rows), f"final_per_class_{metric}", f"Final comparison: per-class {metric}, mean ± std over seeds")
        rows = [{"split": sp, "condition": c, **{k: m.loc[(c, sp, k)]["values"] for k in ["all"] + CLASSES}}
                for sp in SPLITS for c in conds]
        write_table(pd.DataFrame(rows), "final_per_seed_mAP50-95", "mAP50-95 per seed (seed 0 / 1 / 2)")
        # difference to A with the reading rule
        pairs = pd.read_csv(A / "seeds_pairs.csv") if (A / "seeds_pairs.csv").exists() else pd.DataFrame()
        if len(pairs):
            pairs["diff_of_means"] = pairs["diff_of_means"].map(lambda v: f"{v:+.3f}")
            write_table(pairs, "final_reading_rule", "Reading rule per pair (mAP50-95): supported only if the seed ranges do not overlap",
                        png=False)
            sup = pairs[pairs.verdict.str.startswith("supported")]
            write_table(sup, "final_supported_differences", "Differences supported under the reading rule (mAP50-95)",
                        png=0 < len(sup) <= 40)
        others = [c for c in conds if c != "A"]
        cols = [(sp, k) for sp in SPLITS for k in ["all"] + CLASSES]
        D = np.array([[m.loc[(c, sp, k)]["mean"] - m.loc[("A", sp, k)]["mean"] for sp, k in cols] for c in others])
        ok = np.array([[m.loc[(c, sp, k)].n > 1 and (m.loc[(c, sp, k)]["min"] > m.loc[("A", sp, k)]["max"]
                                                      or m.loc[(c, sp, k)]["max"] < m.loc[("A", sp, k)]["min"])
                        for sp, k in cols] for c in others])
        from matplotlib.colors import LinearSegmentedColormap
        fig, ax = plt.subplots(figsize=(13, 0.55 * len(others) + 1.6))
        lim = np.abs(D).max()
        im = ax.imshow(D, cmap=LinearSegmentedColormap.from_list("div", ["#e34948", "#f3f2ee", "#2a78d6"]), vmin=-lim,
                       vmax=lim, aspect="auto")
        for i in range(D.shape[0]):
            for j in range(D.shape[1]):
                ax.text(j, i, f"{D[i, j]:+.3f}" + ("*" if ok[i, j] else ""), ha="center", va="center", fontsize=8,
                        color=INK, fontweight="bold" if ok[i, j] else "normal")
        ax.set_xticks(range(len(cols)), [f"{sp.replace('test_', '')}\n{k}" for sp, k in cols], fontsize=8)
        ax.set_yticks(range(len(others)), [FINAL[c] for c in others])
        ax.grid(False)
        for j in (3.5, 7.5):
            ax.axvline(j, color=SURFACE, lw=3)
        fig.colorbar(im, ax=ax, label="mean mAP50-95 minus A", fraction=0.02)
        ax.set_title("Change in mean mAP50-95 relative to A (* = seed ranges do not overlap; v2 rows: one seed)")
        save(fig, o / "delta_vs_A_heatmap_seeds.png")
        copy(A / "seeds_comparison.md", o / "seeds_comparison.md")
        copy(A / "seeds_mAP50-95.png", o / "compare_seeds_script_mAP50-95.png")
        # optional conditions next to the calibrated main conditions they belong with
        opt = [c for c in OPTIONAL if c in set(s.condition)]
        if opt:
            lab = {**{c: FINAL[c] for c in ["B+", "C3", "D3"]}, **OPTIONAL}
            col = {**{c: FINAL_COLOR[c] for c in ["B+", "C3", "D3"]}, **OPTIONAL_COLOR}
            for cls in ["all", "knife"]:
                seeds_chart(s, cls, o / f"seeds_mAP50-95_optional_{cls}.png", labels=lab, colors=col)
            rows = []
            for c in ["B+", "C3", "D3"] + opt:
                r = {"condition": lab[c], "seeds": int(m.loc[(c, "test_easy", "all")].n)}
                for sp in SPLITS:
                    r[sp] = pm(m.loc[(c, sp, "all")])
                for sp in SPLITS:
                    r[f"knife {sp.replace('test_', '')}"] = pm(m.loc[(c, sp, "knife")])
                r["per-seed test_easy"] = m.loc[(c, "test_easy", "all")]["values"]
                rows.append(r)
            write_table(pd.DataFrame(rows), "final_optional_conditions_mAP50-95",
                        "Optional conditions next to B+, C3 and D3: mAP50-95, mean ± std over the seeds available")

    # ---- calibration
    cal = ROOT / "configs" / "calibration.yaml"
    if cal.exists():
        import yaml
        c = yaml.safe_load(cal.read_text())
        rows = [{"class": k, **{f"k_{ch.upper()}": c["exponents"][k][ch] for ch in "rgb"},
                 **{f"W1 before {ch.upper()}": c["wasserstein_before"][k][ch] for ch in "rgb"},
                 **{f"W1 after {ch.upper()}": c["wasserstein_after"][k][ch] for ch in "rgb"}} for k in CLASSES]
        write_table(pd.DataFrame(rows), "final_calibration_exponents",
                    "Item exponents per class and channel; Wasserstein distance to real train items (grey levels)", decimals=2)
        copy(A / "calibration_fit.png", o / "calibration_fit.png")

    # ---- loss tests
    if (A / "loss_tests.csv").exists():
        lt = pd.read_csv(A / "loss_tests.csv")
        fig, axes = plt.subplots(1, 3, figsize=(15, 0.36 * len(lt) + 1.6), sharey=True)
        y = np.arange(len(lt))
        for ax, (key, title) in zip(axes, [("dS", "saturation minus reference (grey levels)"),
                                            ("dV", "value minus reference (grey levels)")]):
            for k, cls in enumerate(CLASSES):
                ax.barh(y + (k - 1) * 0.27, lt[f"{cls} {key}"], 0.25, color=CLASS_COLOR[cls], label=cls)
            ax.axvline(0, color=INK, lw=1)
            for v in (-15, 15):
                ax.axvline(v, color=INK2, lw=0.8, ls=":")
            ax.set_title(title, fontsize=10)
            ax.grid(axis="y", visible=False)
        b = axes[2].barh(y, lt.outMAE, 0.6, color="#8a8986")
        for bb, v in zip(b, lt.outMAE):
            axes[2].text(v + 0.08, bb.get_y() + bb.get_height() / 2, f"{v:.2f}", va="center", fontsize=8, color=INK2)
        axes[2].axvline(3, color=INK2, lw=0.8, ls=":")
        axes[2].set_title("raw output vs bag outside the item (gate 3)", fontsize=10)
        axes[2].grid(axis="y", visible=False)
        axes[0].set_yticks(y, [f"{r} ({s})" if len(s) < 40 else r for r, s in zip(lt.run, lt.settings)], fontsize=7.5)
        axes[0].invert_yaxis()
        axes[0].legend(fontsize=7.5)
        fig.suptitle("Fusion-loss tests, 6,000 iterations: item statistics against the calibrated composite (dotted = gate limits)",
                     fontweight="bold")
        fig.tight_layout()
        save(fig, o / "loss_tests_item_statistics.png")
        yn = lambda v: "pass" if v else "FAIL"  # noqa: E731
        t = pd.DataFrame({"run": lt.run, "settings (vs v2)": lt.settings, "outMAE": lt.outMAE.round(2),
                          "R/G/B": [f"{r:.2f}/{g:.2f}/{b_:.2f}" for r, g, b_ in zip(lt.R, lt.G, lt.B)],
                          **{f"{cls} dS/dV": [f"{a:+.0f}/{v:+.0f}" for a, v in zip(lt[f"{cls} dS"], lt[f"{cls} dV"])] for cls in CLASSES},
                          "G1": lt["G1 all"].map(yn), "G2": lt["G2 all"].map(yn), "G3 near ref.": lt["G3a all"].map(yn),
                          "G4": lt.G4.map(yn), "G5": lt.G5.map(yn)})
        write_table(t, "final_loss_tests", "Fusion-loss tests on calibrated items (6,000 iterations; train-split gates)", png=False)

    # ---- synthetic sets: item statistics, gates, panels
    if (A / "synth_quality_v3.csv").exists():
        q = pd.read_csv(A / "synth_quality_v3.csv")
        sets = [s_ for s_ in SET_LABEL if s_ in set(q.set)]
        fig, axes = plt.subplots(1, 4, figsize=(17, 3.6))
        for ax, (key, title) in zip(axes, [("S", "mean saturation"), ("V", "mean value"), ("bright", "share of pixels with V > 200"),
                                            ("HF", "high-frequency energy")]):
            x = np.arange(len(CLASSES))
            w = 0.8 / len(sets)
            for k, s_ in enumerate(sets):
                vals = [q[(q.cls == c_) & (q.set == s_)][key].iloc[0] for c_ in CLASSES]
                ax.bar(x + k * w - 0.4 + w / 2, vals, w * 0.92, color=SET_COLOR[s_], label=SET_LABEL[s_])
            ax.set_xticks(x, CLASSES)
            ax.set_title(title, fontsize=10)
        axes[0].legend(ncol=len(sets), fontsize=7.5, loc="upper left", bbox_to_anchor=(0, -0.12))
        fig.suptitle("Item-region statistics of the synthetic sets and of real PIDray train items (120 pairings / 200 instances per class)",
                     fontweight="bold")
        fig.tight_layout()
        save(fig, o / "item_statistics_all_sets.png")
        t = q.copy()
        t["set"] = t.set.map(SET_LABEL)
        write_table(t.round({"S": 1, "V": 1, "dark": 3, "bright": 3, "HF": 2}), "final_item_statistics",
                    "Item-region statistics per class and set (S, V, dark and bright shares, high-frequency energy)")
        for cls in CLASSES:
            copy(A / f"synth_quality_panel_{cls}_v3.jpg", o / f"panel_{cls}_all_sets.jpg")
    gates_rows = []
    if (A / "synth_quality_gates_v3.csv").exists():
        g = pd.read_csv(A / "synth_quality_gates_v3.csv")
        cc = pd.read_csv(A / "colour_check_v3.csv").set_index("name") if (A / "colour_check_v3.csv").exists() else None
        fid = pd.read_csv(A / "fid_kid_v3.csv").set_index("set") if (A / "fid_kid_v3.csv").exists() else None
        yn = lambda v: "pass" if v else "FAIL"  # noqa: E731
        for s_, net in [("rwsc", "rwsc"), ("concat", "concat"), ("rwsc_v3", "rwsc_v3"), ("concat_v3", "concat_v3")]:
            gg = g[g.set == s_].set_index("cls")
            if not len(gg):
                continue
            r = {"generator": SET_LABEL[s_],
                 "G1 high-freq.": " / ".join(yn(gg.loc[c_].G1_HF) for c_ in CLASSES),
                 "G2 bright": " / ".join(yn(gg.loc[c_].G2_bright) for c_ in CLASSES),
                 "G3 near composite": " / ".join(yn(gg.loc[c_].G3_near_reference) for c_ in CLASSES),
                 "G3 vs real": " / ".join(yn(gg.loc[c_].G3_not_further_from_real) for c_ in CLASSES)}
            if cc is not None and net in cc.index:
                r["G4 outMAE"] = f"{cc.loc[net].outMAE:.2f} ({yn(cc.loc[net].outMAE <= 3)})"
                r["G5 R/G/B"] = f"{cc.loc[net].R:.2f}/{cc.loc[net].G:.2f}/{cc.loc[net].B:.2f} ({yn(cc.loc[net].G5)})"
            if fid is not None and s_ in fid.index and "multiplicative_cal" in fid.index:
                r["G7 FID"] = f"{fid.loc[s_].FID:.2f} ({yn(fid.loc[s_].FID <= fid.loc['multiplicative_cal'].FID + 1.5)})"
            gates_rows.append(r)
        if gates_rows:
            write_table(pd.DataFrame(gates_rows), "final_gates",
                        "Gates per generator (per class: knife / wrench / scissors); G6 is the visual check", png=False)

    # ---- synthesis quality measures
    if (A / "fid_kid_v3.csv").exists():
        fk = pd.read_csv(A / "fid_kid_v3.csv")
        lab = {"real_vs_real": "real vs real", **SET_LABEL}
        col = {"real_vs_real": "#52514e", **SET_COLOR}
        fig, axes = plt.subplots(1, 2, figsize=(11, 3.3))
        b = axes[0].bar([lab[s_] for s_ in fk.set], fk.FID, color=[col[s_] for s_ in fk.set], width=0.62)
        bar_labels(axes[0], b, "{:.2f}", 8)
        axes[0].set_title("FID (lower = closer to real)")
        b = axes[1].bar([lab[s_] for s_ in fk.set], fk.KID_x1000, yerr=fk.KID_std_x1000, color=[col[s_] for s_ in fk.set],
                        width=0.62, capsize=4, ecolor=INK2)
        bar_labels(axes[1], b, "{:.2f}", 8)
        axes[1].set_title("KID x 1000 (± std over 50 subsets)")
        fig.suptitle("Realism of item crops against 3,000 real PIDray train crops; 'real vs real' = a second, disjoint real set",
                     fontweight="bold")
        fig.tight_layout()
        save(fig, o / "fid_kid_all_sets.png")
        t = fk.copy()
        t["set"] = t.set.map(lab)
        write_table(t, "final_fid_kid", "FID / KID of item crops against real PIDray train crops")
    if (A / "background_preservation_v3.csv").exists():
        write_table(pd.read_csv(A / "background_preservation_v3.csv"), "final_background_preservation",
                    "Raw network output against the bag more than 8 px outside the item (300 pairings)")
    if (A / "fusion_metrics_by_set.csv").exists():
        fm = pd.read_csv(A / "fusion_metrics_by_set.csv")
        write_table(fm[["cls", "set", "QABF", "EI", "S", "V", "bright", "dark", "HF"]].round(3), "final_fusion_metrics",
                    "Edge-based fusion metrics (Q^AB/F, edge intensity) and item statistics per set, 3,000 images")
        copy(A / "fusion_metrics_binned.png", o / "fusion_metrics_by_bin.png")
        copy(A / "fusion_metrics_bin_examples.jpg", o / "fusion_metrics_bin_examples.jpg")
        copy(A / "fusion_metrics_binned.md", o / "fusion_metrics_binned.md")
    copy(A / "synthesis_side_by_side_v3.jpg", o / "synthesis_side_by_side_all_methods.jpg")
    copy(A / "style_comparison_v3.png", o / "style_comparison_histograms_all_sets.png")
    for f in ["hidden_scissors.md", "item_stats_by_split.md", "loss_tests.md", "comparison.md"]:
        copy(A / f, o / f)

    # ---- v3 generator training
    runs = {"RWSC-Fusion v3 (C3)": ("rwsc_v3", FINAL_COLOR["C3"]), "concat v3 (D3)": ("concat_v3", FINAL_COLOR["D3"])}
    if all((rr / n / "losses.csv").exists() for n, _ in runs.values()):
        terms = [("ll", "L_LL (windows 1, 3, 7)"), ("csd", "pointwise saturation term"), ("grad", "log-gradient term"),
                 ("bg", "background L1"), ("recon", "L_recon")]
        fig, axes = plt.subplots(1, 5, figsize=(19, 3.3))
        for lab_, (name, col) in runs.items():
            df = pd.read_csv(rr / name / "losses.csv")
            for ax, (k, t_) in zip(axes, terms):
                ax.plot(df.iteration, df[k], color=col, lw=0.6, alpha=0.25)
                ax.plot(df.iteration, df[k].rolling(10, min_periods=1).mean(), color=col, lw=1.9, label=lab_)
                ax.set_title(t_, fontsize=10)
                ax.set_xlabel("iteration")
        for ax in axes[1:]:
            ax.set_yscale("log")
        axes[0].legend(fontsize=7.5)
        fig.suptitle("v3 generator training losses (unweighted terms; bold = moving average of 10)", fontweight="bold")
        fig.tight_layout()
        save(fig, o / "v3_training_losses.png")
        for name in ["rwsc_v3", "concat_v3"]:
            for it in ["001000", "004000", "012000"]:
                copy(rr / name / "samples" / f"iter_{it}.jpg", o / "samples" / f"{name}_iter{it}.jpg")


SECTIONS = {"pipeline": sec_pipeline, "data": sec_data, "synthesis": sec_synthesis, "style": sec_style,
            "rwsc": sec_rwsc, "detector": sec_detector, "results": sec_results, "qualitative": sec_qualitative,
            "tables": sec_tables, "final": sec_final}

if __name__ == "__main__":
    for name in sys.argv[1:] or SECTIONS:
        SECTIONS[name]()
