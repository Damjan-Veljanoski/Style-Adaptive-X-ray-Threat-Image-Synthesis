"""One table of all fusion-loss test runs (D-020): settings, colour check and gates per variant.

Collects, for every runs/rwsc/<name> whose results are in runs/analysis/t3/ (written by
eval_rwsc_colour.py --csv and check_synth_quality.py --out-dir runs/analysis/t3 --tag <name>):
    settings   iterations and the loss options that differ from the v2 defaults (from config.yaml)
    colour     outMAE (G4), R/G/B ratios (G5), high-frequency energy and bright share against the reference
    items      per class: saturation, value, bright share, high-frequency energy, and gates G1-G3
Gates are evaluated on train-split images only; no detector or test result is involved.

Usage (from the repo root):
    python scripts/summarise_loss_tests.py [name ...]      # default: every variant found
Writes runs/analysis/loss_tests.csv and loss_tests.md.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
T3 = ROOT / "runs" / "analysis" / "t3"
OUT = ROOT / "runs" / "analysis"
CLASSES = ["knife", "wrench", "scissors"]
DEFAULTS = {"lambda_ll": 30.0, "lambda_bg": 0.0, "ll_windows": [7], "ll_eps": 1e-4, "lambda_grad": 0.0,
            "grad_eps": 0.02, "region_dilate": 7, "csd": "global", "amp": True, "fusion": "rwsc",
            "edge_attention": True}


def settings(name: str) -> str:
    """Loss options of a run that differ from the v2 defaults, as short text."""
    cfg = yaml.safe_load((ROOT / "runs" / "rwsc" / name / "config.yaml").read_text())
    diff = [f"{k}={cfg[k]}" for k, v in DEFAULTS.items() if k in cfg and cfg[k] != v]
    return ", ".join(diff) or "v2 losses"


def variant_row(name: str) -> dict:
    """All numbers of one variant in one row."""
    cfg = yaml.safe_load((ROOT / "runs" / "rwsc" / name / "config.yaml").read_text())
    col = pd.read_csv(T3 / f"colour_{name}.csv")
    c = col[col.name == name].iloc[0]
    q = pd.read_csv(T3 / f"synth_quality_{name}.csv").set_index(["cls", "set"])
    g = pd.read_csv(T3 / f"synth_quality_gates_{name}.csv").set_index(["cls", "set"])
    row = {"run": name, "iterations": cfg["iterations"], "settings": settings(name),
           "outMAE": c.outMAE, "G4": bool(c.G4), "R": c.R, "G": c.G, "B": c.B, "G5": bool(c.G5),
           "HF/ref": c.HF / c.HF_ref, "bright-ref": c.bright - c.bright_ref}
    for cls in CLASSES:
        s, ref = q.loc[(cls, name)], q.loc[(cls, "multiplicative_cal")]
        gg = g.loc[(cls, name)]
        row.update({f"{cls} S": s.S, f"{cls} V": s.V, f"{cls} bright": s.bright, f"{cls} HF": s.HF,
                    f"{cls} dS": s.S - ref.S, f"{cls} dV": s.V - ref.V,
                    f"{cls} G1": bool(gg.G1_HF), f"{cls} G2": bool(gg.G2_bright),
                    f"{cls} G3a": bool(gg.G3_near_reference), f"{cls} G3b": bool(gg.G3_not_further_from_real)})
    row["G1 all"] = all(row[f"{c_} G1"] for c_ in CLASSES)
    row["G2 all"] = all(row[f"{c_} G2"] for c_ in CLASSES)
    row["G3a all"] = all(row[f"{c_} G3a"] for c_ in CLASSES)
    return row


def main(names: list[str]) -> None:
    names = names or sorted((p.stem.replace("colour_", "") for p in T3.glob("colour_*.csv")),
                            key=lambda n: (ROOT / "runs" / "rwsc" / n / "config.yaml").stat().st_mtime)
    df = pd.DataFrame([variant_row(n) for n in names])
    df.round(4).to_csv(OUT / "loss_tests.csv", index=False)
    yn = lambda v: "pass" if v else "FAIL"  # noqa: E731
    main_t = pd.DataFrame({"run": df.run, "it.": df.iterations, "settings (vs v2)": df.settings,
                           "outMAE": df.outMAE.map("{:.2f}".format), "G4": df.G4.map(yn),
                           "R / G / B": [f"{r:.2f} / {g:.2f} / {b:.2f}" for r, g, b in zip(df.R, df.G, df.B)],
                           "G5": df.G5.map(yn), "HF / ref": df["HF/ref"].map("{:.2f}".format),
                           "G1": df["G1 all"].map(yn), "G2": df["G2 all"].map(yn), "G3 near ref.": df["G3a all"].map(yn)})
    per = pd.DataFrame({"run": df.run, **{f"{c} S / V (Δ to ref.)": [
        f"{s:.0f} / {v:.0f} ({ds:+.0f} / {dv:+.0f})" for s, v, ds, dv in zip(df[f"{c} S"], df[f"{c} V"], df[f"{c} dS"], df[f"{c} dV"])]
        for c in CLASSES}, **{f"{c} bright": df[f"{c} bright"].map("{:.3f}".format) for c in CLASSES},
        **{f"{c} HF": df[f"{c} HF"].map("{:.1f}".format) for c in CLASSES}})
    g3b = pd.DataFrame({"run": df.run, **{f"{c} G3 not further from real than B": df[f"{c} G3b"].map(yn) for c in CLASSES}})
    lines = ["# Fusion-loss tests on calibrated items (train-split image gates only)", "",
             "Settings are the differences from the v2 losses (λ_LL 30, one 7×7 luminance window, ε 10⁻⁴, global L_CSD, "
             "no log-gradient or background term). Colour check on 48 random triplets; item statistics on 360 "
             "pairings rendered on the fly. Reference = calibrated multiplicative composite.", "",
             "## Colour check and gates", "", main_t.to_markdown(index=False), "",
             "## Item statistics per class", "", per.to_markdown(index=False), "",
             "## Gate G3, second condition (unattainable for wrench and nearly so for scissors, L-018)", "",
             g3b.to_markdown(index=False), ""]
    (OUT / "loss_tests.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
