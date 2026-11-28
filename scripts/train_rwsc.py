"""Train RWSC-Fusion (or the concatenation ablation) on random lab-item / PIDray-bag triplets.

Usage (from the repo root):
    python scripts/train_rwsc.py --name rwsc_v3                       # experiment C3 generator (v3 settings)
    python scripts/train_rwsc.py --name concat_v3 --fusion concat     # experiment D3 generator (ablation)
    python scripts/train_rwsc.py --name rwsc --config configs/rwsc_v2.yaml   # how the v2 generator was trained
    python scripts/train_rwsc.py --name test --iterations 50          # quick check
    python scripts/train_rwsc.py --name t3L_x --iterations 6000 --lambda-bg 30       # a loss-variant test

Settings come from configs/rwsc.yaml; every loss option can be overridden on the command line (see
--help). An existing runs/rwsc/<name> is never replaced unless --overwrite is given.

Writes runs/rwsc/<name>/: config.yaml (the settings actually used), losses.csv, samples/iter_*.jpg
(rows: item as the network sees it, bag, multiplicative TIP of the two, network output),
weights/last.pt, timings.json, status.txt, and calibration.yaml when calibration is on.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xray_tip.paths import pick_device  # noqa: E402
from xray_tip.rwsc import (FusionNet, PatchDiscriminator, RealItemDataset, TripletDataset,  # noqa: E402
                           adversarial_losses, loss_options, losses, save_checkpoint, to_bgr)
from xray_tip.synthesis import background_pool, load_calibration  # noqa: E402


def sample_grid(i_f, i_b, m, fused, n: int = 6) -> np.ndarray:
    cols = []
    for k in range(min(n, i_f.shape[0])):
        mult = i_b[k] * i_f[k]
        cols.append(np.vstack([to_bgr(i_f[k]), to_bgr(i_b[k]), to_bgr(mult), to_bgr(fused[k])]))
    return np.hstack(cols)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--fusion", choices=["rwsc", "concat"])
    ap.add_argument("--iterations", type=int)
    ap.add_argument("--lambda-ll", type=float)
    ap.add_argument("--lambda-bg", type=float)
    ap.add_argument("--lambda-grad", type=float, help="weight of the log-gradient term (0 = off)")
    ap.add_argument("--grad-eps", type=float)
    ap.add_argument("--ll-eps", type=float, help="eps inside the luminance loss (1e-4 = v2)")
    ap.add_argument("--region-dilate", type=int, help="dilation (px) of the item mask for the region terms")
    ap.add_argument("--ll-windows", type=int, nargs="+", help="luminance-loss windows, e.g. 1 3 7")
    ap.add_argument("--csd", choices=["global", "masked", "pointwise"])
    ap.add_argument("--calibration", help="item exponents (configs/calibration.yaml); 'none' = raw items")
    ap.add_argument("--amp", choices=["true", "false"], help="bf16 autocast on or off")
    ap.add_argument("--no-edge-attention", action="store_true", help="ablation: EA module replaced by identity")
    ap.add_argument("--seed", type=int, help="generator seed (network initialisation and triplet sequence)")
    ap.add_argument("--lambda-adv", type=float, help="weight of the optional adversarial style term (0 = off)")
    ap.add_argument("--adv-start", type=int, help="iteration from which the generator gets the adversarial term")
    ap.add_argument("--overwrite", action="store_true", help="replace an existing run of the same name")
    ap.add_argument("--config", default=str(ROOT / "configs" / "rwsc.yaml"))
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    cli = {"fusion": a.fusion, "iterations": a.iterations, "lambda_ll": a.lambda_ll, "lambda_bg": a.lambda_bg,
           "lambda_grad": a.lambda_grad, "grad_eps": a.grad_eps, "ll_eps": a.ll_eps, "region_dilate": a.region_dilate,
           "ll_windows": a.ll_windows, "csd": a.csd, "calibration": a.calibration, "lambda_adv": a.lambda_adv,
           "adv_start": a.adv_start, "seed": a.seed,
           "amp": None if a.amp is None else a.amp == "true"}
    cfg.update({k: v for k, v in cli.items() if v is not None})  # command line overrides the config file
    if a.no_edge_attention:
        cfg["edge_attention"] = False
    if str(cfg.get("calibration")).lower() in ("none", "null", ""):
        cfg["calibration"] = None

    run = ROOT / "runs" / "rwsc" / a.name
    if run.exists():
        if not a.overwrite:  # never silently delete an earlier run (weights, samples, loss log)
            raise SystemExit(f"{run} exists: choose a new --name, or pass --overwrite to replace it")
        shutil.rmtree(run)
    (run / "samples").mkdir(parents=True)
    (run / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    (run / "status.txt").write_text("training\n")

    torch.manual_seed(cfg["seed"])
    dev = pick_device()  # cuda, else mps, else cpu
    amp = bool(cfg.get("amp", False)) and dev == "cuda"  # bf16 autocast is used on NVIDIA GPUs only
    model_args = {"fusion": cfg["fusion"], "c": cfg["channels"], "cmid": cfg["mid_channels"]}
    if not cfg.get("edge_attention", True):
        model_args["ea"] = False  # ablation: EA module replaced by identity
    net = FusionNet(**model_args).to(dev)
    n_params = sum(p.numel() for p in net.parameters())
    opt = torch.optim.Adam(net.parameters(), lr=cfg["lr"])
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, cfg["iterations"])
    real = ROOT / "data" / "pidray_yolo"
    calib = load_calibration(ROOT / cfg["calibration"]) if cfg.get("calibration") else None
    if calib is not None:
        shutil.copy2(ROOT / cfg["calibration"], run / "calibration.yaml")
    ds = TripletDataset(background_pool(real), cfg["crop"], cfg["iterations"] * cfg["batch"], cfg["seed"], calib)
    dl = torch.utils.data.DataLoader(ds, batch_size=cfg["batch"], shuffle=False, num_workers=cfg["workers"],
                                     persistent_workers=cfg["workers"] > 0, pin_memory=dev == "cuda", drop_last=True)
    opts = loss_options(cfg)
    print(f"{cfg['fusion']}: {n_params / 1e6:.2f}M parameters, {len(dl)} iterations, loss options {opts}, "
          f"calibration {cfg.get('calibration')}, amp {amp}, device {dev}", flush=True)

    # Optional adversarial style term (brief Phase 7; lambda_adv = 0 in the v3 settings, so nothing here runs).
    lam_adv, adv_start = float(cfg.get("lambda_adv", 0.0)), int(cfg.get("adv_start", 2000))
    disc = opt_d = real_iter = None
    if lam_adv > 0:
        disc = PatchDiscriminator(int(cfg.get("adv_channels", 48))).to(dev)
        opt_d = torch.optim.Adam(disc.parameters(), lr=cfg["lr"], betas=(0.5, 0.999))
        real_ds = RealItemDataset(cfg["crop"], cfg["iterations"] * cfg["batch"], cfg["seed"])
        real_iter = iter(torch.utils.data.DataLoader(real_ds, batch_size=cfg["batch"], shuffle=False, num_workers=2,
                                                     persistent_workers=True, pin_memory=dev == "cuda",
                                                     drop_last=True))
        print(f"adversarial term: lambda_adv {lam_adv} from iteration {adv_start}, {len(real_ds.files)} real images", flush=True)

    log = open(run / "losses.csv", "w", newline="")
    w = csv.writer(log)
    w.writerow(["iteration", "total", "ll", "csd", "recon", "bg", "grad", "adv_g", "adv_d", "lr", "seconds"])
    t0 = time.time()
    try:
        for it, (i_f, i_b, m) in enumerate(dl, start=1):
            i_f, i_b, m = i_f.to(dev, non_blocking=True), i_b.to(dev, non_blocking=True), m.to(dev, non_blocking=True)
            with torch.autocast("cuda" if dev == "cuda" else "cpu", dtype=torch.bfloat16, enabled=amp):
                fused, rec_f, rec_b = net(i_f, i_b, m)
            fused, rec_f, rec_b = fused.float(), rec_f.float(), rec_b.float()  # losses in fp32
            L = losses(i_f, i_b, fused, rec_f, rec_b, m=m, **opts)
            L["adv_g"] = L["adv_d"] = fused.new_zeros(())
            if disc is not None:
                real, m_real = (t.to(dev, non_blocking=True) for t in next(real_iter))
                l_d, _ = adversarial_losses(disc(real), disc(fused.detach()), m_real, m)  # discriminator step
                opt_d.zero_grad(set_to_none=True)
                l_d.backward()
                opt_d.step()
                L["adv_d"] = l_d.detach()
                if it > adv_start:  # the generator first learns the composite, then the style term is added
                    for p in disc.parameters():
                        p.requires_grad_(False)
                    _, L["adv_g"] = adversarial_losses(disc(real), disc(fused), m_real, m)
                    for p in disc.parameters():
                        p.requires_grad_(True)
                    L["total"] = L["total"] + lam_adv * L["adv_g"]
            if not torch.isfinite(L["total"]):
                raise RuntimeError(f"non-finite loss at iteration {it}: { {k: float(v) for k, v in L.items()} }")
            opt.zero_grad(set_to_none=True)
            L["total"].backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            sched.step()
            if it % 50 == 0 or it == 1:
                w.writerow([it] + [round(float(L[k].detach()), 5) for k in ["total", "ll", "csd", "recon", "bg", "grad", "adv_g", "adv_d"]]
                           + [sched.get_last_lr()[0], round(time.time() - t0, 1)])
                log.flush()
            if it % cfg["sample_every"] == 0 or it == len(dl):
                cv2.imwrite(str(run / "samples" / f"iter_{it:06d}.jpg"), sample_grid(i_f, i_b, m, fused.detach()))
                save_checkpoint(run / "weights" / "last.pt", net, model_args, it, calib)
                v = {k: float(x.detach()) for k, x in L.items()}
                print(f"it {it}/{len(dl)}  loss {v['total']:.4f} (ll {v['ll']:.4f}, csd {v['csd']:.4f}, "
                      f"recon {v['recon']:.4f}, grad {v['grad']:.4f}, bg {v['bg']:.4f})  {time.time() - t0:.0f}s",
                      flush=True)
    except BaseException:
        (run / "status.txt").write_text("failed\n")
        raise
    log.close()
    (run / "timings.json").write_text(json.dumps({"seconds": round(time.time() - t0, 1), "iterations": len(dl),
                                                  "parameters": n_params}, indent=2))
    (run / "status.txt").write_text("done\n")
    print("done", run, flush=True)


if __name__ == "__main__":
    main()
