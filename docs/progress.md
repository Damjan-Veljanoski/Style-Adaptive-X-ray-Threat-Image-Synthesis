# Progress

A dated log of what was done, with concrete results. This feeds the midterm report, final report and presentation. Newest entry at the bottom.

Record only things that actually happened, with numbers and file paths where possible. Planned work goes in **Milestones**, not in the log. Failed attempts and negative results are progress too; record them.

Entry format:

```
## YYYY-MM-DD: <short title>
- What was done
- Results (numbers, paths to outputs, figures)
- Problems found (link L-xxx) and decisions made (link D-xxx)
```

---

## Milestones: midterm (work done 2026-10-26, due 2026-10-28)

All experiments, figures and analysis done by 2026-10-26; 2026-10-27 is for the report, slides and rehearsal (D-014). Weekly plans: `week1.md`, `week2.md`, `week3.md`. Project summary: `project_overview.md`.

| Item | Owner | Status |
|---|---|---|
| PyTorch environment working on the RTX 5070 | | done |
| PIDray downloaded and unpacked (original `pidray.zip` from Google Drive; expanded release if course staff can provide it, L-009) | Member 1 | done |
| Scan manifest (`manifest.csv`) | Member 1 | done |
| Per-instance masks + white-background cutouts (PNG) | Member 1 | in progress: hand-drawn polygons (D-012), 1/46 scans |
| PIDray filtered to knife/wrench/scissors, YOLO format, train/val/test splits | Member 3 | done |
| Detector configuration fixed | Member 3 | done (D-013) |
| **Experiment A (real only) trained and evaluated** | Member 3 | done (`runs/detect/expA_real_only`) |
| Simple compositor (alpha + multiplicative TIP) with automatic labels, verified visually | Member 2 | not started |
| Scanner-style comparison figure (lab vs PIDray colors) | Member 1 | not started |
| Experiment B (real + simple composites) *(nice to have)* | Member 2/3 | not started |
| RWSC-Fusion first fused samples *(nice to have)* | Member 2 | not started |
| Midterm report and slides | All | not started |

## Milestones: final (due 2026-11-25)

| Item | Status |
|---|---|
| RWSC-Fusion trained | not started |
| Ablation model(s) for Experiment D | not started |
| Experiments B, C, D trained and evaluated on real test images | not started |
| Synthesis metrics (FID/KID, edge-based measures) and analysis by class, location, scale and overlap | not started |
| Final report (8-page IEEE), presentation, demo video, reproducible code release | not started |

---

## Log

## 2026-10-12: Recreated local Conda environment
- Removed the local `deep_learning` environment and created `xray-tip` from the Conda portion of `environment.yml`.
- The current machine is `osx-arm64`, so the CUDA 12.8 wheels specified in `environment.yml` are unavailable. Installed matching macOS builds instead: PyTorch 2.11.0, torchvision 0.26.0, Ultralytics 8.4.175 and Albumentations 2.0.8, plus the remaining project packages.
- Registered Jupyter kernel `Python (xray-tip)` at `~/Library/Jupyter/kernels/xray-tip`. Imports succeeded; CUDA is unavailable and MPS is available. Use the unchanged CUDA-pinned `environment.yml` on the RTX 5070 machine.

## 2026-09-26: Project route analysis
- Compared three data routes (all lab, public data + Meta-TIP, lab isolated threats + public baggage) and recommended Option 3. Details in `docs/Project_3_Discussion_Summary.md`.

## 2026-10-11: Isolated threat scans collected and reviewed
- 52 isolated-item scans collected on the lab scanner (`Data Aug Project/`, 1440×960 JPEG, items inside an empty bag).
- Approximate inventory from visual review, to be confirmed in the manifest:
  - Knife: ~23 scans (6–7, 9–18, 26, 31–40), at least 3–4 different knives, including edge-on views.
  - Scissors: 13 scans (19–21, 24, 27–30, 41–45), ~20 instances, at least 3 pairs.
  - Wrench: 13 scans (46–58), ~30 instances.
  - Unusable: 8 (empty bag), 23 (artifact), 25 (blank).
- Problems found: L-001, L-004, L-005, L-006.

## 2026-10-11: Route, classes, compute and schedule confirmed
- Professor approved using PIDray in place of lab baggage scans (D-001).
- Classes fixed as knife / wrench / scissors (D-002); RWSC-Fusion selected (D-003).
- JPEG-only constraint identified (L-001) and a handling strategy decided (D-008).
- Compute: one RTX 5070 (D-009). Midterm due 2026-10-28, team target 2026-10-26 (D-010).
- Created the project logs (`docs/decisions.md`, `docs/limitations.md`, `docs/progress.md`) and agent instructions (`AGENTS.md`, `CLAUDE.md`).

## 2026-10-11: PIDray download attempt
- Baidu download of the expanded PIDray release failed. The repo's Google Drive folder has only annotations and model weights, not images (L-009).
- Found the original release on Google Drive: `pidray.zip`, 11 GB, file ID `1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp` (from github.com/bywang2018/security-dataset).

## 2026-10-11: Environment, lab masks, PIDray conversion, Experiment A notebook
- **Environment:** conda env `xray-tip` from `environment.yml` (Python 3.11, torch 2.11.0+cu128, Ultralytics 8.4.175, Albumentations 2.0.8), registered as the Jupyter kernel "Python (xray-tip)". CUDA check passed on the RTX 5070 (compute capability 12.0). An unpinned `torch` installed the CPU-only wheel from PyPI, so the CUDA build is now pinned.
- **Lab source library** (`scripts/build_lab_library.py` → `data/lab/`): 52 scans, 46 usable, **53 instances** (knife 23, wrench 16, scissors 14), 11 excluded (pliers, touching or overlapping items, artifacts; D-007). Outputs: `manifest.csv`, `instances.csv`, full-resolution masks, white-background cutouts, labelme JSON for review, overlays. Masks include pale plastic/wood handles and scissor loops (L-010).
- **PIDray → YOLO** (`src/xray_tip/pidray.py` → `data/pidray_yolo/`, hard links): train 11,650 images (9,320 with a target class + 2,330 negatives; knife 2,984 / wrench 3,893 / scissors 3,950 instances); val 2,946; test easy 9,482, hard 3,733, hidden 5,005. Synthesis background pool: 17,191 train-split negatives.
- **Experiment A notebook** (`notebooks/exp_A_real_only.ipynb`, shared code in `src/xray_tip/detector.py`, settings in `configs/detector.yaml`): verified end to end in the Jupyter kernel with a smoke test (1 epoch, 5% of train): ~9 batches/s at batch 16, 4.6 GB GPU memory; evaluation on val + 3 test sets takes ~3 min. Full 50-epoch run estimated at ~1.5 h. Smoke-test metrics are not meaningful results.

## 2026-10-11: Color augmentation and run logging
- Reduced color augmentation for X-ray images: `hsv_h 0.0`, `hsv_s 0.3` (D-011). Confirmed in the training log of the smoke run.
- The Experiment A notebook now saves everything needed for debugging and the report in each run directory (`runs/detect/<name>/`): `summary.md` (settings, versions, timings, best epoch, metric tables), `snapshot/` (config, split info, dataset stats, versions, pip freeze, git commit), `logs/` (full train/eval logs, GPU usage samples every 5 s, timings, tracebacks), `plots/` (training curves, GPU usage, label check), per-test-set confusion matrices, PR curves and predictions, and error galleries of the worst test images (misses and false alarms). Shared code in `src/xray_tip/detector.py`; the notebook is generated by `scripts/make_exp_a_notebook.py`.
- Smoke-mode run of the whole notebook in the Jupyter kernel passed (train 2.2 min, eval + error analysis 4.6 min). GPU utilization averaged 18% in the smoke run, which is dominated by start-up and evaluation; check `plots/gpu_train.png` of the full run for a data-loading bottleneck.

## 2026-10-11: Switched to hand-drawn masks
- The automatic masks looked fine as cutouts (white background hides errors) but were messy as masks (L-010).
- Scan 6 annotated by hand in X-AnyLabeling: one 31-point polygon. Compared with the automatic mask: IoU 0.913; the automatic mask has 558 px extra around the edge and misses 56 px. The hand-drawn outline follows the edge closely.
- `scripts/build_lab_library.py` now reads hand-drawn labelme JSON from `data/lab/manual/` (with `hole` polygons cut out) and falls back to automatic masks for the other scans; `--init-manual` copied the 46 usable scans into that folder. The old auto-generated `data/lab/review/` folder was removed.

## 2026-10-11: Experiment A (real only) finished
- Run: `runs/detect/expA_real_only` (summary in `summary.md`). Settings per D-013. Training 76.5 min, evaluation 2.6 min. GPU utilization mean 74% (mild data-loading bottleneck; does not affect results).
- Best epoch 48 of 50 (val mAP50-95 0.879, mAP50 0.972). Validation mAP leveled off from epoch 40; no overfitting.
- Test results (mAP50-95 / mAP50):

| split | all | knife | wrench | scissors |
|---|---|---|---|---|
| val | 0.879 / 0.972 | 0.883 / 0.955 | 0.937 / 0.988 | 0.816 / 0.974 |
| test_easy | 0.713 / 0.827 | 0.339 / 0.529 | 0.942 / 0.977 | 0.858 / 0.974 |
| test_hard | 0.752 / 0.877 | 0.535 / 0.692 | 0.910 / 0.982 | 0.811 / 0.957 |
| test_hidden | 0.598 / 0.727 | 0.288 / 0.391 | 0.938 / 0.990 | 0.568 / 0.801 |

- For context, the PIDray paper's best detector reports 74.5 / 64.8 / 53.0 AP (easy/hard/hidden, 12 classes). Not directly comparable, but the same range.
- Knives are by far the weakest class and the main source of errors (often predicted as scissors); analysis in L-012. Hidden-set scissors also drop (0.57), with many scissors false alarms in the hidden error sample (43 of 300 images).

## 2026-10-11: Planning documents
- Email to the course staff about the expanded PIDray release sent (L-009).
- Wrote `docs/project_overview.md` (goal, data, pipeline, experiments A–D, results so far, schedule, roles) and weekly plans `docs/week2.md` (Oct 18–24) and `docs/week3.md` (Oct 25–27). Schedule logged as D-014.

## 2026-10-13: Renamed manual scan copies
- Renamed 46 JPEG copies to `data/lab/manual/1.jpg`–`46.jpg` and the existing scan-6 annotation to `1.json`; updated its `imagePath` to `1.jpg` (D-015).
- Saved the original-to-sequential filename mapping in `data/lab/manual_filename_map.csv` and updated `scripts/build_lab_library.py` to resolve both annotation and initialization paths through it.
- Verified all 46 JPEG SHA-256 hashes were unchanged, the JSON content changed only in `imagePath`, and all 46 builder filename lookups match. Full library regeneration was not run.
