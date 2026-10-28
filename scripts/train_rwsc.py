"""Train RWSC-Fusion (or the concatenation ablation) on random lab-item / PIDray-bag triplets.

Usage (from the repo root):
    python scripts/train_rwsc.py --name rwsc                    # experiment C generator
    python scripts/train_rwsc.py --name concat --fusion concat  # experiment D generator (ablation)
    python scripts/train_rwsc.py --name test --iterations 50    # quick check

Writes runs/rwsc/<name>/: config.yaml, losses.csv, samples/iter_*.jpg (rows: item, bag,
multiplicative TIP, network output), weights/last.pt, timings.json, status.txt.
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
sys.path.insert(0, str(ROOT / "scripts"))
from xray_tip.rwsc import FusionNet, TripletDataset, losses, save_checkpoint, to_bgr  # noqa: E402
from make_synthetic import background_pool  # noqa: E402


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
    ap.add_argument("--config", default=str(ROOT / "configs" / "rwsc.yaml"))
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    if a.fusion:
        cfg["fusion"] = a.fusion
    if a.iterations:
        cfg["iterations"] = a.iterations
    if a.lambda_ll is not None:
        cfg["lambda_ll"] = a.lambda_ll
    if a.lambda_bg is not None:
        cfg["lambda_bg"] = a.lambda_bg

    run = ROOT / "runs" / "rwsc" / a.name
    if run.exists():
        shutil.rmtree(run)
    (run / "samples").mkdir(parents=True)
    (run / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    (run / "status.txt").write_text("training\n")

    torch.manual_seed(cfg["seed"])
    dev = "cuda"
    model_args = {"fusion": cfg["fusion"], "c": cfg["channels"], "cmid": cfg["mid_channels"]}
    net = FusionNet(**model_args).to(dev)
    n_params = sum(p.numel() for p in net.parameters())
    opt = torch.optim.Adam(net.parameters(), lr=cfg["lr"])
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, cfg["iterations"])
    real = ROOT / "data" / "pidray_yolo"
    ds = TripletDataset(background_pool(real), cfg["crop"], cfg["iterations"] * cfg["batch"], cfg["seed"])
    dl = torch.utils.data.DataLoader(ds, batch_size=cfg["batch"], shuffle=False, num_workers=cfg["workers"],
                                     persistent_workers=cfg["workers"] > 0, pin_memory=True, drop_last=True)
    print(f"{cfg['fusion']}: {n_params / 1e6:.2f}M parameters, {len(dl)} iterations", flush=True)

    log = open(run / "losses.csv", "w", newline="")
    w = csv.writer(log)
    w.writerow(["iteration", "total", "ll", "csd", "recon", "bg", "lr", "seconds"])
    t0 = time.time()
    try:
        for it, (i_f, i_b, m) in enumerate(dl, start=1):
            i_f, i_b, m = i_f.to(dev, non_blocking=True), i_b.to(dev, non_blocking=True), m.to(dev, non_blocking=True)
            with torch.autocast("cuda", dtype=torch.bfloat16, enabled=cfg.get("amp", False)):
                fused, rec_f, rec_b = net(i_f, i_b, m)
            fused, rec_f, rec_b = fused.float(), rec_f.float(), rec_b.float()  # losses in fp32
            L = losses(i_f, i_b, fused, rec_f, rec_b, cfg["w1"], cfg["w2"], m,
                       cfg.get("lambda_ll", 1.0), cfg.get("lambda_bg", 0.0))
            opt.zero_grad(set_to_none=True)
            L["total"].backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            sched.step()
            if it % 50 == 0 or it == 1:
                w.writerow([it] + [round(float(L[k].detach()), 5) for k in ["total", "ll", "csd", "recon", "bg"]]
                           + [sched.get_last_lr()[0], round(time.time() - t0, 1)])
                log.flush()
            if it % cfg["sample_every"] == 0 or it == len(dl):
                cv2.imwrite(str(run / "samples" / f"iter_{it:06d}.jpg"), sample_grid(i_f, i_b, m, fused.detach()))
                save_checkpoint(run / "weights" / "last.pt", net, model_args, it)
                print(f"it {it}/{len(dl)}  loss {float(L['total']):.4f} (ll {float(L['ll']):.4f}, "
                      f"csd {float(L['csd']):.4f}, recon {float(L['recon']):.4f})  {time.time() - t0:.0f}s", flush=True)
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
