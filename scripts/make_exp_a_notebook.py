"""Generate notebooks/exp_A_real_only.ipynb (kept as a script so the notebook can be regenerated cleanly).

Usage (from the repo root):  python scripts/make_exp_a_notebook.py
"""
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
C = []
C.append(md("""# Experiment A: real-only detector (PIDray baseline)

Trains the 3-class detector (**knife, wrench, scissors**) on real PIDray images only. This is the baseline that experiments B–D (real + synthetic) are compared against.

| | |
|---|---|
| Data | Original PIDray release in `pidray/`, converted to YOLO format in `data/pidray_yolo/` (D-005) |
| Classes | `0 knife, 1 wrench, 2 scissors` (D-002). Other PIDray classes are dropped from the labels; their images stay in as ordinary bag contents |
| Settings | `configs/detector.yaml`, shared by A–D (D-006) |
| Augmentation | Ultralytics defaults, except no hue shift and reduced saturation jitter (D-011), plus random JPEG compression on all training images (D-008) |
| Evaluation | Validation split + the three official PIDray test sets (easy, hard, hidden) |
| Time | ~2 min smoke test, ~1.5 h training (50 epochs), ~5 min evaluation and error analysis on the RTX 5070 |

**Kernel:** select **Python (xray-tip)**, then run all cells top to bottom.

**Everything is saved in the run directory** `runs/detect/<RUN_NAME>/` for later debugging and the report:

| Path | Contents |
|---|---|
| `summary.md` | One-page overview: settings, versions, timings, best epoch, metric tables, file index |
| `snapshot/` | Exact settings, split counts, dataset stats, package versions, `pip freeze`, git commit |
| `logs/` | Full training/evaluation logs, GPU usage samples, timings, tracebacks if something crashed |
| `plots/` | Training curves, GPU usage, label check |
| `results.csv`, `results.png`, `*_curve.png`, `confusion_matrix*.png`, `train_batch*.jpg`, `val_batch*.jpg` | Standard Ultralytics outputs |
| `eval/<split>/` | Confusion matrices, PR/F1 curves and `predictions.json` for each test set |
| `eval/errors_<split>.jpg/.csv` | Test images with the most misses and false alarms |
| `test_metrics.csv/json` | All metrics per split and class |
| `weights/best.pt`, `last.pt` | Checkpoints (git-ignored) |"""))
C.append(code("""# Set to False to run only the quick smoke test (1 epoch on 5% of the training set, ~2 min)
# and evaluate that throw-away model, e.g. to check the pipeline after a code change.
FULL_RUN = True
RUN_NAME = "expA_real_only"
NOTES = "Experiment A: real PIDray training data only (baseline for B-D)."  # goes into summary.md"""))
C.append(md("## Setup and CUDA check"))
C.append(code("""import json, sys
from pathlib import Path

ROOT = Path.cwd().resolve()
if not (ROOT / "configs").exists():  # notebook started from notebooks/
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
from IPython.display import Image, Markdown, display
from xray_tip.detector import (TEST_SETS, check_cuda, error_gallery, evaluate, load_config, new_run_dir,
                               snapshot, train, write_summary)
from xray_tip.pidray import CLASSES, build_yolo_dataset

gpu = check_cuda()  # raises if PyTorch cannot use the GPU
gpu"""))
C.append(code("""CFG_PATH = ROOT / "configs" / "detector.yaml"
cfg = load_config(CFG_PATH)
DATA_DIR = ROOT / cfg["data"]["out_dir"]
{k: v for k, v in cfg.items() if k != "data"}"""))
C.append(md("""## Data: PIDray → 3-class YOLO dataset

Builds `data/pidray_yolo/` once (about 20 s; images are hard links, so no extra disk space). Later runs reuse it.
Validation is a fixed 10% sample of the official train split. Training uses every remaining train image that contains one of our classes, plus negatives (train images with none of our classes) equal to 25% of that number."""))
C.append(code("""d = cfg["data"]
info = build_yolo_dataset(ROOT / d["pidray_root"], DATA_DIR, d["val_fraction"], d["neg_ratio"], d["seed"])
stats = pd.DataFrame(info["splits"]).T[["images", "images_with_target"] + CLASSES].astype(int)
stats["negatives"] = stats["images"] - stats["images_with_target"]
print("Synthesis background pool (train-split negatives):", info["n_background_pool"])
stats"""))
C.append(md("### Check the labels on a few training images"))
C.append(code("""import random
import cv2
import matplotlib.pyplot as plt

colors = {0: (220, 50, 50), 1: (40, 120, 220), 2: (40, 170, 60)}
labels_dir = DATA_DIR / "labels" / "train"
positives = [p for p in sorted(labels_dir.glob("*.txt")) if p.read_text().strip()]
labels_fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for ax, lp in zip(axes.flat, random.Random(1).sample(positives, 6)):
    img = cv2.cvtColor(cv2.imread(str(DATA_DIR / "images" / "train" / (lp.stem + ".png"))), cv2.COLOR_BGR2RGB)
    h, w = img.shape[:2]
    for line in lp.read_text().splitlines():
        c, cx, cy, bw, bh = line.split()
        c, cx, cy, bw, bh = int(c), float(cx) * w, float(cy) * h, float(bw) * w, float(bh) * h
        p0, p1 = (int(cx - bw / 2), int(cy - bh / 2)), (int(cx + bw / 2), int(cy + bh / 2))
        cv2.rectangle(img, p0, p1, colors[c], 2)
        cv2.putText(img, CLASSES[c], (p0[0], max(p0[1] - 4, 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, colors[c], 2)
    ax.imshow(img); ax.set_title(lp.stem); ax.axis("off")
labels_fig.tight_layout()"""))
C.append(md("""## Smoke test (~2 min)

One epoch on 5% of the training set, to check data loading, augmentation and the GPU before the long run. It always writes to `runs/detect/<RUN_NAME>_smoke/` (overwritten each time)."""))
C.append(code("""smoke_dir = new_run_dir(f"{RUN_NAME}_smoke", overwrite=True)
snapshot(smoke_dir, CFG_PATH, DATA_DIR)
train(cfg, DATA_DIR / "data.yaml", smoke_dir, epochs=1, fraction=0.05)
smoke_dir"""))
C.append(md("""## Full training (~1.5 h)

Uses `configs/detector.yaml` unchanged. A new run directory is created each time (`expA_real_only`, `expA_real_only2`, …), so nothing is overwritten. Settings, dataset stats and versions are saved to `snapshot/` before training starts."""))
C.append(code("""run_dir = new_run_dir(RUN_NAME) if FULL_RUN else smoke_dir
if FULL_RUN:
    snapshot(run_dir, CFG_PATH, DATA_DIR)
stats.to_csv(run_dir / "snapshot" / "dataset_stats.csv")
(run_dir / "plots").mkdir(exist_ok=True)
labels_fig.savefig(run_dir / "plots" / "labels_check.png", dpi=110)
print("Run directory:", run_dir)
if FULL_RUN:
    train(cfg, DATA_DIR / "data.yaml", run_dir)"""))
C.append(md("""### Resume (only if training was interrupted)
Uncomment, set `run_dir` to the interrupted run, and run. Then continue with the cells below."""))
C.append(code("""# from ultralytics import YOLO
# from xray_tip.detector import recorded, plot_training_curves, plot_gpu
# run_dir = ROOT / "runs" / "detect" / RUN_NAME
# with recorded(run_dir, "train_resume"):
#     YOLO(str(run_dir / "weights" / "last.pt")).train(resume=True)
# plot_training_curves(run_dir)
# plot_gpu(run_dir / "logs" / "gpu_train_resume.csv", run_dir / "plots" / "gpu_train_resume.png")"""))
C.append(md("""## Training diagnostics

- **Losses:** train and val should both fall. If val loss rises while train loss keeps falling, the model is overfitting.
- **Validation metrics:** if mAP is still clearly rising at the last epoch, 50 epochs is too short. Raise `epochs` for **all** experiments and rerun A.
- **GPU utilization:** a mean well below ~85% means the GPU waits for data. Try `cache: ram` in the config."""))
C.append(code("""display(Image(filename=str(run_dir / "plots" / "training_curves.png")))
gpu_plot = run_dir / "plots" / "gpu_train.png"
if gpu_plot.exists():
    display(Image(filename=str(gpu_plot)))
json.loads((run_dir / "logs" / "timings.json").read_text())"""))
C.append(md("""## Evaluation on real test images

Uses `weights/best.pt` (selected on the validation split). Reports mAP@0.5, mAP@0.5:0.95, precision and recall, overall and per class, for validation and the three official test sets. Test images with none of our classes are included, so false alarms lower precision. Per-split plots and predictions go to `eval/<split>/`."""))
C.append(code("""rows = evaluate(run_dir, DATA_DIR, cfg)
results = pd.DataFrame(rows)
results"""))
C.append(code("""# Compact view for the report.
order = ["all"] + CLASSES
for metric in ["mAP50-95", "mAP50"]:
    print(metric)
    display(results.pivot(index="split", columns="class", values=metric)
            .reindex(index=["val"] + TEST_SETS, columns=order))"""))
C.append(md("""## Error analysis

For 300 random images of each test set, predictions at confidence ≥ 0.25 are matched to the ground truth (IoU ≥ 0.5, same class). The 12 images with the most errors are shown: **green** = ground truth, **blue** = correct detection, **red** = false alarm, **MISS** = missed object. Per-image counts are saved in `eval/errors_<split>.csv`. These are the failure cases for the report."""))
C.append(code("""for split in TEST_SETS:
    out = error_gallery(run_dir, DATA_DIR, split, cfg)
    errs = pd.read_csv(run_dir / "eval" / f"errors_{split}.csv")
    print(f"{split}: {errs['misses'].sum()} misses, {errs['false_alarms'].sum()} false alarms "
          f"on {len(errs)} sampled images")
    display(Image(filename=str(out)))"""))
C.append(md("## Run summary (`summary.md`)"))
C.append(code("""summary = write_summary(run_dir, RUN_NAME + ("" if FULL_RUN else " (smoke test)"), NOTES)
display(Markdown(summary.read_text(encoding="utf-8")))"""))
C.append(md("""## Log the result

After the full run, record it in the project docs (Claude Code can do this from `summary.md`):
- `docs/progress.md`: dated entry with the run directory, best epoch, and the mAP tables from `summary.md`.
- `docs/plans/week1.md`: mark item 7 (Experiment A) done.
- `docs/limitations.md`: anything unexpected, e.g. a GPU bottleneck, curves still rising at epoch 50, or a weak class."""))

nb = nbf.v4.new_notebook()
nb.cells = C
nb.metadata["kernelspec"] = {"name": "xray-tip", "display_name": "Python (xray-tip)", "language": "python"}
nb.metadata["language_info"] = {"name": "python"}
nbf.write(nb, ROOT / "notebooks" / "exp_A_real_only.ipynb")
print("wrote notebooks/exp_A_real_only.ipynb")
