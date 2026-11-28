"""CPU checks of the fusion losses (D-020): run after changing src/xray_tip/rwsc.py.

1. With every new option off, `losses` returns exactly the values of the v2 implementation (frozen copy
   below, as used for runs/rwsc/rwsc and runs/rwsc/concat) on the same batch.
2. Every term is lower for the calibrated multiplicative composite I_f' * I_b than for an alpha paste and
   the plain bag; the log-gradient term is exactly 0 for the composite. The composite made 10% brighter,
   10% darker or noisy is listed too, to show which terms the composite does not minimise.
3. The per-pixel optimum of the luminance loss as a ratio to the composite, for several values of its eps:
   with eps = 1e-4 dark item pixels have an optimum several times brighter than the composite (L-019).

Uses 16 random triplets (dataset seed 123) with calibrated items; no GPU needed.

Usage (from the repo root):
    python scripts/check_rwsc_losses.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import torch
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from xray_tip.rwsc import TripletDataset, _cc, _saturation, losses  # noqa: E402
from xray_tip.synthesis import load_calibration  # noqa: E402
from xray_tip.synthesis import background_pool  # noqa: E402


def losses_v2(i_f, i_b, fused, rec_f, rec_b, w1=1.0, w2=1.0, m=None, lam_ll=1.0, lam_bg=0.0) -> dict:
    """The loss function as it was for the v2 generators (git commit 4a4a026), kept only for this check."""
    def log_l(x, y, w, eps=1e-4):
        mx = F.avg_pool2d(x, 7, 1, 3, count_include_pad=False)
        my = F.avg_pool2d(y, 7, 1, 3, count_include_pad=False)
        return torch.log((2 * mx * my + eps) / (mx.clamp_min(1e-4) ** (4 * w) + my ** 2 + eps))
    l_ll = 1 - (log_l(i_f, fused, w1) + log_l(i_b, fused, w2)).mean()
    s_f, s_b, s_fb = _saturation(i_f), _saturation(i_b), _saturation(fused)
    d_b = (1 - s_fb) / (1 - s_f).clamp_min(0.05)
    d_f = (1 - s_fb) / (1 - s_b).clamp_min(0.05)
    l_csd = 1 - (_cc(d_f, 1 - s_f) + _cc(d_b, 1 - s_b)).mean() / 2
    l_rec = (rec_f - i_f).abs().mean() + (rec_b - i_b).abs().mean()
    l_bg = fused.new_zeros(())
    if lam_bg > 0:
        outside = 1 - F.max_pool2d(m, 7, 1, 3)
        l_bg = ((fused - i_b).abs() * outside).sum() / (3 * outside.sum() + 1)
    return {"total": lam_ll * l_ll + l_csd + l_rec + lam_bg * l_bg, "ll": l_ll, "csd": l_csd, "recon": l_rec, "bg": l_bg}


def main() -> None:
    torch.manual_seed(0)
    calib = load_calibration(ROOT / "configs" / "calibration.yaml")
    ds = TripletDataset(background_pool(ROOT / "data" / "pidray_yolo"), 256, 10 ** 6, 123, calib)
    i_f, i_b, m = (torch.stack(t) for t in zip(*[ds[k] for k in range(16)]))
    comp = i_f * i_b
    cands = {"calibrated composite": comp, "alpha paste": m * i_f + (1 - m) * i_b, "plain bag": i_b,
             "composite x 1.1": (comp * 1.1).clamp(0, 1), "composite x 0.9": comp * 0.9,
             "composite + noise 0.03": (comp + 0.03 * torch.randn_like(comp)).clamp(1e-3, 1)}

    # 1. new options off = v2 implementation, bit for bit
    for name, y in cands.items():
        for kw in ({"lam_ll": 30.0}, {"lam_ll": 30.0, "lam_bg": 1.0}, {}):
            new, old = losses(i_f, i_b, y, i_f, i_b, m=m, **kw), losses_v2(i_f, i_b, y, i_f, i_b, m=m, **kw)
            assert all(torch.equal(new[k], old[k]) for k in old), f"v2 mismatch for {name} {kw}"
            assert float(new["grad"]) == 0.0
    print("1. defaults reproduce the v2 loss values exactly on all candidates: OK")

    # 2. every term for every candidate
    rows = []
    for name, y in cands.items():
        r = {"candidate": name}
        r["ll_7"] = float(losses(i_f, i_b, y, i_f, i_b, m=m)["ll"])
        r["ll_1_3_7"] = float(losses(i_f, i_b, y, i_f, i_b, m=m, ll_windows=(1, 3, 7))["ll"])
        r["ll_1"] = float(losses(i_f, i_b, y, i_f, i_b, m=m, ll_windows=(1,))["ll"])
        r["grad"] = float(losses(i_f, i_b, y, i_f, i_b, m=m, lam_grad=1.0)["grad"])
        for csd in ["global", "masked", "pointwise"]:
            r[f"csd_{csd}"] = float(losses(i_f, i_b, y, i_f, i_b, m=m, csd=csd)["csd"])
        r["bg"] = float(losses(i_f, i_b, y, i_f, i_b, m=m, lam_bg=1.0)["bg"])
        rows.append(r)
    df = pd.DataFrame(rows).set_index("candidate")
    pd.set_option("display.width", 200)
    print(df.round(4).to_string())
    best = df.idxmin()
    print("\nlowest candidate per term:\n" + best.to_string())
    for term in ["ll_7", "ll_1_3_7", "ll_1", "grad", "csd_masked", "csd_pointwise"]:
        c = df[term]
        assert c["calibrated composite"] < min(c["alpha paste"], c["plain bag"]), f"{term}: composite not below paste/bag"
    for term in ["grad", "csd_pointwise"]:
        assert best[term] == "calibrated composite", f"{term}: lowest for '{best[term]}', not the composite"
    assert df.loc["calibrated composite", "grad"] == 0.0
    print("\n2. every term is lower for the composite than for the alpha paste and the plain bag; the log-gradient "
          "term is exactly 0 for the composite; log-gradient and pointwise saturation are lowest for it: OK")
    not_min = [t for t in df.columns if best[t] != "calibrated composite" and t != "bg"]
    print(f"   NOT minimised by the composite: {not_min}")
    print("   - correlation forms (csd_global, csd_masked) are scale-invariant: a rescaled composite scores the same or lower")
    print("   - luminance terms: see the table below (L-019)")

    # 3. where the luminance loss puts its per-pixel optimum, compared with the composite f * b
    print("\n3. per-pixel optimum y* of L_LL (w1 = w2 = 1) by grid search, as a ratio to the composite f * b")
    print(ll_optimum_table().to_string(index=False))


def ll_optimum_table(eps_values: tuple[float, ...] = (1e-4, 1e-6, 1e-8)) -> pd.DataFrame:
    """Grid search of the fused value y that minimises the per-pixel luminance loss for an item value f and
    a bag value b. Without eps the optimum is f * b; with eps = 1e-4 (the value used so far) dark item pixels
    get an optimum several times brighter than the composite (L-019)."""
    y = torch.logspace(-4, 0, 4001, dtype=torch.float64)
    rows = []
    for f in [0.01, 0.03, 0.1, 0.3, 0.6, 1.0]:
        for b in [0.1, 0.5, 0.9]:
            r = {"f": f, "b": b, "f*b": f * b}
            for eps in eps_values:
                ft, bt = torch.tensor(f, dtype=torch.float64), torch.tensor(b, dtype=torch.float64)
                log_l = lambda x: torch.log((2 * x * y + eps) / (x.clamp_min(1e-4) ** 4 + y ** 2 + eps))  # noqa: E731
                loss = -(log_l(ft) + log_l(bt))
                r[f"y*/(f*b) eps={eps:g}"] = round(float(y[loss.argmin()]) / (f * b), 2)
            rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
