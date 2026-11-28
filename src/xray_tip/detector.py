"""Shared detector training/evaluation for experiments A-D (identical settings, D-006).

Every run directory (runs/detect/<name>/) ends up with:
    Ultralytics outputs   args.yaml, results.csv, results.png, curves, confusion matrices,
                          train/val batch previews, weights/best.pt + last.pt
    snapshot/             detector.yaml, data.yaml, split_info.json, env.json, pip_freeze.txt, git.txt
    logs/                 train_log.txt / eval_log.txt (all Ultralytics + warning messages),
                          gpu_train.csv / gpu_eval.csv (nvidia-smi samples), timings.json,
                          error_*.txt (traceback if a stage crashed)
    plots/                training_curves.png, gpu_train.png, labels_check.png (from the notebook)
    eval/<split>/         per-test-set plots, predictions.json (COCO format)
    eval/errors_<split>.jpg + .csv   biggest misses / false alarms on sampled test images
    test_metrics.csv/json, summary.md
"""
from __future__ import annotations

import contextlib
import json
import logging
import platform
import random
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

import yaml

from xray_tip.paths import yolo_device

ROOT = Path(__file__).resolve().parents[2]
TEST_SETS = ["test_easy", "test_hard", "test_hidden"]
SPLITS = ["val"] + TEST_SETS


# ----------------------------------------------------------------------------- config / environment

def load_config(path: str | Path = ROOT / "configs" / "detector.yaml") -> dict:
    return yaml.safe_load(Path(path).read_text())


def check_cuda() -> dict:
    """Fail loudly if training would silently fall back to the CPU."""
    import torch

    assert torch.cuda.is_available(), (
        "CUDA is not available. Run inside the project environment (`uv sync`, then `uv run ...` or the .venv kernel) and check that torch is the +cu128 build "
        f"(found torch {torch.__version__}).")
    x = torch.randn(1024, 1024, device="cuda")
    assert torch.isfinite(x @ x).all(), "GPU matmul produced invalid values"
    return {"torch": torch.__version__, "cuda": torch.version.cuda, "device": torch.cuda.get_device_name(0),
            "capability": ".".join(map(str, torch.cuda.get_device_capability(0))),
            "memory_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1),
            "arch_list": torch.cuda.get_arch_list()}


def new_run_dir(name: str, project: str | Path = ROOT / "runs" / "detect", overwrite: bool = False) -> Path:
    """Pick the run directory up front (name, name2, name3, ...) so logs can be written during training."""
    project = Path(project)
    run_dir = project / name
    if overwrite and run_dir.exists():
        shutil.rmtree(run_dir)
    k = 2
    while run_dir.exists():
        run_dir, k = project / f"{name}{k}", k + 1
    run_dir.mkdir(parents=True)
    return run_dir


def snapshot(run_dir: Path, cfg_path: Path, data_dir: Path, overrides: dict | None = None) -> dict:
    """Save settings, data split info, package versions, GPU and git state next to the results.
    `overrides` (e.g. {"seed": 1} for a repeated seed, notebook 07, D-023) are settings that differ from the
    config file for this run; they are saved as snapshot/overrides.json and shown in summary.md."""
    snap = run_dir / "snapshot"
    snap.mkdir(exist_ok=True)
    shutil.copy2(cfg_path, snap / "detector.yaml")
    if overrides:
        (snap / "overrides.json").write_text(json.dumps(overrides, indent=2))
    for f in ["data.yaml", "split_info.json"]:
        if (data_dir / f).exists():
            shutil.copy2(data_dir / f, snap / f)

    import albumentations
    import cv2
    import torch
    import ultralytics

    env = {"time": datetime.now().isoformat(timespec="seconds"), "python": sys.version.split()[0],
           "platform": platform.platform(), "executable": sys.executable, "ultralytics": ultralytics.__version__,
           "albumentations": albumentations.__version__, "opencv": cv2.__version__}
    with contextlib.suppress(Exception):
        env.update(check_cuda())
    env["torch"] = torch.__version__
    (snap / "env.json").write_text(json.dumps(env, indent=2))

    def _run(cmd):
        try:
            return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=120).stdout
        except Exception as e:  # noqa: BLE001
            return f"failed: {e}"
    (snap / "pip_freeze.txt").write_text(_run([sys.executable, "-m", "pip", "freeze"]))
    (snap / "git.txt").write_text("commit: " + _run(["git", "rev-parse", "HEAD"]) +
                                  "status (uncommitted changes at run time):\n" + _run(["git", "status", "--short"]))
    return env


# ----------------------------------------------------------------------------- logging helpers

class _GpuSampler:
    """Samples nvidia-smi every `interval` s into a CSV while active."""

    FIELDS = "timestamp,utilization.gpu,utilization.memory,memory.used,memory.total,temperature.gpu,power.draw"

    def __init__(self, csv_path: Path, interval: int = 5):
        self.csv_path, self.interval, self.proc, self.fh = csv_path, interval, None, None

    def __enter__(self):
        exe = shutil.which("nvidia-smi")
        if exe:
            self.fh = open(self.csv_path, "w")
            self.proc = subprocess.Popen([exe, f"--query-gpu={self.FIELDS}", "--format=csv,nounits",
                                          "-l", str(self.interval)], stdout=self.fh, stderr=subprocess.DEVNULL)
        return self

    def __exit__(self, *exc):
        if self.proc:
            self.proc.terminate()
            with contextlib.suppress(Exception):
                self.proc.wait(timeout=10)
            self.fh.close()


@contextlib.contextmanager
def recorded(run_dir: Path, stage: str):
    """Log a stage (train/eval): Ultralytics + warnings to logs/<stage>_log.txt, GPU samples to
    logs/gpu_<stage>.csv, wall time to logs/timings.json, and a traceback to logs/error_<stage>.txt."""
    logs = run_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(logs / f"{stage}_log.txt", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    loggers = [logging.getLogger("ultralytics"), logging.getLogger("py.warnings")]
    logging.captureWarnings(True)
    for lg in loggers:
        lg.addHandler(handler)
        lg.setLevel(min(lg.level or logging.INFO, logging.INFO))
    t0, status = time.time(), "ok"
    try:
        with _GpuSampler(logs / f"gpu_{stage}.csv"):
            yield
    except BaseException:
        status = "failed"
        (logs / f"error_{stage}.txt").write_text(traceback.format_exc())
        raise
    finally:
        for lg in loggers:
            lg.removeHandler(handler)
        handler.close()
        tpath = logs / "timings.json"
        timings = json.loads(tpath.read_text()) if tpath.exists() else {}
        timings[stage] = {"seconds": round(time.time() - t0, 1), "status": status,
                          "finished": datetime.now().isoformat(timespec="seconds")}
        tpath.write_text(json.dumps(timings, indent=2))


# ----------------------------------------------------------------------------- train / evaluate

def jpeg_augmentations(cfg: dict) -> list:
    import albumentations as A

    j = cfg["jpeg_aug"]
    return [A.ImageCompression(quality_range=(j["quality_min"], j["quality_max"]), p=j["p"])]


def train(cfg: dict, data_yaml: str | Path, run_dir: Path, **overrides) -> Path:
    """Train with the shared settings into `run_dir` (from new_run_dir).
    `overrides` is only for smoke tests (e.g. epochs=1, fraction=0.05) and for `device` on a machine
    without an NVIDIA GPU (default: the first GPU, else "mps", else "cpu")."""
    from ultralytics import YOLO

    args = dict(data=str(data_yaml), imgsz=cfg["imgsz"], epochs=cfg["epochs"], batch=cfg["batch"],
                seed=cfg["seed"], deterministic=cfg["deterministic"], workers=cfg["workers"],
                patience=cfg["patience"], cache=cfg["cache"], hsv_h=cfg["hsv_h"], hsv_s=cfg["hsv_s"],
                hsv_v=cfg["hsv_v"], device=yolo_device(), project=str(run_dir.parent), name=run_dir.name, exist_ok=True,
                augmentations=jpeg_augmentations(cfg), plots=True)
    args.update(overrides)
    with recorded(run_dir, "train"):
        model = YOLO(cfg["model"])
        model.train(**args)
    plot_training_curves(run_dir)
    plot_gpu(run_dir / "logs" / "gpu_train.csv", run_dir / "plots" / "gpu_train.png")
    return Path(model.trainer.save_dir)


def evaluate(run_dir: Path, data_dir: str | Path, cfg: dict, device: str | int | None = None) -> list[dict]:
    """Evaluate weights/best.pt on val and the three official PIDray test sets.
    Returns one row per (split, class); also saves test_metrics.csv/json and per-split plots."""
    from ultralytics import YOLO

    data_dir = Path(data_dir)
    rows = []
    with recorded(run_dir, "eval"):
        model = YOLO(str(run_dir / "weights" / "best.pt"))
        for split in SPLITS:
            yaml_path = data_dir / ("data.yaml" if split == "val" else f"data_{split}.yaml")
            m = model.val(data=str(yaml_path), split="val" if split == "val" else "test", imgsz=cfg["imgsz"],
                          batch=cfg["batch"], device=yolo_device(device), plots=True, save_json=True,
                          verbose=True,
                          project=str(run_dir / "eval"), name=split, exist_ok=True)
            box = m.box
            rows.append({"split": split, "class": "all", "mAP50": box.map50, "mAP50-95": box.map,
                         "precision": box.mp, "recall": box.mr})
            for k, c in enumerate(m.ap_class_index):
                rows.append({"split": split, "class": m.names[int(c)], "mAP50": box.ap50[k],
                             "mAP50-95": box.ap[k], "precision": box.p[k], "recall": box.r[k]})
    rows = [{k: (round(float(v), 4) if not isinstance(v, str) else v) for k, v in r.items()} for r in rows]
    (run_dir / "test_metrics.json").write_text(json.dumps(rows, indent=2))
    import pandas as pd
    pd.DataFrame(rows).to_csv(run_dir / "test_metrics.csv", index=False)
    plot_gpu(run_dir / "logs" / "gpu_eval.csv", run_dir / "plots" / "gpu_eval.png")
    return rows


# ----------------------------------------------------------------------------- plots and error analysis

def plot_training_curves(run_dir: Path) -> Path | None:
    """Losses (train vs val), validation metrics and learning rate per epoch from results.csv."""
    import matplotlib.pyplot as plt
    import pandas as pd

    csv = run_dir / "results.csv"
    if not csv.exists():
        return None
    df = pd.read_csv(csv)
    df.columns = [c.strip() for c in df.columns]
    losses = sorted({c.split("/", 1)[1] for c in df.columns if c.startswith(("train/", "val/")) and "loss" in c})
    metrics = [c for c in df.columns if c.startswith("metrics/")]
    lrs = [c for c in df.columns if c.startswith("lr/")]
    n = len(losses) + 2
    fig, axes = plt.subplots(1, n, figsize=(4.2 * n, 3.6))
    for ax, loss in zip(axes, losses):
        for part, style in [("train", "-"), ("val", "--")]:
            if f"{part}/{loss}" in df:
                ax.plot(df["epoch"], df[f"{part}/{loss}"], style, label=part)
        ax.set_title(loss); ax.set_xlabel("epoch"); ax.legend()
    ax = axes[-2]
    for c in metrics:
        ax.plot(df["epoch"], df[c], label=c.replace("metrics/", ""))
    if "metrics/mAP50-95(B)" in df:
        best = df["metrics/mAP50-95(B)"].idxmax()
        ax.axvline(df["epoch"][best], color="grey", ls=":", label=f"best epoch {int(df['epoch'][best])}")
    ax.set_title("validation metrics"); ax.set_xlabel("epoch"); ax.legend(fontsize=7)
    ax = axes[-1]
    for c in lrs:
        ax.plot(df["epoch"], df[c], label=c)
    ax.set_title("learning rate"); ax.set_xlabel("epoch"); ax.legend(fontsize=7)
    fig.tight_layout()
    out = run_dir / "plots" / "training_curves.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=120)
    plt.close(fig)
    return out


def plot_gpu(csv_path: Path, out: Path) -> Path | None:
    """GPU utilization / memory / temperature over time from the nvidia-smi samples."""
    import matplotlib.pyplot as plt
    import pandas as pd

    if not csv_path.exists() or csv_path.stat().st_size == 0:
        return None
    df = pd.read_csv(csv_path)
    df.columns = [c.strip() for c in df.columns]
    if df.empty:
        return None
    t = pd.to_datetime(df["timestamp"].str.strip(), errors="coerce")
    minutes = (t - t.iloc[0]).dt.total_seconds() / 60
    util = pd.to_numeric(df["utilization.gpu [%]"], errors="coerce")
    fig, axes = plt.subplots(1, 3, figsize=(14, 3.4))
    axes[0].plot(minutes, util); axes[0].set_title(f"GPU utilization % (mean {util.mean():.0f})")
    axes[1].plot(minutes, pd.to_numeric(df["memory.used [MiB]"], errors="coerce") / 1024)
    axes[1].set_title("GPU memory used (GB)")
    axes[2].plot(minutes, pd.to_numeric(df["temperature.gpu"], errors="coerce")); axes[2].set_title("temperature (C)")
    for ax in axes:
        ax.set_xlabel("minutes")
    fig.tight_layout()
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=110)
    plt.close(fig)
    return out


def _iou(a, b) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def error_gallery(run_dir: Path, data_dir: str | Path, split: str, cfg: dict, n_sample: int = 300,
                  n_show: int = 12, conf: float = 0.25, iou_thr: float = 0.5, seed: int = 0,
                  device: str | int | None = None) -> Path:
    """Predict on a random sample of a split, count misses (FN) and false alarms (FP) per image at
    `conf`, and save the worst `n_show` images: ground truth green, correct predictions blue,
    false alarms red, misses marked 'MISS'. Also saves the per-image counts as CSV."""
    import cv2
    import numpy as np
    import pandas as pd
    from ultralytics import YOLO

    data_dir = Path(data_dir)
    names = yaml.safe_load((data_dir / "data.yaml").read_text())["names"]
    imgs = sorted((data_dir / "images" / split).glob("*.png"))
    imgs = random.Random(seed).sample(imgs, min(n_sample, len(imgs)))
    model = YOLO(str(run_dir / "weights" / "best.pt"))
    records, drawn = [], {}
    for res in model.predict([str(p) for p in imgs], imgsz=cfg["imgsz"], conf=conf, device=yolo_device(device),
                             stream=True, verbose=False, batch=cfg["batch"]):
        p = Path(res.path)
        h, w = res.orig_shape
        gt = []
        lbl = data_dir / "labels" / split / (p.stem + ".txt")
        for line in lbl.read_text().splitlines() if lbl.exists() else []:
            c, cx, cy, bw, bh = map(float, line.split())
            gt.append((int(c), [(cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h]))
        preds = [(int(c), b.tolist(), float(s)) for c, b, s in
                 zip(res.boxes.cls.cpu(), res.boxes.xyxy.cpu(), res.boxes.conf.cpu())]
        preds.sort(key=lambda x: -x[2])
        matched_gt, tp = set(), []
        for pc, pb, ps in preds:
            best, best_j = 0.0, None
            for j, (gc, gb) in enumerate(gt):
                if j not in matched_gt and gc == pc and (v := _iou(pb, gb)) > best:
                    best, best_j = v, j
            if best_j is not None and best >= iou_thr:
                matched_gt.add(best_j); tp.append(True)
            else:
                tp.append(False)
        fn = [g for j, g in enumerate(gt) if j not in matched_gt]
        fp = [pr for pr, ok in zip(preds, tp) if not ok]
        records.append({"image": p.name, "n_gt": len(gt), "n_pred": len(preds), "misses": len(fn),
                        "false_alarms": len(fp), "missed_classes": ";".join(names[c] for c, _ in fn),
                        "false_alarm_classes": ";".join(names[c] for c, _, _ in fp)})
        img = res.orig_img.copy()
        for c, b in gt:
            cv2.rectangle(img, tuple(map(int, b[:2])), tuple(map(int, b[2:])), (0, 180, 0), 2)
        for (c, b, s), ok in zip(preds, tp):
            col = (220, 120, 0) if ok else (0, 0, 230)
            cv2.rectangle(img, tuple(map(int, b[:2])), tuple(map(int, b[2:])), col, 2)
            cv2.putText(img, f"{names[c]} {s:.2f}", (int(b[0]), max(int(b[1]) - 4, 12)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 2)
        for c, b in fn:
            cv2.putText(img, f"MISS {names[c]}", (int(b[0]), int(b[3]) + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (0, 140, 0), 2)
        drawn[p.name] = img

    df = pd.DataFrame(records)
    df["errors"] = df["misses"] + df["false_alarms"]
    df = df.sort_values(["errors", "misses"], ascending=False)
    out_dir = run_dir / "eval"
    out_dir.mkdir(exist_ok=True)
    df.to_csv(out_dir / f"errors_{split}.csv", index=False)
    tiles = []
    for name in df.head(n_show)["image"]:
        im = drawn[name]
        s = min(420 / im.shape[1], 320 / im.shape[0])
        im = cv2.resize(im, None, fx=s, fy=s)
        t = np.full((340, 420, 3), 255, np.uint8)
        t[: im.shape[0], : im.shape[1]] = im
        r = df[df["image"] == name].iloc[0]
        cv2.putText(t, f"{name}  miss {r.misses}  false {r.false_alarms}", (3, 335), cv2.FONT_HERSHEY_SIMPLEX,
                    0.45, (0, 0, 0), 1)
        tiles.append(t)
    cols = 4
    tiles += [np.full_like(tiles[0], 255)] * (-len(tiles) % cols)
    sheet = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    out = out_dir / f"errors_{split}.jpg"
    cv2.imwrite(str(out), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return out


# ----------------------------------------------------------------------------- run summary

def write_summary(run_dir: Path, title: str, notes: str = "") -> Path:
    """summary.md: settings, environment, timings, best epoch, metrics tables and an artifact index."""
    import pandas as pd

    cfg = yaml.safe_load((run_dir / "snapshot" / "detector.yaml").read_text())
    env = json.loads((run_dir / "snapshot" / "env.json").read_text())
    tpath = run_dir / "logs" / "timings.json"
    timings = json.loads(tpath.read_text()) if tpath.exists() else {}
    lines = [f"# {title}", "", f"Run directory: `{run_dir.relative_to(ROOT).as_posix()}`  ", f"Created: {env['time']}", ""]
    if notes:
        lines += [notes, ""]
    opath = run_dir / "snapshot" / "overrides.json"
    if opath.exists():  # settings given on the command line (e.g. --seed), applied on top of the config file
        overrides = json.loads(opath.read_text())
        lines += ["Command-line overrides of `configs/detector.yaml` (`snapshot/overrides.json`): "
                  + ", ".join(f"`{k}: {v}` (config file: `{cfg.get(k)}`)" for k, v in overrides.items()), ""]
        cfg.update(overrides)
    lines += ["## Settings (`snapshot/detector.yaml`)", "", "```yaml", yaml.safe_dump(cfg, sort_keys=False).strip(),
              "```", "", "## Environment", ""]
    lines += [f"- {k}: {env.get(k)}" for k in ["device", "torch", "cuda", "ultralytics", "albumentations", "python"]]
    lines += ["", "## Timings", ""]
    lines += [f"- {k}: {v['seconds'] / 60:.1f} min ({v['status']})" for k, v in timings.items()]
    res = run_dir / "results.csv"
    if res.exists():
        df = pd.read_csv(res)
        df.columns = [c.strip() for c in df.columns]
        b = df["metrics/mAP50-95(B)"].idxmax()
        lines += ["", "## Training", "", f"- epochs run: {int(df['epoch'].max())}",
                  f"- best epoch (val mAP50-95): {int(df['epoch'][b])} "
                  f"(mAP50-95 {df['metrics/mAP50-95(B)'][b]:.4f}, mAP50 {df['metrics/mAP50(B)'][b]:.4f})",
                  f"- last epoch val mAP50-95: {df['metrics/mAP50-95(B)'].iloc[-1]:.4f}"]
    mpath = run_dir / "test_metrics.csv"
    if mpath.exists():
        m = pd.read_csv(mpath)
        order = [c for c in ["all", "knife", "wrench", "scissors"] if c in set(m["class"])]
        for metric in ["mAP50-95", "mAP50", "precision", "recall"]:
            t = m.pivot(index="split", columns="class", values=metric).reindex(index=SPLITS, columns=order)
            lines += ["", f"## {metric}", "", t.to_markdown(floatfmt=".4f")]
    lines += ["", "## Files", "",
              "- `plots/training_curves.png`, `results.png`: losses, metrics, learning rate per epoch",
              "- `plots/gpu_train.png`, `logs/gpu_train.csv`: GPU utilization (low = data-loading bottleneck)",
              "- `logs/train_log.txt`, `logs/eval_log.txt`: full logs; `logs/error_*.txt` if a stage crashed",
              "- `eval/<split>/`: confusion matrices, PR/F1 curves, predictions.json per test set",
              "- `eval/errors_<split>.jpg/.csv`: images with the most misses and false alarms",
              "- `snapshot/`: settings, split info, versions, pip freeze, git commit"]
    out = run_dir / "summary.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
