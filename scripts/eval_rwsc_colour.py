"""Colour and texture check of trained fusion networks on 48 random triplets (dataset seed 999): new
combinations from the same item and background pools as training (train split only).

Each checkpoint is checked on the items it was trained on: raw items for the v1/v2 networks, calibrated
items (D-021) for networks trained with calibration (the exponents are stored in the checkpoint). The
reference is the multiplicative composite of that item and the bag, I_f' * I_b.

Per checkpoint (grey levels 0-255 unless noted):
    outMAE          mean absolute difference to the bag more than 3 px outside the item   (gate G4: <= 3)
    inMAE           mean absolute difference to the reference composite inside the item
    R, G, B         per-channel mean inside the item relative to the reference            (gate G5: 0.93-1.07)
    HF              high-frequency energy inside the item (as in check_synth_quality.py); HF_ref = reference
    bright          share of item pixels with V > 200; bright_ref = reference
    ll, csd         the paper's L_LL (7x7) and global L_CSD values
The rows named "reference ..." are the composite itself.

Usage (from the repo root):
    python scripts/eval_rwsc_colour.py runs/rwsc/rwsc/weights/last.pt [more checkpoints ...] [--csv out.csv]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from xray_tip.rwsc import FusionNet, TripletDataset, losses, to_bgr  # noqa: E402
from xray_tip.paths import pick_device  # noqa: E402
from xray_tip.quality import hf_energy  # noqa: E402
from xray_tip.synthesis import background_pool  # noqa: E402

DEV = pick_device()


def triplets(calibration: dict | None, n: int = 48, seed: int = 999):
    """The first `n` triplets of the check dataset as stacked tensors (item, bag, mask) on the GPU."""
    ds = TripletDataset(background_pool(ROOT / "data" / "pidray_yolo"), 256, 10 ** 6, seed, calibration)
    return [torch.stack(x).to(DEV) for x in zip(*[ds[i] for i in range(n)])]


def fuse(weights: str, f, bg, m, chunk: int = 8):
    """Raw network output for all triplets (fp32, in chunks so it fits beside another GPU job)."""
    ck = torch.load(weights, map_location=DEV, weights_only=False)
    net = FusionNet(**ck["model_args"]).to(DEV).eval()
    net.load_state_dict(ck["state_dict"])
    with torch.no_grad():
        return torch.cat([net(f[k:k + chunk], bg[k:k + chunk], m[k:k + chunk])[0] for k in range(0, len(f), chunk)])


def measures(name: str, y, f, bg, m) -> dict:
    """All check values of a fused batch `y` against the bag and the reference composite f * bg."""
    mult = f * bg
    mi = m.expand_as(f) > 0.5
    out = (1 - F.max_pool2d(m, 7, 1, 3)).expand_as(f) > 0.5
    L = losses(f, bg, y, f, bg)
    ratio = [float(y[:, c][mi[:, c]].mean() / mult[:, c][mi[:, c]].mean()) for c in range(3)]
    masks = (m[:, 0] > 0.5).cpu().numpy()
    hf = lambda t: float(np.nanmean([hf_energy(to_bgr(t[k]), masks[k]) for k in range(len(t))]))  # noqa: E731
    bright = lambda t: float((t.max(1)[0][m[:, 0] > 0.5] * 255 > 200).float().mean())  # noqa: E731
    out_mae = float((y - bg).abs()[out].mean()) * 255
    return {"name": name, "outMAE": out_mae, "inMAE": float((y - mult).abs()[mi].mean()) * 255,
            "R": ratio[0], "G": ratio[1], "B": ratio[2], "HF": hf(y), "HF_ref": hf(mult), "bright": bright(y),
            "bright_ref": bright(mult), "ll": float(L["ll"]), "csd": float(L["csd"]),
            "G4": out_mae <= 3.0, "G5": all(0.93 <= r <= 1.07 for r in ratio)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("weights", nargs="+")
    ap.add_argument("--csv", help="also save the table here")
    a = ap.parse_args()
    rows, cache = [], {}
    for w in a.weights:
        calib = torch.load(w, map_location=DEV, weights_only=False).get("calibration")
        key = repr(calib)
        if key not in cache:  # one set of triplets per item version (raw / calibrated)
            cache[key] = triplets(calib)
            f, bg, m = cache[key]
            rows.append(measures("reference (calibrated items)" if calib else "reference (raw items)", f * bg, f, bg, m))
        f, bg, m = cache[key]
        rows.append(measures(Path(w).parts[-3], fuse(w, f, bg, m), f, bg, m))
    df = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print(df.round({"outMAE": 2, "inMAE": 2, "R": 3, "G": 3, "B": 3, "HF": 2, "HF_ref": 2, "bright": 3,
                    "bright_ref": 3, "ll": 3, "csd": 3}).to_string(index=False))
    if a.csv:
        Path(a.csv).parent.mkdir(parents=True, exist_ok=True)
        df.round(4).to_csv(a.csv, index=False)


if __name__ == "__main__":
    main()
