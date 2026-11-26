"""Edge-based fusion metrics and the analysis by class, location, scale and overlap (course brief; the
paper's Table 2 measures). Train-split data only: the 3,000 pairings and their rendered sets.

Per synthetic image and set, on the crop around the item (label box + 16 px):
    Q^AB/F   Xydeas-Petrovic edge-preservation measure (2000): how much of the edge strength and orientation
             of the two sources, A = item canvas and B = bag, is found in the fused image F (0-1, higher is
             better). The item source is the item the method was given: the raw lab item, or the calibrated
             item for sets rendered with calibration (their folder holds calibration.yaml).
    EI       edge intensity: mean Sobel gradient magnitude of the fused crop (grey levels).
and inside the item mask the statistics of check_synth_quality.py (mean saturation S and value V, bright
share V > 200, dark share V < 40, high-frequency energy HF).

Bins (from the pairing and the bag): class; overlap-density terciles (bag darkness under the item); item
long-side terciles (label box, pixels); item centre in the inner or outer half of the bag region (inner =
further from the bag outline than the median bag pixel).

Usage (from the repo root; sets as label=folder under data/synth):
    python scripts/analyze_fusion_metrics.py "B=multiplicative" "B+=multiplicative_cal" "C v2=rwsc" \
        "D v2=concat" "C3=rwsc_v3" "D3=concat_v3"
Writes to runs/analysis/: fusion_metrics_per_sample.csv, fusion_metrics_by_set.csv/.md (overall and per
class), fusion_metrics_binned.csv/.md, fusion_metrics_binned.png and fusion_metrics_bin_examples.jpg.
"""
from __future__ import annotations

import argparse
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
sys.path.insert(0, str(ROOT / "scripts"))
from xray_tip import synthesis as S  # noqa: E402
from check_synth_quality import hf_energy  # noqa: E402

OUT = ROOT / "runs" / "analysis"
CLASSES = S.CLASSES
MEASURES = ["QABF", "EI", "S", "V", "bright", "dark", "HF"]


def sobel(g: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Edge strength and orientation (radians in [-pi/2, pi/2]) of a grey image."""
    sx = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3)
    sy = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
    with np.errstate(divide="ignore", invalid="ignore"):
        ang = np.where(sx == 0, np.pi / 2, np.arctan(sy / sx))
    return np.hypot(sx, sy), ang


def qabf(a: np.ndarray, b: np.ndarray, f: np.ndarray) -> float:
    """Q^AB/F of Xydeas and Petrovic for grey sources a, b and fused image f (float arrays, 0-255).

    For each source, edge-strength preservation G = weaker / stronger gradient magnitude and orientation
    preservation A = 1 - |angle difference| / (pi / 2) pass through sigmoids (constants of the original
    paper: Gamma_g 0.9994, kappa_g -15, sigma_g 0.5; Gamma_a 0.9879, kappa_a -22, sigma_a 0.8); the
    product is weighted by the source's own edge strength and normalised."""
    (ga, aa), (gb, ab), (gf, af) = sobel(a), sobel(b), sobel(f)

    def q(gs, as_):
        hi, lo = np.maximum(gs, gf), np.minimum(gs, gf)
        g = np.divide(lo, hi, out=np.zeros_like(hi), where=hi > 0)
        ang = 1 - np.abs(as_ - af) / (np.pi / 2)
        return (0.9994 / (1 + np.exp(-15 * (g - 0.5)))) * (0.9879 / (1 + np.exp(-22 * (ang - 0.8))))

    den = (ga + gb).sum()
    return float((q(ga, aa) * ga + q(gb, ab) * gb).sum() / den) if den > 0 else np.nan


def edge_intensity(f: np.ndarray) -> float:
    return float(sobel(f)[0].mean())


def inner_half(bag: np.ndarray, box: tuple[int, int, int, int]) -> bool:
    """True if the item centre is deeper inside the bag region than the median bag pixel."""
    dist = cv2.distanceTransform(S.bag_mask(bag), cv2.DIST_L2, 5)
    cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
    inside = dist[dist > 0]
    return bool(len(inside) and dist[cy, cx] >= np.median(inside))


def parse_sets(specs: list[str]) -> dict[str, dict]:
    """label=folder -> {"dir": path, "calibration": exponents or None (from the set's calibration.yaml)}."""
    sets = {}
    for s in specs:
        label, _, folder = s.partition("=")
        d = ROOT / "data" / "synth" / (folder or label)
        cal = d / "calibration.yaml"
        sets[label] = {"dir": d, "calibration": S.load_calibration(cal) if cal.exists() else None}
    return sets


def per_sample(sets: dict[str, dict], limit: int | None = None) -> pd.DataFrame:
    """One row per (pairing, set) with the bin variables and all measures."""
    items = {i.instance_id: i for i in S.load_items()}
    pairs = S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")[:limit]
    grey = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float64)  # noqa: E731
    rows = []
    for k, p in enumerate(pairs):
        bag, item, alpha, box = S.place(p, items)
        H, W = bag.shape[:2]
        x0, y0, x1, y1 = box
        sl = (slice(max(y0 - 16, 0), min(y1 + 16, H)), slice(max(x0 - 16, 0), min(x1 + 16, W)))
        m = alpha >= 0.5
        base = {"sample_id": p["sample_id"], "cls": p["cls"], "overlap_density": S.overlap_density(bag, alpha),
                "long_side": max(x1 - x0, y1 - y0), "inner": inner_half(bag, box)}
        bag_g = grey(bag[sl])
        src = {None: grey(item[sl])}
        for label, s in sets.items():
            cal = s["calibration"]
            key = None if cal is None else repr(cal)
            if key not in src:  # the item this set was given
                src[key] = grey(S.calibrate_item(item, cal[p["cls"]])[sl])
            img = cv2.imread(str(s["dir"] / "images" / f"{p['sample_id']}.png"))
            assert img is not None and img.shape == bag.shape, f"{label}: {p['sample_id']} missing or wrong size"
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[m].astype(np.float32)
            f = grey(img[sl])
            rows.append({**base, "set": label, "QABF": qabf(src[key], bag_g, f), "EI": edge_intensity(f),
                         "S": hsv[:, 1].mean(), "V": hsv[:, 2].mean(), "bright": (hsv[:, 2] > 200).mean(),
                         "dark": (hsv[:, 2] < 40).mean(), "HF": hf_energy(img, m)})
        if (k + 1) % 500 == 0:
            print(f"{k + 1}/{len(pairs)}", flush=True)
    return pd.DataFrame(rows)


def add_bins(df: pd.DataFrame) -> pd.DataFrame:
    """Tercile labels for overlap density and long side (limits over all samples), and the location label."""
    one = df.drop_duplicates("sample_id")
    for col, name in [("overlap_density", "overlap"), ("long_side", "size")]:
        lo, hi = one[col].quantile([1 / 3, 2 / 3])
        lab = [f"{name} low (<= {lo:.3g})", f"{name} mid", f"{name} high (> {hi:.3g})"]
        df[f"{name}_bin"] = np.select([df[col] <= lo, df[col] <= hi], lab[:2], lab[2])
    df["location_bin"] = np.where(df.inner, "centre: inner half of bag", "centre: outer half of bag")
    df["class_bin"] = "class " + df.cls
    return df


def binned(df: pd.DataFrame) -> pd.DataFrame:
    """Mean of every measure per bin and set (mean over images), plus the number of images."""
    frames = []
    for col in ["class_bin", "overlap_bin", "size_bin", "location_bin"]:
        g = df.groupby([col, "set"], sort=False)[MEASURES].mean()
        g["n"] = df.groupby([col, "set"], sort=False).size()
        g = g.reset_index().rename(columns={col: "bin"})
        g.insert(0, "dimension", col.replace("_bin", ""))
        frames.append(g)
    return pd.concat(frames, ignore_index=True)


def bin_order(df: pd.DataFrame) -> list[str]:
    out = [f"class {c}" for c in CLASSES]
    for name in ["overlap", "size"]:
        labs = df[f"{name}_bin"].unique()
        out += [next(x for x in labs if x.startswith(f"{name} {k}")) for k in ["low", "mid", "high"]]
    return out + ["centre: inner half of bag", "centre: outer half of bag"]


def plot_binned(b: pd.DataFrame, order: list[str], labels: list[str], path: Path) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(16, 8), sharex=True)
    x = np.arange(len(order))
    wdt = 0.8 / len(labels)
    for ax, measure, title in zip(axes, ["QABF", "HF"], ["Q^AB/F (edge preservation, higher is better)",
                                                          "high-frequency energy inside the item (grey levels)"]):
        for k, lab in enumerate(labels):
            t = b[b.set == lab].set_index("bin").reindex(order)
            ax.bar(x + k * wdt - 0.4 + wdt / 2, t[measure], wdt, label=lab)
        ax.set_title(title)
        ax.grid(axis="y", alpha=0.3)
    axes[0].legend(ncol=len(labels), fontsize=8)
    axes[1].set_xticks(x, [o.replace(" (", "\n(") for o in order], fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def example_figure(df: pd.DataFrame, sets: dict[str, dict], order: list[str], path: Path, tile: int = 190) -> None:
    """One example per bin (the image with the median Q^AB/F of the first set in that bin): bag and every set."""
    items = {i.instance_id: i for i in S.load_items()}
    pairs = {p["sample_id"]: p for p in S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")}
    first = next(iter(sets))
    rows = []
    for name in order:
        col = next(c for c in ["class_bin", "overlap_bin", "size_bin", "location_bin"] if name in set(df[c]))
        t = df[(df[col] == name) & (df.set == first)].sort_values("QABF")
        sid = t.iloc[len(t) // 2].sample_id
        bag, _, _, box = S.place(pairs[sid], items)
        x0, y0, x1, y1 = box
        side = max(x1 - x0, y1 - y0) + 40
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        H, W = bag.shape[:2]
        sl = (slice(max(cy - side // 2, 0), min(cy + side // 2, H)), slice(max(cx - side // 2, 0), min(cx + side // 2, W)))
        tiles = []
        for im in [bag] + [cv2.imread(str(s["dir"] / "images" / f"{sid}.png")) for s in sets.values()]:
            c = im[sl]
            r = min(tile / c.shape[0], tile / c.shape[1])
            c = cv2.resize(c, None, fx=r, fy=r, interpolation=cv2.INTER_AREA if r < 1 else cv2.INTER_CUBIC)
            t_ = np.full((tile, tile, 3), 255, np.uint8)
            t_[:c.shape[0], :c.shape[1]] = c
            tiles.append(t_)
        lab = np.full((tile, 250, 3), 255, np.uint8)
        cv2.putText(lab, name.split(" (")[0][:30], (4, tile // 2 - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
        cv2.putText(lab, f"{sid} ({pairs[sid]['cls']})", (4, tile // 2 + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (90, 90, 90), 1)
        rows.append(np.hstack([lab] + tiles))
    head = np.full((30, rows[0].shape[1], 3), 255, np.uint8)
    for k, name in enumerate(["bag"] + list(sets)):
        cv2.putText(head, name, (250 + k * tile + 5, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1)
    cv2.imwrite(str(path), np.vstack([head] + rows), [cv2.IMWRITE_JPEG_QUALITY, 92])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sets", nargs="+", help="label=folder under data/synth")
    ap.add_argument("--limit", type=int, help="first N pairings only (quick test)")
    ap.add_argument("--tag", default="", help="suffix of the output files")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    sets = parse_sets(a.sets)
    df = add_bins(per_sample(sets, a.limit))
    df.round(4).to_csv(OUT / f"fusion_metrics_per_sample{a.tag}.csv", index=False)
    labels = list(sets)

    overall = df.groupby("set", sort=False)[MEASURES].mean().reindex(labels)
    by_cls = df.groupby(["cls", "set"], sort=False)[MEASURES].mean().reindex(
        pd.MultiIndex.from_product([CLASSES, labels], names=["cls", "set"]))
    pd.concat([overall.assign(cls="all").reset_index(), by_cls.reset_index()]).round(4).to_csv(
        OUT / f"fusion_metrics_by_set{a.tag}.csv", index=False)
    b = binned(df)
    b.round(4).to_csv(OUT / f"fusion_metrics_binned{a.tag}.csv", index=False)
    order = bin_order(df)
    fmt = ("", ".3f", ".2f", ".1f", ".1f", ".3f", ".3f", ".2f")
    lines = ["# Fusion metrics on the synthetic sets (crop around the item; mean over images)", "",
             f"{df.sample_id.nunique()} pairings. Q^AB/F: Xydeas-Petrovic edge preservation with the item canvas "
             "(raw, or calibrated for sets rendered with calibration) and the bag as sources. EI: edge intensity. "
             "S, V, bright, dark, HF: item-region statistics as in `check_synth_quality.py`.", "",
             "## All classes", "", overall.to_markdown(floatfmt=fmt), ""]
    for cls in CLASSES:
        lines += [f"## {cls}", "", by_cls.loc[cls].to_markdown(floatfmt=fmt), ""]
    lines += ["## By class, overlap, scale and location", ""]
    for measure in ["QABF", "HF", "bright", "V"]:
        t = b.pivot(index="bin", columns="set", values=measure).reindex(index=order, columns=labels)
        t.insert(0, "n", b[b.set == labels[0]].set_index("bin")["n"].reindex(order).astype(int).astype(str))
        lines += [f"**{measure}**", "", t.to_markdown(floatfmt=".3f"), ""]
    (OUT / f"fusion_metrics_binned{a.tag}.md").write_text("\n".join(lines), encoding="utf-8")
    (OUT / f"fusion_metrics_by_set{a.tag}.md").write_text("\n".join(lines[:lines.index("## By class, overlap, scale and location")]),
                                                          encoding="utf-8")
    plot_binned(b, order, labels, OUT / f"fusion_metrics_binned{a.tag}.png")
    example_figure(df, sets, order, OUT / f"fusion_metrics_bin_examples{a.tag}.jpg")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
