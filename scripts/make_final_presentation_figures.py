"""Figures made only for the final presentation and the final report ("midterm vs final" comparisons).

    python scripts/make_final_presentation_figures.py                      # run from the repo root
    python scripts/make_final_presentation_figures.py --data-root <path>   # checkout that holds data/synth

Writes report_assets/11_final_presentation/. All numbers are read from the tracked tables in
report_assets/09_tables/ (written by scripts/make_report_assets.py) or are the midterm values of
docs/progress.md (2026-10-25, pairing file v2, seed 0); nothing is measured here.

The image figures need the rendered synthetic sets (data/synth/<set>/, git-ignored) and the PIDray
backgrounds named in their meta.csv. In a git worktree those are in the main checkout: pass its path
as --data-root. The charts and formulas need only tracked files.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "report_assets" / "09_tables"
OUT = ROOT / "report_assets" / "11_final_presentation"

# colour code of the decks and of report_assets/10_final
INK, MUTED, SURFACE, GRID = "#14213D", "#4A5568", "#FCFCFB", "#E3E6EB"
COLOR = {"A": "#8A8985", "B": "#2A78D6", "B+": "#6550D6", "C": "#EA6A35", "D": "#1BAF7A"}
SPLITS = ["test_easy", "test_hard", "test_hidden"]

# midterm results: one seed (seed 0), pairing file v2, first-version generators (docs/progress.md, 2026-10-25)
MIDTERM = {
    "all": {"A": [0.713, 0.752, 0.598], "B": [0.778, 0.780, 0.616], "C": [0.731, 0.760, 0.599],
            "D": [0.752, 0.776, 0.611]},
    "knife": {"A": [0.339, 0.535, 0.288], "B": [0.521, 0.588, 0.341], "C": [0.384, 0.538, 0.319],
              "D": [0.421, 0.580, 0.335]},
}
FINAL_NAME = {"A": "A", "B": "B", "B+": "B+", "C": "C3", "D": "D3"}

# the same pairings in every set: one per class (chosen for a clearly visible item on bag contents)
GRID_SAMPLES = [("knife", "syn_01202"), ("wrench", "syn_01532"), ("scissors", "syn_01921")]
ZOOM_SAMPLE = "syn_01202"
TITLE_SAMPLES = ["syn_01315", "syn_01532"]
SETS = {"B": "multiplicative", "C v2": "rwsc", "D v2": "concat", "B+": "multiplicative_cal", "C3": "rwsc_v3",
        "D3": "concat_v3"}

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#B9BEC7", "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
                     "savefig.facecolor": SURFACE})


# ----------------------------------------------------------------------------- helpers

def seed_values(cls: str) -> dict[str, list[list[float]]]:
    """Per-seed mAP50-95 of the final runs: {condition: [[seed values] for each test set]}."""
    out: dict[str, list[list[float]]] = {}
    with open(TABLES / "final_per_seed_mAP50-95.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["split"] in SPLITS:
                out.setdefault(r["condition"], [[], [], []])[SPLITS.index(r["split"])] = \
                    [float(v) for v in r[cls].split(" / ")]
    return out


def meta_row(data_root: Path, sample: str) -> dict:
    with open(data_root / "data" / "synth" / "rwsc_v3" / "meta.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["sample_id"] == sample:
                return r
    raise KeyError(sample)


def window(m: dict, img_size: tuple[int, int], context: float, min_side: int) -> tuple[int, int, int, int]:
    """Square crop around the item box with `context` times its long side, kept inside the image."""
    x0, y0, x1, y1 = (int(m[k]) for k in ("box_x0", "box_y0", "box_x1", "box_y1"))
    w, h = img_size
    side = min(int(max(max(x1 - x0, y1 - y0) * context, min_side)), w, h)
    left = min(max((x0 + x1) // 2 - side // 2, 0), w - side)
    top = min(max((y0 + y1) // 2 - side // 2, 0), h - side)
    return left, top, left + side, top + side


def load(data_root: Path, set_name: str | None, m: dict) -> Image.Image:
    """The synthetic image of a set, or the untouched background when set_name is None."""
    path = Path(m["background"]) if set_name is None else \
        data_root / "data" / "synth" / set_name / "images" / f"{m['sample_id']}.png"
    return Image.open(path).convert("RGB")


# ----------------------------------------------------------------------------- image figures

def fig_then_vs_now_grid(data_root: Path) -> None:
    """Rows: one pairing per class. Columns: bag, the three midterm sets, the three final sets."""
    cols = [("bag (before)", None), ("B multiplicative", "multiplicative"), ("C RWSC-Fusion v2", "rwsc"),
            ("D concat v2", "concat"), ("B+ calibrated", "multiplicative_cal"), ("C3 RWSC-Fusion v3", "rwsc_v3"),
            ("D3 concat v3", "concat_v3")]
    widths = [1, 0.06, 1, 1, 1, 0.14, 1, 1, 1]          # narrow spacers after the bag and between the groups
    fig = plt.figure(figsize=(13.4, 5.95))
    gs = fig.add_gridspec(len(GRID_SAMPLES), len(widths), width_ratios=widths, wspace=0.03, hspace=0.03,
                          left=0.035, right=0.998, top=0.875, bottom=0.005)
    col_index = [0, 2, 3, 4, 6, 7, 8]
    for r, (cls, sample) in enumerate(GRID_SAMPLES):
        m = meta_row(data_root, sample)
        box = window(m, (int(m["img_w"]), int(m["img_h"])), 1.45, 150)
        for c, (title, set_name) in zip(col_index, cols):
            ax = fig.add_subplot(gs[r, c])
            ax.imshow(load(data_root, set_name, m).crop(box).resize((360, 360), Image.LANCZOS))
            ax.set_xticks([]), ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(False)
            if r == 0:
                ax.set_title(title, fontsize=10.5, color=INK, fontweight="bold", pad=5)
            if c == 0:
                ax.set_ylabel(cls, fontsize=11, color=INK, fontweight="bold")
    for x0, x1, label, colour in [(0.186, 0.570, "MIDTERM  (first-version generators)", MUTED),
                                  (0.612, 0.998, "FINAL  (calibrated items, v3 losses)", COLOR["C"])]:
        fig.text((x0 + x1) / 2, 0.965, label, ha="center", va="center", fontsize=11.5, color=colour,
                 fontweight="bold")
        fig.add_artist(plt.Line2D([x0, x1], [0.94, 0.94], color=colour, lw=1.6))
    fig.savefig(OUT / "then_vs_now_grid.jpg", dpi=150, pil_kwargs={"quality": 92})
    plt.close(fig)


def fig_artifact_zoom(data_root: Path) -> None:
    """Close-up of one knife: the first-version patterns next to the fixed networks."""
    cols = [("B multiplicative\n(physics reference)", "multiplicative"),
            ("C v2 (midterm)\ndot pattern, over-saturated", "rwsc"),
            ("D v2 (midterm)\ncoloured outline", "concat"),
            ("C3 (final)", "rwsc_v3"), ("D3 (final)", "concat_v3")]
    m = meta_row(data_root, ZOOM_SAMPLE)
    box = window(m, (int(m["img_w"]), int(m["img_h"])), 0.62, 90)
    fig, axes = plt.subplots(1, len(cols), figsize=(12.6, 3.1))
    for ax, (title, set_name) in zip(axes, cols):
        ax.imshow(load(data_root, set_name, m).crop(box).resize((420, 420), Image.NEAREST))
        ax.set_xticks([]), ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(title, fontsize=10, color=INK, fontweight="bold", pad=5)
    fig.subplots_adjust(left=0.004, right=0.996, top=0.83, bottom=0.01, wspace=0.03)
    fig.savefig(OUT / "artifact_zoom.jpg", dpi=150, pil_kwargs={"quality": 93})
    plt.close(fig)


def fig_title_images(data_root: Path) -> None:
    for k, sample in enumerate(TITLE_SAMPLES, 1):
        m = meta_row(data_root, sample)
        box = window(m, (int(m["img_w"]), int(m["img_h"])), 1.35, 150)
        for tag, set_name in [("bag", None), ("c3", "rwsc_v3")]:
            load(data_root, set_name, m).crop(box).resize((640, 640), Image.LANCZOS).save(
                OUT / f"title_{k}_{tag}.jpg", quality=92)


def fig_closing_pair(data_root: Path) -> None:
    """The same knife from the midterm RWSC-Fusion (v2) and the final one (v3), for the closing slide."""
    m = meta_row(data_root, ZOOM_SAMPLE)
    box = window(m, (int(m["img_w"]), int(m["img_h"])), 1.0, 120)
    for tag, set_name in [("midterm_c", "rwsc"), ("final_c", "rwsc_v3")]:
        load(data_root, set_name, m).crop(box).resize((640, 640), Image.LANCZOS).save(
            OUT / f"closing_{tag}.jpg", quality=92)


def fig_recap_images() -> None:
    """Bag, alpha paste and multiplicative composite of one scissors pairing, cut from the tracked
    side-by-side figure (cells of 240 px under a 34 px header)."""
    sheet = Image.open(ROOT / "report_assets" / "10_final" / "synthesis_side_by_side_all_methods.jpg")
    top = sheet.height - 240
    for col, tag in enumerate(["bag", "alpha", "mult"]):
        sheet.crop((col * 240, top, (col + 1) * 240, top + 240)).resize((480, 480), Image.LANCZOS).save(
            OUT / f"recap_{tag}.jpg", quality=92)


def fig_calibration_items() -> None:
    """Lab cutouts before and after the item calibration (D-021), one knife and one wrench."""
    sys.path.insert(0, str(ROOT / "src"))
    import cv2
    from xray_tip.synthesis import calibrate_item, load_calibration
    cal = load_calibration(ROOT / "configs" / "calibration.yaml")
    picks = {}
    with open(ROOT / "data" / "lab" / "instances.csv", newline="") as f:
        for r in csv.DictReader(f):
            picks.setdefault(r["class"], []).append(r["instance_id"])
    fig, axes = plt.subplots(1, 4, figsize=(8.4, 2.25))
    k = 0
    for cls, idx in [("knife", 3), ("wrench", 1)]:
        inst = picks[cls][idx]
        raw = cv2.imread(str(ROOT / "data" / "lab" / "cutouts" / f"{inst}.png"))
        done = calibrate_item(raw, cal[cls])
        for img, tag in [(raw, "lab scan"), (done, "calibrated")]:
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            h, w = rgb.shape[:2]
            if h > w:                                   # show every item lying down
                rgb = np.rot90(rgb)
            axes[k].imshow(rgb)
            axes[k].set_title(f"{cls}: {tag}", fontsize=9.5, color=INK, fontweight="bold", pad=4)
            axes[k].set_xticks([]), axes[k].set_yticks([])
            for s in axes[k].spines.values():
                s.set_visible(False)
            k += 1
    fig.subplots_adjust(left=0.005, right=0.995, top=0.86, bottom=0.02, wspace=0.05)
    fig.savefig(OUT / "calibration_items.jpg", dpi=160, pil_kwargs={"quality": 93}, facecolor="white")
    plt.close(fig)


# ----------------------------------------------------------------------------- charts

def fig_then_vs_now_detection(cls: str) -> None:
    """Midterm (one seed, first-version generators) next to final (mean of three seeds, seed range)."""
    final = seed_values(cls)
    conds = ["A", "B", "B+", "C", "D"]
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 3.9), sharey=True)
    for k, (ax, split) in enumerate(zip(axes, SPLITS)):
        for i, c in enumerate(conds):
            vals = np.array(final[FINAL_NAME[c]][k])
            mid = MIDTERM[cls].get(c, [None] * 3)[k]
            if mid is not None:
                ax.bar(i - 0.2, mid, 0.38, color=COLOR[c], alpha=0.38, hatch="///", edgecolor="white", lw=0)
                ax.text(i - 0.2, mid + 0.006, f"{mid:.3f}", ha="center", va="bottom", fontsize=7.6, color=MUTED,
                        rotation=90)
            ax.bar(i + 0.2, vals.mean(), 0.38, color=COLOR[c])
            ax.errorbar(i + 0.2, vals.mean(), yerr=[[vals.mean() - vals.min()], [vals.max() - vals.mean()]],
                        fmt="none", ecolor=INK, lw=1.1, capsize=2.5)
            ax.plot([i + 0.2] * len(vals), vals, "o", ms=2.6, color=INK, zorder=3)
            ax.text(i + 0.2, vals.max() + 0.006, f"{vals.mean():.3f}", ha="center", va="bottom", fontsize=7.6,
                    color=INK, rotation=90, fontweight="bold")
        ax.set_xticks(range(len(conds)), ["A\nreal only", "B\nmult.", "B+\ncalibrated\n(new)",
                                          "C\nRWSC-Fusion", "D\nconcat"], fontsize=8.6)
        ax.set_title(split, fontsize=11, color=INK, fontweight="bold")
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    lows = [v for c in conds for k in range(3) for v in final[FINAL_NAME[c]][k]] + \
           [v for c in MIDTERM[cls].values() for v in c]
    axes[0].set_ylim(max(0.0, min(lows) - 0.10), max(lows) + 0.075)
    axes[0].set_ylabel("mAP50-95" + ("" if cls == "all" else f", {cls}"))
    handles = [plt.Rectangle((0, 0), 1, 1, color=MUTED, alpha=0.38, hatch="///", ec="white", lw=0),
               plt.Rectangle((0, 0), 1, 1, color=MUTED)]
    fig.legend(handles, ["midterm: one seed, first-version generators",
                         "final: mean of seeds 0-2 (whisker = seed range, dots = seeds), fixed generators"],
               loc="lower center", ncol=2, frameon=False, fontsize=9.5)
    fig.subplots_adjust(left=0.055, right=0.995, top=0.92, bottom=0.27, wspace=0.05)
    fig.savefig(OUT / f"then_vs_now_detection_{cls}.png", dpi=170)
    plt.close(fig)


def fig_knife_value_by_split() -> None:
    """Mean HSV value of real knives per split against the lab knives before and after calibration.

    Reporting only: read from report_assets/10_final/item_stats_by_split.md, which was computed after all
    generator decisions (D-005). Nothing was tuned on these numbers."""
    real = {"train\n(fit target)": 118.5, "test_easy": 181.6, "test_hard": 133.0, "test_hidden": 82.7}
    fig, ax = plt.subplots(figsize=(5.6, 3.3))
    ax.bar(list(real), list(real.values()), 0.6, color=["#52514E", "#8A8985", "#8A8985", "#8A8985"])
    for i, v in enumerate(real.values()):
        ax.text(i, v - 16, f"{v:.0f}", ha="center", fontsize=10, color="white", fontweight="bold")
    for y, label, colour in [(141.5, "lab knives in B (142)", COLOR["B"]),
                             (107.6, "after calibration, B+ (108)", COLOR["B+"])]:
        ax.axhline(y, color=colour, lw=1.8, ls="--", label=label)
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    ax.set_ylim(0, 235)
    ax.set_ylabel("mean HSV value of knife pixels")
    ax.set_title("Real PIDray knives are rendered differently in every split", fontsize=10.5, color=INK,
                 fontweight="bold")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "knife_value_by_split.png", dpi=170)
    plt.close(fig)


def fig_quality_then_vs_now() -> None:
    """Four item/background measures of the RWSC generator, midterm (v2) against final (v3)."""
    panels = [("high-frequency energy\ninside knives", 19.35, 5.07, 12.33, "real knives"),
              ("share of knife pixels\nwith V > 200", 0.445, 0.045, 0.133, "real knives"),
              ("knife saturation", 187.7, 175.3, 161.8, "real knives"),
              ("change to the bag outside\nthe item (MAE, grey levels)", 6.11, 2.02, 1.938, "paper's model")]
    fig, axes = plt.subplots(1, 4, figsize=(12.6, 3.0))
    for ax, (title, then, now, ref, ref_name) in zip(axes, panels):
        ax.bar([0, 1], [then, now], 0.62, color=["#F3B79E", COLOR["C"]])
        for x, v in [(0, then), (1, now)]:
            ax.text(x, v, f"{v:.3g}" if v < 1 else f"{v:.1f}", ha="center", va="bottom", fontsize=10, color=INK,
                    fontweight="bold")
        ax.axhline(ref, color=INK, lw=1.4, ls="--", label=f"{ref_name}: {ref:.3g}" if ref < 1 else
                   f"{ref_name}: {ref:.1f}")
        ax.legend(loc="upper right", frameon=False, fontsize=8.4, handlelength=1.6)
        ax.set_xticks([0, 1], ["midterm\nC v2", "final\nC3"], fontsize=9.5)
        ax.set_title(title, fontsize=9.8, color=INK, fontweight="bold")
        ax.set_ylim(0, max(then, now, ref) * 1.42)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    fig.tight_layout(w_pad=1.6)
    fig.savefig(OUT / "quality_then_vs_now.png", dpi=170)
    plt.close(fig)


# ----------------------------------------------------------------------------- formulas

def formula(name: str, tex: str, size: float = 17, colour: str = INK) -> None:
    fig = plt.figure(figsize=(0.1, 0.1))
    fig.text(0, 0, tex, fontsize=size, color=colour, math_fontfamily="cm")
    fig.savefig(OUT / f"{name}.png", dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def formulas() -> None:
    formula("eq_calibration", r"$I'_c \;=\; 255\,\left(I_c/255\right)^{k_c}, \qquad c \in \{R,G,B\}$")
    formula("eq_loss_v2", r"$\mathcal{L}_{\mathrm{v2}} \;=\; 30\,\mathcal{L}_{LL}^{\,7\times7}"
                          r" \;+\; \mathcal{L}_{CSD}^{\,\mathrm{corr}} \;+\; \mathcal{L}_{rec}$")
    formula("eq_loss_v3", r"$\mathcal{L}_{\mathrm{v3}} \;=\; 30\,\mathcal{L}_{LL}^{\,1,3,7}"
                          r" \;+\; \mathcal{L}_{sat}^{\,\mathrm{point}} \;+\; \mathcal{L}_{rec}"
                          r" \;+\; 10\,\mathcal{L}_{\nabla\log} \;+\; 10\,\mathcal{L}_{bg}$")
    formula("eq_multiplicative", r"$I_{fb} \;=\; I_b\,(1-\alpha) \;+\; \alpha\,\frac{I_b\,I_f}{255}$")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-root", type=Path, default=ROOT,
                    help="checkout that holds data/synth (default: this repository)")
    ap.add_argument("--only-charts", action="store_true", help="skip the figures that need data/synth")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for cls in ("all", "knife"):
        fig_then_vs_now_detection(cls)
    fig_knife_value_by_split()
    fig_quality_then_vs_now()
    formulas()
    fig_calibration_items()
    fig_recap_images()
    if not a.only_charts:
        if not (a.data_root / "data" / "synth" / "rwsc_v3" / "meta.csv").exists():
            sys.exit(f"{a.data_root} has no data/synth/rwsc_v3: pass --data-root or use --only-charts")
        fig_then_vs_now_grid(a.data_root)
        fig_artifact_zoom(a.data_root)
        fig_title_images(a.data_root)
        fig_closing_pair(a.data_root)
    for p in sorted(OUT.iterdir()):
        print(f"wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
