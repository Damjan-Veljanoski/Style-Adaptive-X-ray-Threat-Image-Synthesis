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
| Per-instance masks + white-background cutouts (PNG) | Member 1 | done: 37 scans, 44 items (D-016) |
| PIDray filtered to knife/wrench/scissors, YOLO format, train/val/test splits | Member 3 | done |
| Detector configuration fixed | Member 3 | done (D-013) |
| **Experiment A (real only) trained and evaluated** | Member 3 | done (`runs/detect/expA_real_only`) |
| Simple compositor (alpha + multiplicative TIP) with automatic labels, verified visually | Member 2 | done (D-017) |
| Scanner-style comparison figure (lab vs PIDray colors) | Member 1 | done (`runs/analysis/style_comparison.png`) |
| Experiment B (real + simple composites) *(nice to have)* | Member 2/3 | done (`runs/detect/expB_multiplicative`) |
| RWSC-Fusion first fused samples *(nice to have)* | Member 2 | done (`runs/rwsc/rwsc/samples/`, `runs/analysis/synthesis_side_by_side.jpg`) |
| Midterm report and slides | All | report done 2026-10-30, revised 2026-11-04 (`docs/report/midterm_report.docx/.pdf`, 8 pages, see the 2026-11-04 entry); slides done 2026-10-30 (`docs/presentation/xray_tip_presentation.pptx`, 41 slides; 15-slide talk version `docs/presentation/xray_tip_presentation_short.pptx`) |

## Milestones: final (due 2026-12-01; extended from 2026-11-25, D-019)

| Item | Status |
|---|---|
| RWSC-Fusion trained | first version 2026-10-24 (`runs/rwsc/rwsc`, L-016); **final version `runs/rwsc/rwsc_v3` done 2026-11-21** (v3 losses on calibrated items, D-024; passes the image gates except those in L-020) |
| Ablation model(s) for Experiment D | concat ablation: first version 2026-10-24 (`runs/rwsc/concat`), **final `runs/rwsc/concat_v3` done 2026-11-21**; no-edge-attention ablation: see the log (optional item) |
| Calibrated simple baseline B+ (D-022) | done 2026-11-21 (`data/synth/multiplicative_cal`, `runs/detect/expBp_multcal`) |
| Experiments A, B, B+, C3, D3 trained and evaluated on real test images, seeds 0–2 | **done 2026-11-22**: 15 runs, mean ± std in `runs/analysis/seeds_comparison.md` (D-023); C v2 and D v2 kept as one-seed first versions |
| Synthesis metrics (FID/KID, edge-based measures) and analysis by class, location, scale and overlap | **done 2026-11-21**: FID/KID with a real-vs-real reference, background MAE / PSNR / SSIM, Q^AB/F and edge intensity, item statistics and gates, analysis by class / overlap / scale / location (`runs/analysis/`) |
| Documentation, report assets, team notebooks, reproduction list for the final experiments | see the log entries of 2026-11-22 onward |
| Final report (8-page IEEE), presentation, demo video, reproducible code release | report and presentation written 2026-11-28 on branch `worktree-final-deliverables` (see the log entry of that date), for the team to review; demo video not started |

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

## 2026-10-24: Lab library rebuilt from hand-drawn labels only
- `scripts/build_lab_library.py` rewritten to use only `data/lab/manual/*.json` (no automatic masks); unlabelled image copies deleted and the filename map trimmed (D-016).
- Result: 37 labelled scans, 44 items (knife 19, scissors 17, wrench 8); `data/lab/manifest.csv`, `instances.csv`, masks, cutouts, cutout masks and `overlays/overview.jpg` regenerated. No `hole` polygons were drawn; scissor finger loops and wrench rings are filled with the white scan background.

## 2026-10-24: Synthesis pipeline and Experiment B started
- `src/xray_tip/synthesis.py`, `scripts/make_synthetic.py`, `configs/synthesis.yaml`: pairing file `data/synth/pairings.csv` (3,000 samples, 1,000 per class, all 44 items used, 3,000 distinct backgrounds; D-017). Bug found and fixed in the bag-region detection: PIDray speckle noise made the "bag" cover the whole image, so items could float in empty space; now median-filtered first.
- Rendered `data/synth/multiplicative/` (3,000 images + YOLO labels + `meta.csv`; about 1 min). Boxes checked visually with `scripts/preview_synthetic.py`.
- `scripts/run_detector.py` runs an experiment end to end with the shared settings. Experiment B started 2026-10-24 12:31 (`runs/detect/expB_multiplicative`, training set 11,650 real + 3,000 synthetic).
- RWSC-Fusion implemented (`src/xray_tip/rwsc.py`, `scripts/train_rwsc.py`, D-018). CPU checks: dataset 24 ms per triplet; RWSC 0.67M parameters, concat ablation 0.41M; both reduce the loss by about half in 25 steps.
- Scanner-style comparison figure: `runs/analysis/style_comparison.png` (L-003 update).

## 2026-10-24: Experiment B (real + multiplicative TIP) finished
- Run: `runs/detect/expB_multiplicative` (`scripts/run_detector.py`, settings identical to A, D-013); training set 11,650 real + 3,000 multiplicative composites (D-017). Training 94.1 min, evaluation 2.7 min. Best val epoch 39.
- mAP50-95 (mAP50), B vs A:

| split | all | knife | wrench | scissors |
|---|---|---|---|---|
| val | 0.890 (0.977), +0.012 | 0.894, +0.012 | 0.942, +0.005 | 0.835, +0.018 |
| test_easy | 0.770 (0.891), **+0.057** | 0.489 (0.725), **+0.151** | 0.938, −0.004 | 0.882, +0.024 |
| test_hard | 0.777 (0.900), +0.025 | 0.587 (0.754), +0.052 | 0.916, +0.006 | 0.829, +0.018 |
| test_hidden | 0.625 (0.750), +0.027 | 0.352 (0.457), +0.064 | 0.947, +0.009 | 0.577, +0.009 |

- Knives gain most (L-012). Real test knives by predicted class (`scripts/knife_confusion.py`, score ≥ 0.25, IoU ≥ 0.5), A → B: test_easy knife 440 → 639, scissors 112 → 70, missed 375 → 219 (of 928); test_hard 521 → 548 knife, missed 248 → 212; test_hidden 168 → 194 knife, missed 279 → 249.
- Single seed (seed 0); the size of run-to-run variation is not measured yet.
- Comparison tables and bar charts: `runs/analysis/comparison.md`, `comparison_<metric>.png` (`scripts/compare_runs.py expA_real_only expB_multiplicative`).

## 2026-10-24: RWSC-Fusion training: first attempt crashed, restarted
- First run (`runs/rwsc/rwsc`) stopped at iteration ~450 of 12,000: a rotated, flipped item came out larger than its 256×256 crop (L-015). Losses up to then: total 3.11 → 1.36–1.48 (L_LL ~1.0, L_CSD 0.29–0.37, recon 0.07).
- Fixed (flip-aware size, guard against items larger than the bag) and restarted with the same settings (D-018, bf16 autocast L-013). Speed 0.26 s/iteration, about 52 min.
- Small fixes on the way: the dataset no longer stores a module object (could not be pickled to Windows data-loader workers).

## 2026-10-24: RWSC-Fusion v1 trained with the paper's losses: wrong colours
- Run `runs/rwsc/rwsc`: 12,000 iterations in 49.9 min (D-018). Loss 3.10 → 1.27 (L_LL 1.22 → 1.04, L_CSD 1.03 → 0.19, recon 0.86 → 0.036). Samples: `runs/rwsc/rwsc/samples/iter_*.jpg`.
- The fused images are recoloured: blue (metal) regions of the bag turn red/orange and the inserted blades turn green/cyan. On 48 held-out triplets: mean absolute difference to the bag more than 3 px outside the item 18.8 grey levels; inside the item 39.5 grey levels from the multiplicative composite, blue channel 0.77× (L-016).
- Cause: with fixed w1 = w2 = 1 the luminance loss barely separates correct from swapped colours (L_LL 1.089 for the multiplicative composite vs 1.178 with R and B swapped), while L_CSD strongly prefers the network's output (0.14) over the physically correct composite (0.43). The network trades colour fidelity for lower L_CSD. L_CSD matches the paper's Eq. 15–16.

## 2026-10-24: RWSC-Fusion loss variants (1,500-iteration tests)
- Added optional loss weights to `src/xray_tip/rwsc.py` / `configs/rwsc.yaml`: `lambda_ll` (weight of L_LL) and `lambda_bg` (L1 to the bag more than 3 px outside the item; not in the paper). Colour check: `scripts/eval_rwsc_colour.py` (48 held-out triplets).
- Results (outMAE / inMAE vs multiplicative, grey levels; inside R/G/B ratio to multiplicative):

| run | settings | outMAE | inMAE | R / G / B |
|---|---|---|---|---|
| `rwsc_v1_paperloss` | paper losses, 12,000 it | 18.8 | 39.5 | 1.12 / 1.21 / 0.77 |
| `t_bg1` | lambda_bg 1 | 11.4 | 48.7 | 1.11 / 1.51 / 0.47 |
| `t_ll10` | lambda_ll 10 | 12.3 | 30.9 | 0.96 / 1.22 / 0.91 |
| `t_ll10_bg1` | lambda_ll 10, lambda_bg 1 | 9.0 | 28.9 | 0.92 / 1.22 / 0.88 |
| `t_ll30` | lambda_ll 30 | 11.7 | 19.2 | 0.95 / 1.11 / 0.95 |

- Chosen for Experiment C: lambda_ll 30, lambda_bg 0 (closest to the X-ray multiplication rule, no hue swaps in the samples). Full 12,000-iteration run started as `runs/rwsc/rwsc`; v1 kept as `runs/rwsc/rwsc_v1_paperloss`.

## 2026-10-24: RWSC-Fusion v2 trained; Experiment C started
- Run `runs/rwsc/rwsc` (lambda_ll 30, otherwise D-018): 12,000 iterations in 50.5 min. Final losses: L_LL 1.002, L_CSD 0.229, recon 0.031.
- Colour check (`scripts/eval_rwsc_colour.py`): outMAE 6.2 grey levels, inside the item 31.2 from the multiplicative composite, R/G/B ratio 0.97 / 1.05 / 0.96 (v1: 18.8, 39.5, 1.12 / 1.21 / 0.77). Samples `runs/rwsc/rwsc/samples/iter_012000.jpg`: bag colours preserved, items darker and textured like PIDray objects, no hue swaps.
- Rendering `data/synth/rwsc/` from the same pairing file as B, then Experiment C (`runs/detect/expC_rwsc`).

## 2026-10-24: Experiment C (real + RWSC-Fusion) finished
- Run: `runs/detect/expC_rwsc` (settings identical to A and B, D-013); 11,650 real + 3,000 RWSC-Fusion composites from `runs/rwsc/rwsc` (L-016), same pairings as B (D-017). Training 94.7 min, evaluation 2.6 min. Best val epoch 46.
- mAP50-95, A / B / C:

| split | all | knife | wrench | scissors |
|---|---|---|---|---|
| val | 0.879 / 0.890 / 0.885 | 0.883 / 0.894 / 0.891 | 0.937 / 0.942 / 0.938 | 0.816 / 0.835 / 0.827 |
| test_easy | 0.713 / **0.770** / 0.727 | 0.339 / **0.489** / 0.357 | 0.942 / 0.938 / **0.949** | 0.858 / **0.882** / 0.876 |
| test_hard | 0.752 / **0.777** / 0.760 | 0.535 / **0.587** / 0.538 | 0.910 / 0.916 / **0.920** | 0.811 / **0.829** / 0.823 |
| test_hidden | 0.598 / **0.625** / 0.600 | 0.288 / **0.352** / 0.314 | 0.938 / **0.947** / 0.927 | 0.568 / **0.577** / 0.558 |

- C mAP50: test_easy 0.835, test_hard 0.881, test_hidden 0.723 (B 0.891 / 0.900 / 0.750). Knife recall: C 0.456 / 0.567 / 0.282, B 0.603 / 0.633 / 0.331.
- Real test knives predicted as knife (`scripts/knife_confusion.py`), A / B / C: test_easy 440 / 639 / 502 (of 928), test_hard 521 / 548 / 501, test_hidden 168 / 194 / 169.
- C improves on A, but much less than B. Single seed; run-to-run variation not measured.
- Tables and charts: `runs/analysis/comparison.md`, `comparison_<metric>.png`.

## 2026-10-24: Synthesis quality measures and figures
- FID / KID×1000 of item crops (square, 25% context) vs 3,000 real PIDray train crops (1,000 per class), Inception v3 (`runs/analysis/fid_kid.csv`): multiplicative 22.67 / 3.96 ± 0.51; RWSC-Fusion 23.53 / 4.74 ± 0.65. The two are close; no real-vs-real reference measured yet.
- Background preservation (raw network output vs bag, pixels > 8 px from the item, 300 pairings; `runs/analysis/background_preservation.csv`): RWSC v2 MAE 6.15, PSNR 28.5 dB; v1 (paper losses) MAE 17.98, PSNR 17.6 dB. (In the rendered images these pixels are the original bag anyway, D-018.)
- Item-pixel HSV means (saturation / value; `runs/analysis/style_comparison.png/.csv`): knives real 162 / 118, multiplicative 119 / 140, RWSC 187 / 173; scissors real 126 / 165, multiplicative 116 / 156, RWSC 170 / 183; wrenches real 113 / 55, multiplicative 143 / 95, RWSC 207 / 123. RWSC items are over-saturated and brighter than real items; multiplicative items are closer.
- Side-by-side figure (bag / alpha / multiplicative / RWSC): `runs/analysis/synthesis_side_by_side.jpg`. RWSC items look speckled and more saturated (e.g. green scissors).

## 2026-10-24: Experiment D (concatenation ablation) finished; A–D complete
- Generator `runs/rwsc/concat`: RWSC module replaced by feature concatenation, everything else as C (lambda_ll 30, 12,000 iterations, 40.4 min, 0.41M parameters). Colour check: outMAE 12.2, inside 23.9 from multiplicative, R/G/B 0.97 / 1.05 / 0.98.
- Detector `runs/detect/expD_concat`: training 95.2 min, evaluation 2.5 min, best val epoch 50.
- mAP50-95 on test_easy / test_hard / test_hidden:

| exp | all | knife |
|---|---|---|
| A real only | 0.713 / 0.752 / 0.598 | 0.339 / 0.535 / 0.288 |
| B + multiplicative | **0.770 / 0.777 / 0.625** | **0.489 / 0.587 / 0.352** |
| C + RWSC-Fusion | 0.727 / 0.760 / 0.600 | 0.357 / 0.538 / 0.314 |
| D + concat ablation | 0.744 / 0.768 / 0.595 | 0.407 / 0.561 / 0.306 |

- D mAP50: 0.855 / 0.888 / 0.729. Real test knives predicted as knife: 542 / 544 / 173 (A 440 / 521 / 168).
- Synthesis measures, C vs D: FID 23.53 vs 24.72, KID×1000 4.74 vs 6.44, background MAE 6.15 vs 12.32 (PSNR 28.5 vs 21.2 dB). Item saturation/value: knife 187/173 vs 173/157.
- Reading: the RWSC module gives better image-quality measures than plain concatenation, but this does not translate into better detection; differences between C and D (≤ 0.017) are within what a single seed can resolve. The simple multiplicative TIP is best on every test set.
- Figure with all methods: `runs/analysis/synthesis_side_by_side.jpg`; tables `runs/analysis/comparison.md`.

## 2026-10-24: Pairing file v2 (item-size fix); B, C, D rerun
- Fixed L-015 in `make_pairings` and regenerated `data/synth/pairings.csv` (seed 0; 3,000 samples, 1,000 per class, all 44 items, 3,000 distinct backgrounds). Item size now matches the target within ±2% for flipped and unflipped samples. 605 samples hit the 0.4–1.5× zoom limit; because of that, scissors stay below the real median (actual 150 px vs target 168 px; knife 163 vs 163, wrench 174 vs 182).
- Archived v1: `data/synth/pairings_v1_flipbug.csv`, `data/synth/*_v1/`, `runs/detect/expB_multiplicative_v1`, `expC_rwsc_v1`, `expD_concat_v1`, `runs/analysis_v1/`. The v1 results in the entries above stay valid as a record but are superseded by v2.
- Re-rendered `data/synth/multiplicative`, `rwsc`, `concat` from the v2 pairings (generators unchanged: `runs/rwsc/rwsc`, `runs/rwsc/concat`). Detector runs B → C → D started (about 5 h).

## 2026-10-25: Experiments B, C, D on pairing file v2 finished
- Runs (same settings as A, D-013; seed 0): `runs/detect/expB_multiplicative` (train 94.4 min, best val epoch 50), `expC_rwsc` (92.5 min, epoch 49), `expD_concat` (91.8 min, epoch 42); evaluation 2.5 min each. No errors.
- mAP50-95 on test_easy / test_hard / test_hidden (v1 in brackets, from `runs/analysis_v1/`):

| exp | all | knife |
|---|---|---|
| A real only | 0.713 / 0.752 / 0.598 | 0.339 / 0.535 / 0.288 |
| B + multiplicative | **0.778 / 0.780 / 0.616** (0.770 / 0.777 / 0.625) | **0.521 / 0.588 / 0.341** (0.489 / 0.587 / 0.352) |
| C + RWSC-Fusion | 0.731 / 0.760 / 0.599 (0.727 / 0.760 / 0.600) | 0.384 / 0.538 / 0.319 (0.357 / 0.538 / 0.314) |
| D + concat ablation | 0.752 / 0.776 / 0.611 (0.744 / 0.768 / 0.595) | 0.421 / 0.580 / 0.335 (0.407 / 0.561 / 0.306) |

- mAP50 test_easy / hard / hidden: A 0.827 / 0.877 / 0.727, B 0.898 / 0.901 / 0.743, C 0.839 / 0.876 / 0.721, D 0.864 / 0.895 / 0.750. (Corrected 2026-10-28: this line first listed the precision values by mistake.)
- Precision test_easy / hard / hidden: A 0.799 / 0.896 / 0.808, B 0.863 / 0.935 / 0.870, C 0.813 / 0.929 / 0.871, D 0.831 / 0.939 / 0.881.
- Val mAP50-95: A 0.879, B 0.894, C 0.891, D 0.891.
- Real test_easy knives (928) predicted as knife / scissors / missed (`scripts/knife_confusion.py`): A 440 / 112 / 375, B 652 / 48 / 228, C 508 / 40 / 380, D 548 / 77 / 302.
- Scissors on test_hidden drop below A for all three (B −0.006, C −0.031, D −0.016 mAP50-95); C recall on test_hidden falls 0.693 → 0.662.
- v1 → v2 changes are between −0.011 and +0.032 for the overall and knife numbers above, and between −0.030 and +0.032 over all per-class test numbers (corrected 2026-10-28; first logged as −0.010 to +0.032); they go both ways. This is a rough indication of how much single runs move; ranking B > D > C now holds on every test set (in v1, D was below C on test_hidden).
- Synthesis measures on v2 sets (`runs/analysis/`): FID / KID×1000 multiplicative 22.69 / 3.84, RWSC 23.60 / 4.72, concat 24.69 / 6.35; background MAE / PSNR outside the item RWSC 6.11 / 28.5 dB, concat 12.18 / 21.3 dB; knife saturation / value real 162 / 118, multiplicative 117 / 143, RWSC 187 / 176, concat 171 / 160. Essentially unchanged from v1. Figure regenerated: `runs/analysis/synthesis_side_by_side.jpg`.
- Conclusions unchanged: synthetic data helps mainly knives; multiplicative TIP is best; the RWSC module improves image measures over concat but not detection (L-015 resolved, L-016).

## 2026-10-28: Project summaries and report/presentation assets
- `summaries/` (12 files): project, repository structure, code and scripts, data, implementation, decisions, results, interpretation, limitations, history, reproduction commands, open items; `summaries/results/` holds copies of the comparison tables, FID/KID, background and style CSVs and the four run summaries.
- `scripts/make_report_assets.py` → `report_assets/` (421 files, about 68 MB; captions in `report_assets/README.md`). New figures not made before:
  - before/after images for every method: 15 samples (5 per class, spread over overlap density), full and zoomed, plus individual files;
  - the same item in four bags; contact sheets per method with labels; synthesis-protocol statistics;
  - item size real vs synthetic; PIDray examples with ground truth; background bag regions; excluded scans;
  - smoothed RWSC loss curves; loss-variant and background-preservation charts;
  - overlaid A–D training/validation curves; detector augmentation illustration;
  - overall and per-class bar charts, delta-vs-A heatmap, knife-confusion chart, FID/KID and FID-vs-gain, v1-vs-v2;
  - qualitative A–D detections on real test knives.
- Tables in md/csv/png (`report_assets/09_tables/`).
- Qualitative counts (`report_assets/08_qualitative_detections/LEGEND.txt`): 376 test images with a knife that A misses or misclassifies and B detects; 644 with a knife that none of A–D detects.
- Corrections to the 2026-10-25 entry: the "mAP50" line had listed precision values; the v1 → v2 change range was stated too narrowly. Both are fixed in place and marked.

## 2026-10-30: Midterm progress report written
- `scripts/make_midterm_report.py` → `docs/report/midterm_report.docx` (2.5 MB); `--pdf` also exports `midterm_report.pdf` through Microsoft Word. 6 pages, IEEE conference layout (US Letter, Times 10 pt, two 3.5 in columns), 6 figures, 8 tables, 9 references.
- Sections: introduction, related work, data, method (synthesis protocol, multiplicative TIP, RWSC-Fusion, concat ablation, detector), results (loss-weight fix, synthesis quality, detection, knife gap, run-to-run variation), discussion, status against the brief's requirements, limitations, plan to the final report.
- All numbers are the v2 single-seed results above and `report_assets/09_tables/`; figures from `report_assets/`. One new figure is built in the script: RWSC samples with the paper's loss weights vs λ_LL = 30 on the same six held-out triplets (L-016). The knife-confusion chart is given as a table because it is unreadable at column width.
- Author names and affiliation are placeholders (`[Author 1]` etc.) for the team to fill in.
- Update 2026-10-30: authors (Mohammad Mohammad 100069919, Osama Hussein 100069874, Damjan Veljanoski 100070132) and affiliation (College of Computing and Mathematical Sciences, Khalifa University) filled in via `AUTHORS` / `AFFILIATION` in `scripts/make_midterm_report.py`; report rebuilt, still 6 pages.
- Update 2026-10-30: course corrected to COSC 635 (Deep Learning System Design) in the report, `AGENTS.md`, `docs/project_overview.md`, `summaries/01_project.md` and `src/xray_tip/__init__.py` (previously given as ECCE 735 Advanced Computer Vision Paradigms). The brief's filename is unchanged. `docs/presentation/xray_tip_presentation.pptx` still says ECCE 735 (slide 1, layout footer, file properties).
- Added `python-docx==1.2.0` to `environment.yml`. Supersedes `docs/report/midterm_report_draft.md`.

## 2026-10-30: Presentation slides made
- `docs/presentation/xray_tip_presentation.pptx` (41 slides, 16:9, about 11 MB), with speaker notes on every slide. Built with pptxgenjs from `report_assets/` figures; formulas rendered with matplotlib mathtext. Checked by opening and exporting every slide in Microsoft PowerPoint.
- Sections: title and team; problem, TIP idea, why copy-paste fails, research question and A–D plan; dataset (lab scans, PIDray splits, the three classes, excluded scans); pipeline step by step (hand-labelling, cutouts, bag region, pairing file, multiplicative TIP, scanner style gap, RWSC-Fusion architecture, RWSC vs concat code, losses, λ_LL = 30 fix, synthesis results and quality); experiments (detector setup, metrics, one slide each for A–D, side-by-side, per class and knife confusion, qualitative, knife distribution shift, key findings); limitations (data; method and evaluation); future work.
- Code excerpts are shortened from `scripts/build_lab_library.py`, `src/xray_tip/synthesis.py` and `src/xray_tip/rwsc.py`. All numbers are the v2 single-seed results above.
- The generator script is not in the repository (it needs Node.js and pptxgenjs, which are not in `environment.yml`).
- Update 2026-10-30: 15-slide talk version `docs/presentation/xray_tip_presentation_short.pptx` (about 7 MB); the 41-slide deck is kept unchanged as the backup.
  - Slides: title; problem and idea; dataset; pipeline overview; steps 1–3; step 4 placement; step 5a multiplicative (B); step 5b RWSC-Fusion (C) and concat ablation (D); losses and λ_LL = 30; synthesis results; detector setup; results A–D; knives; limitations and future work; key findings and questions.
  - Formulas kept: multiplicative blending, plus the RWSC-Fusion paper's edge attention, γ/β modulation, L_LL, L_CSD, L_rec and total loss. The mAP, IoU, AP, FID, scale, YOLO-label and feathering formulas are dropped.
  - Internal D-/L- IDs removed from slides and speaker notes. This includes a "D-008" label inside `report_assets/06_detector_training/detector_augmentation_examples.jpg`: the deck uses a relabelled copy, and the asset itself is unchanged.
  - Course shown as COSC 635. The 41-slide deck still says ECCE 735.
  - Checked by exporting every slide from PowerPoint.

## 2026-10-30: Team and demo notebook sets
- `notebooks/team/` (14 notebooks, 00–13): all project code in pipeline order (overview/configs, lab library, PIDray conversion, synthesis protocol, RWSC-Fusion model, RWSC training + colour check, rendering, synthesis quality, detector + Experiment A, B–D, comparison, report figures, midterm report, archive of the unused automatic masks). Each function is preceded by a markdown explanation linked to the D-/L-entries.
  - Code cells are copied from `src/` and `scripts/` at generation time by `scripts/make_team_notebooks.py` (helpers in `scripts/nbgen.py`, `ast`-based), so they cannot drift from the source. The generator fails if any top-level function or class in `src/` or `scripts/` is not shown.
  - Slow or file-overwriting steps are off by default. With the defaults, outputs go only to `runs/notebooks/`, `runs/rwsc/nb_smoke/` (20-iteration RWSC smoke test) and `data/synth/nb_demo_*/` (6-image demo renders), all git-ignored.
  - Checked: `python scripts/make_team_notebooks.py --check` ran all 14 top to bottom without errors (outputs not saved); tracked files unchanged afterwards.
- `notebooks/demo/` (7 notebooks, 00–06): short one-example demos for presenting (whole pipeline on one sample; lab items; PIDray; synthesis; RWSC vs concat; detectors A–D on one real test image; results tables). They import the real code and write nothing. Generated and run with `python scripts/make_demo_notebooks.py --execute`; saved outputs included (7.4 MB). Metric tables shown match `summaries/07_results.md`.
  - Demo 00 and 05 default to `xray_easy06541.png` (test_easy), a knife that A misses and B, C and D detect, found by demo 05's search (seed 0). It is a picked example, labelled as such in the notebooks.
- `notebooks/exp_A_real_only.ipynb` is kept unchanged; its content is duplicated in team notebook 08.

## 2026-10-31: Explainer video of the whole project
- `video/xray_tip_explained.mp4` (git-ignored; 82.4 min, 1920×1080, 30 fps, AAC audio, 18 chapter markers, 261 MB): 3Blue1Brown-style explanation from zero background: X-ray physics (Beer–Lambert, transmissions multiply, dual energy, pseudo-colour, HSV), TIP methods, lab scans and JPEG handling (D-008), PIDray and splits (D-005), hand-drawn masks (D-012, D-016), pairing file and bag region (D-017, L-015), neural-network basics, RWSC-Fusion architecture and losses (including a derivation that the L_LL optimum is μ_fb = μ_f^w1·μ_b^w2), training and the recolouring failure (L-016), detector settings (D-011, D-013), metrics (IoU, AP, mAP50-95, FID/KID, PSNR), results A–D, interpretation, limitations, Meta-TIP, future work.
- Narration: `video/narration/ch00–ch17*.txt` (≈70,000 characters; full text in `video/script.md`), voiced with ElevenLabs `eleven_v4_turbo`, one request per beat (175 beats) by `video/tts.py`; about 15,300 credits used.
- Visuals: Manim 0.20.1 scenes in `video/scenes/`, synced to the narration beats; formulas via matplotlib mathtext because LaTeX is not installed. Real project images throughout: `report_assets/` figures plus demo images made by `video/prep_assets.py` from the project's own code (a hand-drawn polygon of scan07_i1, the `bag_mask` steps (asserted identical to `synthesis.bag_mask`), and pairing syn_00165 rendered by alpha, multiplicative, RWSC and concat).
- All numbers shown are the measured v2 results (`summaries/07_results.md`); nothing new was measured. Rebuild steps in `video/README.md`.
- Update (same day): added the slide content the first cut left out: code walkthroughs of `blend()`, `load_manual()`, the cutout step, `bag_mask()` and `RWSCModule.forward()` (verbatim, line by line); item reuse rates (≈53× knife, ≈59× scissors, 125× wrench); the 52 → 46 → 37 → 44 scan funnel; `synthesis_protocol_statistics.png`; `delta_vs_A_heatmap.png`; C's best easy-set scissors score (0.890) with the smallest knife gain; test_hidden knife outcomes (A 168 found / 279 missed of 502, B 189 / 264); L-011; a checklist of the course brief's requirements (SSIM and edge-based metrics, and the location/scale/overlap analysis, still open); slide 40's open question. Narration edits in `video/patch_narration_gaps.py`. Video now 90.9 min; about 2,550 more ElevenLabs credits used.

## 2026-10-31: Code walkthrough video (in progress)
- `video/code_walkthrough/`: a second, code-focused 3Blue1Brown-style video that explains every file line by line, voiced with ElevenLabs `eleven_v4_turbo` (voice XfNU2rGpBa01ckF309OY) through `tts_cw.py`, which uses character timestamps so code highlights follow the narration. `engine.py` renders code windows as PNGs (`codeimg.py`) plus side cards, formulas, diagrams (`widgets.py`) and project images; `check_cw.py` validates narration files; `produce.sh` voices and renders chapters.
- Written so far: parts 00-18 (`narration/*.txt`, about 4.7 h of narration): intro, Python, NumPy/OpenCV, environment and configs, build_lab_library, pidray, synthesis (4 parts), make_synthetic, PyTorch primer, rwsc.py (network, losses, data/inference), train_rwsc, eval_rwsc_colour, detector.py parts 1-2.
- Rendered: parts 00-11 (1080p30, `build/media/videos/chapters/1080p30/C*.mp4`); 12-18 were being voiced/rendered when work stopped. Parts 01-07 need a re-render with the final engine (`bash rerender.sh <chapters>`, list in `build/rerender_todo.txt`).
- Not done yet: parts 19-26 (detector.py part 3, run_detector/compare_runs/knife_confusion, analyze_synthesis, lab_masks, make_report_assets, make_midterm_report, notebook generators, final review/Q&A), and the final assembly script (mux + concat with chapter markers).
- ElevenLabs cost measured at about 0.22 credits per character.

## 2026-10-31: Code walkthrough video finished
- `video/code_walkthrough/code_walkthrough.mp4` (git-ignored): 5.50 h (19,816 s), 1920×1080, 30 fps, AAC audio, 27 chapter markers (parts 00-26), 1.1 GB. Completes the in-progress entry above.
- Covers every file line by line: Python/NumPy/OpenCV/PyTorch foundations, environment and configs, `build_lab_library.py`, `pidray.py`, all of `synthesis.py`, `make_synthetic.py`, `preview_synthetic.py`, all of `rwsc.py` (network, losses incl. the L_LL optimum derivation, data, Fuser), `train_rwsc.py`, `eval_rwsc_colour.py`, all of `detector.py` (incl. IoU/AP/mAP worked example), `run_detector.py`, `compare_runs.py`, `knife_confusion.py`, `analyze_synthesis.py` (FID/KID), `lab_masks.py`, `make_report_assets.py`, `make_midterm_report.py`, `nbgen.py` and the three notebook generators, then an end-to-end recap and a 16-question drill.
- Narration: 27 files in `video/code_walkthrough/narration/` (full text with on-screen directives in `video/code_walkthrough/script.md`), voiced with ElevenLabs `eleven_v4_turbo` via `tts_cw.py`, about 65,000 credits. Rebuild steps in `video/code_walkthrough/README.md`.
- Numbers shown are the measured values from `runs/`, `summaries/07_results.md` and `docs/`; parameter counts (RWSC 666,438; concat 408,198) were measured from `FusionNet` for the video. Two narration statements were corrected against `docs/decisions.md` (reasons for dropping automatic masks: halos and broken holes, L-010/D-012).

## 2026-10-31: Two-hour code walkthrough video
- `video/code_walkthrough/code_walkthrough_2h.mp4` (git-ignored): 2.42 h (8,700 s), 1920×1080, 30 fps, AAC audio, 15 chapter markers (00-14), 485 MB. A condensed version of the 5.5 h walkthrough: the key functions of every file line by line, the rest summarised, plus the same foundations, theory derivations (Beer–Lambert, L_LL optimum, IoU/AP/mAP, FID/KID) and question drill.
- Narration: 15 files in `video/code_walkthrough/narration_2h/` (≈123,000 characters; full text in `video/code_walkthrough/script_2h.md`). `tts_cw.py` now reuses the audio of any beat whose spoken text matches an already voiced beat: 73 of 203 beats were reused, and about 17,500 ElevenLabs credits were used (16,425 left this cycle).
- Tooling: `CW_SET=2h` switches `tts_cw.py`, `engine.py`, `check_cw.py`, `review_cw.py`, `build_cw.py` and `render_all.sh` to the two-hour set (`chapters_2h.py`). `engine.py` now re-lays out a side card when the code pane changes layout mid-beat (it was shrunk before); `check_cw.py` also checks `vars` cards. Rebuild steps in `video/code_walkthrough/README.md`.
- Correction found while writing: the 5.5 h video (part 7, `rls_bug`) says all four detectors were retrained after the flip-bug fix; per L-015 only B, C and D were re-rendered and retrained (A uses no synthetic data). The two-hour version states it correctly; the 5.5 h video was not re-rendered.

## 2026-10-31: Video directory kept out of git
- The whole `video/` directory (scripts, narration, renders) is now git-ignored at the user's request; the video files and rebuild steps referenced above exist only on the local machine. `.env` (ElevenLabs key) was already ignored.

## 2026-11-04: Midterm report checked for lost detail and corrected
- Read the 6-page PDF page by page: no text, table or figure was clipped. The problem was detail lost in compression, plus claims that did not match the code or the paper. Fixed in `scripts/make_midterm_report.py`; `docs/report/midterm_report.docx` rebuilt (4,175 to 6,471 words, 6 to 8 figures, 8 to 10 numbered tables, new Reproducibility section). `notebooks/team/12_midterm_report.ipynb` regenerated.
- **Corrected claims:**
  - Fig. 3 "held-out triplets" were training samples: `sample_grid` in `scripts/train_rwsc.py` draws from the current training batch.
  - "48 held-out triplets": `scripts/eval_rwsc_colour.py` uses a new seed (999) on the same item and background pools as training. Now "48 random triplets".
  - "The authors' model was trained on far more data": not supported by the paper (L-013 correction).
  - "All C-versus-D differences are below 0.02": the overall gaps are 0.022 / 0.016 / 0.012.
  - "Five loss variants in 1,500-iteration runs": four; the fifth row is the 12,000-iteration paper-weight run.
  - The 6.2 grey-level change (3 px, 48 triplets) was quoted beside the PSNR measured at 8 px over 300 pairings; now separated.
  - "Multiplicative items closest to real saturation for knife": false for knives (real 162, multiplicative 117, concat 171). Multiplicative is closest in value for all classes and in saturation for wrench and scissors.
- **Added, all from existing logs, tables, code and papers; nothing new was measured:** scan funnel 52 → 46 → 37 and item reuse rates; full bag-region and placement procedure; RWSC equations (EA, γ/β, L_LL, L_CSD, L_recon), all L-013 open choices, the pre-training loss check, bf16 timing and memory, inference blending; detector budget, run times and best epochs; the full per-class table (mAP@0.5:0.95, mAP@0.5, precision, recall); which gains clear the 0.02 level; hidden-set scissors precision and recall; counts of 376 and 644 knife images; first-round table and flip-bug details; fuller limitations; loss-curve figure (Fig. 4); qualitative detections (Fig. 8, built by `qualitative_figure`).
- `export_pdf` now also supports macOS through Word (not yet completed on this machine).
- **Not done:** `docs/report/midterm_report.pdf` is still the 2026-10-30 version. Word's Grant File Access prompt blocked the export, so page count and layout of the new DOCX are unchecked. Nothing was remeasured: `runs/` is not on this machine.
- **Same errors remain elsewhere (not changed):** `summaries/03_code_and_scripts.md`, `05_implementation.md`, `07_results.md` and `08_interpretation.md`, and in `docs/presentation/*.pptx`: slide 39 of the long deck (visible text and speaker notes) and the speaker notes of slide 14 of the short deck.
- Update (same day, at the user's request): loss values and the reasoning behind the settings added to the report.
  - New Table III, recorded loss values: paper-weight run start and final, final values of C, concat (approximate, read from the moving average in Fig. 4), the pre-training composite check and the colour diagnosis. The λ_LL = 30 total (30.32) is computed from its three logged terms. No per-iteration `losses.csv` is on this machine, and the losses of the 1,500-iteration variants were never recorded.
  - New "Why λ_LL = 30" text in Section V-A: L_LL is the only term constraining the colour of I_fb (L_CSD is hue-blind and L_recon acts only on the reconstructions; `losses` in `src/xray_tip/rwsc.py`); the gaps of 0.089 and 0.29 as a rough scale; what each variant did; why λ_bg stayed off; and the limits: coarse grid (1, 10, 30), nothing above 30 tested, no 1,500-iteration run with the paper's weights, selected only on the colour check, so no validation image, test image or detector result influenced it.
  - New Table II, design choices with their logged reasons. Later tables renumbered (12 numbered tables, 7,400 words approx.). `rich` now handles subscripts inside bold text.
  - λ_LL = 30 stays under Pending decisions (L-016); the report calls it provisional.
- Update (same day, at the user's request): full RWSC and loss equations added to report Section IV-C, checked against the paper (Eq. 8–9, 11–12, 14–18) and `src/xray_tip/rwsc.py`; now 17 numbered equations, with ε = 10^-4, 7×7 local means and the code's clamps. New derivation (own work, not a measurement): at the optimum L_LL^min = 1 − log[4μ_fμ_b / (μ_f² + μ_b²)²] for w1 = w2 = 1, ε → 0; checked numerically by grid search, minimum at μ_f·μ_b in all 8 test cases. It explains why measured L_LL stays near 1 and why values compare only on the same images. Table III gains the first crashed attempt (it. ≈450). Section V-B now gives the paper's non-overlap MAE 1.938 / PSNR 39.08 dB for scale.
- Update (same day, at the user's request): report trimmed from 11 to 8 pages, read from Word's status bar on macOS (compatibility mode); about 0.5 in spare on the last page. Kept: all loss values, the λ_LL reasoning, all 17 equations, the per-class table, every result number. Removed or reduced: per-class bar chart (Fig. 6, duplicated Table IX), the first-round table (now one sentence with the same numbers), the intro's contribution list, Table II rows already covered in the text (15 to 8 rows), status rows repeated in the plan, the L_recon panel of the loss figure (`loss_curves_figure`; values stay in Table III). Figs. 2, 3, 5 and 7 are smaller. Final count: 7 figures, 11 numbered tables. Most of the saving came from removing full-width floats that left column gaps.
- Update (same day): `docs/report/midterm_report.pdf` re-exported through Word on macOS and checked page by page: 8 pages, fonts embedded, about 1 in spare on the last page. This resolves the "Not done" item above. The first export attempts stopped at Word's Grant File Access prompt; this one ran without a prompt, so `export_pdf` may still show it on a machine that has not granted access.
- Update (same day, at the user's request): the same corrections carried into the other documents, so the "not changed" list above is resolved.
  - `summaries/` 03, 05, 07, 08, 09, 10: "held-out" triplets, five variants, knife saturation, and the paper-budget claim. `docs/limitations.md`: correction added to L-016 (L-013 already has one).
  - Code text: docstring of `scripts/eval_rwsc_colour.py`, labels in `scripts/make_report_assets.py`, text in `scripts/make_team_notebooks.py`; notebooks 05, 07, 11 and 12 regenerated.
  - `report_assets/05_rwsc_training/loss_variants_colour_fidelity.png` and `report_assets/09_tables/rwsc_loss_variants.*` regenerated for the title only. Their numbers are hardcoded in the script, so `runs/` was not needed. The matplotlib version on this machine may differ slightly in rendering.
  - `docs/presentation/xray_tip_presentation.pptx` slides 22, 23, 36, 39; `xray_tip_presentation_short.pptx` slides 9, 10, 14: text and speaker notes only, edited with python-pptx; a slide-by-slide comparison with the previous commit shows only these slides changed and all images are identical. Both decks now say ~0.02 for the inconclusive level, matching the report. Rendered slides were not checked in PowerPoint.
  - Left as historical record: older entries in this log, the L-008 and L-013 Impact lines (corrected by the 2026-11-04 notes) and `docs/report/midterm_report_draft.md`.

## 2026-11-21: Review of why the fusion models lose to multiplicative TIP; diagnostics
- Read the code, the logs and the RWSC-Fusion paper again and measured the existing v2 synthetic sets. Nothing was retrained and no detector was run.
- Check: 120 pairings per class (seed 0) of `data/synth/{multiplicative,rwsc,concat}` and 200 real PIDray train instances per class (instance masks). Script, table and figures: `runs/analysis/review_2026-11-21/` (`diag.py`, `diag_stats.csv`, `panel_<class>.jpg`; git-ignored, script not yet in `scripts/`). Numbers are preliminary.
- Knife pixels inside the item mask (mean saturation / mean value / share with V > 200 / high-frequency energy = mean |grey − Gaussian blur σ 1| in the mask interior):

| set | saturation | value | V > 200 | high-freq. |
|---|---|---|---|---|
| real PIDray train | 161 | 115 | 0.13 | 12.8 |
| multiplicative (B) | 121 | 141 | 0.20 | 6.9 |
| RWSC-Fusion (C) | 188 | 174 | 0.45 | 19.4 |
| concat (D) | 173 | 158 | 0.30 | 7.5 |

- RWSC-Fusion turns the item interior into a dot/stripe pattern: 45% of knife pixels are bright (V > 200) and the high-frequency energy is 2.8× that of the multiplicative composite; wrench 13.3 vs 6.0, scissors 14.8 vs 9.5. The concat model instead draws coloured outlines. Both damage the item's shape and contrast (L-017).
- Scanner gap as an exponent (L-003): multiplicative TIP with the item raised to a power k (`bag × item^k`, the paper's w1 in Eq. 12). Knife saturation / value / share with V < 40: k = 1: 121 / 141 / 0.07; k = 2: 143 / 115 / 0.12; k = 3: 162 / 97 / 0.20; real: 161 / 115 / 0.20. Wrench value / share with V < 40: k = 1: 96 / 0.16; k = 2.5: 53 / 0.60; real: 56 / 0.64. Scissors already match at k = 1 (value 163 vs 168). Real PIDray metal is near-black; lab metal is mid-blue.
- Recommendations from the review are under Pending decisions in `docs/decisions.md` (not decided).
- Wrote `docs/final_push_agent_brief.md`: phased task list for an agent (calibrated baseline B+, fusion-loss fixes, retrained C and D, seeds 0–2, the analyses the course brief still requires), with train-split image gates, per-job checks and stop conditions. Nothing in it has been run yet.
- Final deadline extended by the professor to 2026-12-01 (D-019); dates updated in `AGENTS.md`, `docs/project_overview.md`, `docs/final_push_agent_brief.md` (GPU cutoff now 2026-11-29 12:00), `summaries/01_project.md` and `summaries/12_open_items.md`.

## 2026-11-21: Final push started (brief phases 0–1): tooling, item calibration, B+ launched
- Working through `docs/final_push_agent_brief.md` (run ledger in its section 10). Approved decisions recorded as D-020 to D-023.
- Start-up checks (13:49): torch 2.11.0+cu128 with CUDA, GPU idle; `expB_multiplicative`, `expC_rwsc`, `expD_concat`, `runs/rwsc/rwsc`, `runs/rwsc/concat` have `status.txt` = done. `expA_real_only` has no `status.txt` (it was run from the notebook, which does not write one); its `summary.md`, `results.csv` and `test_metrics.csv` are complete.
- **Quality check** `scripts/check_synth_quality.py` (ported from the review's `diag.py`): item-region saturation, value, bright and dark shares, high-frequency energy, class panels, and gates G1–G3. With `--official-train` it reproduces the 2026-11-21 review table exactly (`runs/analysis/synth_quality_review.csv` against `review_2026-11-21/diag_stats.csv`, all 12 rows). By default the real reference now uses only our train split (no validation images, D-005), which changes the real knife row to saturation 162 / value 119 / V > 200 0.13 / high-frequency 12.3.
- **Detector seed**: `scripts/run_detector.py --seed N` (D-023); the value goes to `snapshot/overrides.json` and `summary.md`. Without the flag nothing changes.
- **Calibration fit** `scripts/fit_item_calibration.py` → `configs/calibration.yaml` (300 pairings and 300 real train-split instances per class, seed 0; `runs/analysis/calibration_fit.csv/.png`). Exponents R / G / B: knife 3.5 / 2.5 / 2.0, wrench 3.25 / 2.5 / 3.0, scissors 1.0 / 1.0 / 1.0. Wasserstein distance before → after (grey levels): knife 46.9 → 5.9, 38.9 → 11.1, 24.9 → 13.2; wrench 31.9 → 11.5, 42.5 → 10.5, 39.2 → 18.2; scissors unchanged (13.0, 16.3, 15.3). Scissors on the grid boundary investigated and kept at 1 (L-018).
- **Calibration in one place**: `calibrate_item` and `load_calibration` in `src/xray_tip/synthesis.py`; `place(..., calibration)` returns the calibrated item canvas; `scripts/make_synthetic.py render ... --calibration configs/calibration.yaml`. Without the option a 50-image render is byte-identical to `data/synth/multiplicative` (images and labels).
- **Set B+** `data/synth/multiplicative_cal`: 3,000 images, labels byte-identical to `data/synth/multiplicative/labels`. Item statistics (`runs/analysis/synth_quality_phase1.md`; saturation / value / V > 200 / V < 40 / high-frequency): knife real 162 / 119 / 0.13 / 0.19 / 12.3, B 121 / 141 / 0.20 / 0.07 / 6.9, B+ 172 / 108 / 0.06 / 0.15 / 4.8; wrench real 119 / 58 / 0.11 / 0.63 / 10.2, B 145 / 96 / 0.08 / 0.16 / 6.0, B+ 199 / 48 / 0.04 / 0.65 / 4.3; scissors B+ = B. Value and dark share move to the real numbers for knives and wrenches; wrench saturation moves away (L-018); the composites stay smoother than real items (high-frequency energy 4.8 vs 12.3 for knives).
- Viewed `runs/analysis/synth_quality_panel_{knife,wrench}_phase1.jpg` and `data/synth/multiplicative_cal/preview.jpg`: calibrated knives are dark blue and wrenches near-black, like the real PIDray examples in the same panels; boxes sit on the items. The v2 RWSC dot pattern and the concat outlines are plainly visible in the same panels.
- Gates on the v2 sets against the new reference (`runs/analysis/synth_quality_gates_phase1.csv`): RWSC v2 fails G1 for knife and wrench, G2 and G3 for all classes; concat v2 passes G1 and fails G2 and G3 for all classes. The reference itself fails G3 for wrench (saturation further from real than B, L-018).
- **B+ detector run** `runs/detect/expBp_multcal` started 14:01 (seed 0, settings unchanged; 916 batches of 16 = 14,650 training images).
- **Phase 2 code** (written while B+ trains): `losses` in `src/xray_tip/rwsc.py` gains `ll_windows`, `ll_eps`, `lam_grad` / `grad_eps` / `region_dilate` (log-gradient term), `csd` = global | masked | pointwise; `TripletDataset` takes the calibration; checkpoints store the exponents and `make_synthetic.py` refuses a render whose calibration differs from the checkpoint's; `scripts/train_rwsc.py` gets a flag for every option and no longer deletes an existing run unless `--overwrite` is given; `configs/rwsc.yaml` defaults reproduce v2. `scripts/eval_rwsc_colour.py` rewritten: per-checkpoint items (raw or calibrated), high-frequency energy and V > 200 share for output and reference, gates G4 and G5.
  - Implementation note: the log-gradient target is ∇log(I_f'·I_b + ε), not ∇[log(I_f' + ε) + log(I_b + ε)] as written in the brief. The two agree for ε → 0, and the first is exactly zero for the composite.
- **CPU loss check** `scripts/check_rwsc_losses.py` (16 calibrated triplets, seed 123): with the new options off, all terms equal a frozen copy of the v2 loss bit for bit. Composite / alpha paste / plain bag: L_LL (windows 1, 3, 7) 1.180 / 1.197 / 1.194; log-gradient 0.000 / 0.302 / 0.131; masked L_CSD 0.493 / 0.683 / 0.740; pointwise saturation 0.031 / 0.118 / 0.090. The composite is the exact minimum of the log-gradient term and the lowest candidate for the pointwise term, but **not** of the luminance loss, which scores a noisy composite lower (L-019), nor of the correlation forms, which are scale-invariant (L-017).
- Further tooling written while B+ trained: `scripts/check_run.py` (the brief's section-6 checks after every detector run, generator training and render, with exit code), `scripts/compare_seeds.py` + `configs/final_runs.yaml` (mean ± std over seeds and the reading rule), `scripts/analyze_fusion_metrics.py` (Q^AB/F, edge intensity, analysis by class / overlap / scale / location), `scripts/analyze_hidden_scissors.py`; `scripts/analyze_synthesis.py` gained `--tag`, a real-vs-real FID reference, SSIM for the background measure and extra panel columns; `FusionNet(ea=False)` / `--no-edge-attention` for the optional no-edge-attention ablation. Team notebooks regenerated with a new notebook 14 (coverage check passes; `--check` not yet run because it needs the GPU). The earlier analysis outputs were copied to `runs/analysis/archive_midterm_v2/` before any script rewrote them.

## 2026-11-21: Experiment B+ (real + calibrated multiplicative composites), seed 0
- Run `runs/detect/expBp_multcal` (D-022; settings identical to A–D, seed 0): 11,650 real + 3,000 composites from `data/synth/multiplicative_cal`. Training 94.2 min, evaluation 2.5 min, best val epoch 46 (val mAP50-95 0.892). `python scripts/check_run.py detector expBp_multcal`: all checks and canaries pass (val 0.892, wrench 0.927 / 0.917 on test_easy / test_hard).
- mAP50-95 on test_easy / test_hard / test_hidden (`runs/analysis/comparison.md`, single seed):

| exp | all | knife | wrench | scissors |
|---|---|---|---|---|
| A real only | 0.713 / 0.752 / 0.598 | 0.339 / 0.535 / 0.288 | 0.942 / 0.910 / 0.938 | 0.858 / 0.811 / 0.568 |
| B + multiplicative | 0.778 / 0.780 / 0.616 | 0.521 / 0.588 / 0.341 | 0.938 / 0.920 / 0.945 | 0.875 / 0.831 / 0.562 |
| B+ + calibrated multiplicative | 0.753 / 0.774 / 0.612 | 0.458 / 0.573 / 0.351 | 0.927 / 0.917 / 0.945 | 0.875 / 0.833 / 0.541 |

- B+ minus B: overall −0.025 / −0.006 / −0.004; knife −0.064 / −0.015 / +0.010; wrench −0.011 / −0.003 / 0.000. B+ is above A everywhere except wrench on test_easy (−0.015).
- Real test knives predicted as knife / scissors / missed (`scripts/knife_confusion.py`): test_easy A 440 / 112 / 375, B 652 / 48 / 228, B+ 596 / 44 / 288 (of 928); test_hard B 565 / 50 / 214, B+ 551 / 47 / 231; test_hidden B 189 / 49 / 264, B+ 190 / 60 / 252.
- Because B+ is clearly below B for knives on test_easy, the calibration was checked as the brief requires: exponents are in the expected range (knife 2.0–3.5, wrench 2.5–3.25); the calibrated knives match the real **train** statistics better than B (value 108 vs real 119, B 141; dark share 0.15 vs 0.19, B 0.07); labels are byte-identical to B's; the run passes every check. No defect found, so the result stands as a finding: making lab knives as dark as PIDray train knives does not help on the test knives, and on test_easy it helps less than the uncalibrated composite. Single seed; seeds 1 and 2 (D-023) decide whether the difference is supported.
- Noise-floor note: B and B+ contain byte-identical scissors images (k = 1, L-018), yet their scissors scores differ by up to 0.022 (test_hidden 0.562 vs 0.541). Differences of that size between conditions cannot be attributed to the images of that class.

## 2026-11-21: 1,500-iteration loss tests cannot show the dot pattern; tests rerun at 6,000 iterations
- The rewritten colour check reproduces the logged v2 numbers on the 48 check triplets (`rwsc`: outMAE 6.24, inside 31.22, R/G/B 0.97 / 1.05 / 0.96; `concat`: 12.17, 23.92), and adds: high-frequency energy inside the item 15.6 for RWSC v2 and 7.4 for concat v2 against 7.9 for the multiplicative reference; share of item pixels with V > 200 0.50 and 0.36 against 0.27.
- `t3_base` (v2 losses on calibrated items, 1,500 iterations, 6.7 min): outMAE 12.6, R/G/B 0.96 / 1.10 / 1.03, high-frequency energy 3.5 against 6.5 for the calibrated reference, bright share 0.158 against 0.161; the sample grid is smooth, with no dots.
- Checked the v2 short test for comparison: `t_ll30` (v2 settings, 1,500 iterations, 2026-10-24) has high-frequency energy 6.3 against 7.9 and bright share 0.277 against 0.266, so it shows **no dot pattern either**, although the same settings trained for 12,000 iterations give 15.6 and 0.50. In the v2 training samples (`runs/rwsc/rwsc/samples/`) the output is smooth at iteration 1,000 and visibly dotted at 2,000 and 3,000.
- Cause: the pattern needs about 2,000 iterations at a high learning rate to develop; a 1,500-iteration run with cosine decay ends before that. A 1,500-iteration test therefore cannot confirm or refute cause 2 of the brief, and this is also how v2 was selected on 2026-10-24 without the pattern being seen (L-016, L-017).
- Action: the 1,500-iteration chain was stopped after `t3_base` (`runs/rwsc/t3_ms` is an aborted partial run, marked in its `status.txt`). The same variants are run at 6,000 iterations (about 3,000 full-learning-rate iterations) as `t3L_base`, `t3L_ms`, `t3L_ms_grad` (λ_grad 10), `t3L_ms_grad_csdmask`, `t3L_ms_grad_csdpoint` (both with λ_bg 1), `t3L_ms_grad_eps6` (L_LL ε 10⁻⁶, L-019) and `t3L_noamp`, about 26 min each (47 min in fp32). Each is followed by the colour check and the gate check on 360 pairings rendered on the fly (`runs/analysis/t3/`). Started 15:51.

## 2026-11-21: Fusion-loss tests at 6,000 iterations, first six variants
- All on calibrated items, λ_LL 30, 25 min each; table of every variant: `runs/analysis/loss_tests.md/.csv` (`python scripts/summarise_loss_tests.py`). Reference = calibrated multiplicative composite. Colour check on 48 triplets (outMAE = raw output against the bag more than 3 px outside the item; R/G/B = channel means inside the item relative to the reference); item statistics on 360 pairings (saturation / value difference to the reference, grey levels).

| run | added to the v2 losses | outMAE | R / G / B | knife ΔS / ΔV | wrench ΔS / ΔV | scissors ΔS / ΔV | high-freq. / ref. |
|---|---|---|---|---|---|---|---|
| `t3L_base` | nothing | 7.3 | 0.97 / 1.06 / 1.02 | +33 / +15 | +26 / +14 | +47 / +22 | 1.29 |
| `t3L_ms` | luminance windows 1, 3, 7 | 5.5 | 0.97 / 1.11 / 1.01 | +24 / +10 | +20 / +17 | +32 / +12 | 0.95 |
| `t3L_ms_grad` | + log-gradient term (λ 10) | 5.8 | 0.93 / 1.08 / 1.01 | +14 / +4 | +13 / +4 | +13 / −2 | 1.05 |
| `t3L_ms_grad_csdmask` | + masked correlation L_CSD, λ_bg 1 | 5.2 | 0.92 / 1.11 / 1.01 | +15 / +5 | +18 / +6 | +12 / −1 | 1.04 |
| `t3L_ms_grad_csdpoint` | + pointwise saturation term, λ_bg 1 | 4.7 | 0.98 / 1.03 / 1.02 | +3 / +1 | −4 / +1 | +3 / −2 | 1.03 |
| `t3L_ms_grad_eps6` | windows + log-gradient, L_LL ε 10⁻⁶ | 5.7 | 0.91 / 1.06 / 0.99 | +15 / +1 | +15 / 0 | +15 / −4 | 1.00 |

- **Cause 2 of the brief is confirmed by retraining.** With the v2 losses (`t3L_base`) the items come out over-saturated (+26 to +47), brighter (+14 to +22) and with 1.3× the composite's high-frequency energy, and the share of bright pixels rises (knife 0.12 against 0.06, scissors 0.54 against 0.36). At 6,000 iterations this is milder than the full-length v2 (2.8×), in line with the pattern growing during training.
- What each term does: the pixel-level luminance windows remove the extra high-frequency energy (0.95); the log-gradient term brings value to the composite and halves the saturation error; both correlation forms of L_CSD leave saturation about 15 too high and shift the channels (G 1.08–1.11, R 0.91–0.93), the masked form no better than the global one; the pointwise form brings saturation and value within 4 grey levels for every class and the channel ratios to 0.98 / 1.03 / 1.02.
- L-019 confirmed by training: with ε 10⁻⁶ wrench value is 48 (reference 48) and its dark share 0.64 (0.65), against 52 and 0.61 with ε 10⁻⁴ in the otherwise identical `t3L_ms_grad`.
- Gates so far: G1 passes for every variant; G2 and G3's first condition (within 15 of the reference) pass for `t3L_ms_grad` and `t3L_ms_grad_csdpoint`; G5 passes only for the pointwise variant (and the base); **G4 (outMAE ≤ 3) fails for all** (4.7–7.3). G3's second condition (no further from real than set B) fails for wrench and scissors in every variant: for wrench the reference itself fails it (L-018), and for scissors set B's mean value is within 0.1 grey levels of real, so the condition demands |V − 163.4| ≤ 0.1; the candidates are at 159–162.
- G6 for `t3L_ms_grad` (sample grid `runs/rwsc/t3L_ms_grad/samples/iter_006000.jpg`, viewed): no dots, stripes, outlines or hue swaps; the output is hard to tell from the composite; white background areas are faintly off-white.
- Next (running since 18:24): the pointwise form with a stronger background term to address G4: `t3L_point_eps6_bg10`, `t3L_point_bg10`, `t3L_point_eps6_bg30`, then the fp32 control `t3L_noamp2`. `t3L_noamp` was stopped after a minute to run these first.

## 2026-11-21: Background-weight tests; v3 loss configuration chosen (D-024)
- Three more 6,000-iteration tests, all with luminance windows 1/3/7, log-gradient λ 10 and the pointwise saturation term (`runs/analysis/loss_tests.md`):

| run | λ_bg | L_LL ε | outMAE | R / G / B | knife ΔS / ΔV | wrench ΔS / ΔV | scissors ΔS / ΔV |
|---|---|---|---|---|---|---|---|
| `t3L_ms_grad_csdpoint` (above) | 1 | 10⁻⁴ | 4.66 | 0.98 / 1.03 / 1.02 | +3 / +1 | −4 / +1 | +3 / −2 |
| `t3L_point_bg10` | 10 | 10⁻⁴ | 3.27 | 0.98 / 1.03 / 1.02 | +2 / +2 | −4 / +1 | +4 / −2 |
| `t3L_point_eps6_bg10` | 10 | 10⁻⁶ | 3.23 | 0.96 / 1.02 / 1.00 | +5 / −1 | +5 / −2 | +3 / −5 |
| `t3L_point_eps6_bg30` | 30 | 10⁻⁶ | 3.06 | 0.94 / 1.01 / 0.99 | +5 / −1 | +5 / −1 | +4 / −6 |

- λ_bg 10 cuts the background error from 4.7 to 3.3 without moving the item statistics; λ_bg 30 gains another 0.2 while the red ratio falls to 0.94. With the pointwise and log-gradient terms on, ε 10⁻⁶ no longer improves the item statistics. All four pass G1, G2, G5 and the first condition of G3; none passes G4 (≤ 3) at 6,000 iterations.
- G6 for `t3L_point_eps6_bg10` (class panels in `runs/analysis/t3/`, viewed): fused items cannot be told from the calibrated composite at panel size; no dots, outlines or hue swaps.
- **Chosen configuration (D-024):** the settings of `t3L_point_bg10`, written to `configs/rwsc.yaml` (v2 settings kept in `configs/rwsc_v2.yaml`): windows 1/3/7, ε 10⁻⁴, λ_grad 10, pointwise saturation, λ_bg 10, λ_LL 30, calibrated items. It has the item statistics closest to the composite and the fewest changes among the variants that pass G1, G2, G3 (first condition) and G5. Correlation forms of L_CSD, which would be closer to the paper, fail G5 (and G3 for the masked form). L-016 and L-017 updated.
- **bf16 ruled out as a cause.** `t3L_noamp2` (v2 losses in fp32, 48.9 min) matches `t3L_base` (bf16, 25.1 min): knife saturation / value 206 / 122 against 205 / 122, bright share 0.125 against 0.122, high-frequency energy 7.7 against 7.7; wrench 225 / 62 against 225 / 62; scissors 157 / 185 against 155 / 185; outMAE 7.7 against 7.3. The over-saturation comes from the losses, not from the number format, so the generators stay in bf16.
- **Phase 3 started 20:30:** `python scripts/train_rwsc.py --name rwsc_v3`, then `--name concat_v3 --fusion concat` (12,000 iterations each), each followed by `check_run.py generator`, then the colour check, the renders `data/synth/rwsc_v3` and `concat_v3` (with `--calibration`), `check_run.py rendered`, the gates on all sets (`--tag v3`) and FID/KID with a real-vs-real reference (`--tag _v3`). One chained job that stops at the first failure.

## 2026-11-21: v3 generators trained, rendered and gated (Phase 3, first half)
- **Training** (settings of `configs/rwsc.yaml`, D-024; 12,000 iterations, seed 0, bf16): `runs/rwsc/rwsc_v3` 49.6 min (0.67M parameters), `runs/rwsc/concat_v3` 39.6 min (0.41M). `check_run.py generator`: all checks pass for both. Mean of the last 10% of iterations, RWSC / concat: L_LL 1.046 / 1.047, saturation term 0.051 / 0.052, log-gradient 0.060 / 0.077, background 0.0085 / 0.0113, reconstruction 0.035 / 0.016; no term rising over the last third. One full-length attempt per model.
- **Colour check** on 48 triplets (`runs/analysis/colour_check_v3.csv`; v2 on raw items, v3 on calibrated items, each against its own multiplicative reference):

| generator | outMAE | inside MAE | R / G / B | high-freq. (ref.) | V > 200 (ref.) |
|---|---|---|---|---|---|
| RWSC v2 | 6.24 | 31.2 | 0.97 / 1.05 / 0.96 | 15.6 (7.9) | 0.50 (0.27) |
| concat v2 | 12.17 | 23.9 | 0.97 / 1.05 / 0.98 | 7.4 (7.9) | 0.36 (0.27) |
| RWSC v3 | 2.17 | 3.9 | 1.00 / 1.04 / 1.02 | 6.9 (6.5) | 0.15 (0.16) |
| concat v3 | 3.15 | 3.5 | 1.01 / 1.03 / 1.01 | 6.7 (6.5) | 0.15 (0.16) |

- **Renders:** `data/synth/rwsc_v3` and `data/synth/concat_v3` (1.6 and 1.5 min, with `--calibration`). `check_run.py rendered`: 3,000 images, labels and meta rows; labels byte-identical to `data/synth/multiplicative`; image sizes equal; pixels more than 16 px from the item identical to the background on 300 sampled images.
- **Item statistics** on the rendered sets (`runs/analysis/synth_quality_v3.md`; saturation / value / V > 200 / high-frequency energy):

| class | real train | B | B+ (reference) | C v2 | D v2 | C3 | D3 |
|---|---|---|---|---|---|---|---|
| knife | 162 / 119 / 0.13 / 12.3 | 121 / 141 / 0.20 / 6.9 | 172 / 108 / 0.06 / 4.8 | 188 / 174 / 0.45 / 19.4 | 173 / 158 / 0.30 / 7.5 | 175 / 110 / 0.05 / 5.1 | 175 / 109 / 0.04 / 4.9 |
| wrench | 119 / 58 / 0.11 / 10.2 | 145 / 96 / 0.08 / 6.0 | 199 / 48 / 0.04 / 4.3 | 205 / 124 / 0.19 / 13.3 | 206 / 115 / 0.14 / 8.0 | 192 / 49 / 0.04 / 4.3 | 199 / 47 / 0.03 / 4.1 |
| scissors | 128 / 163 / 0.43 / 11.8 | 108 / 163 / 0.36 / 9.5 | 108 / 163 / 0.36 / 9.5 | 164 / 191 / 0.61 / 14.8 | 146 / 173 / 0.41 / 7.6 | 111 / 163 / 0.34 / 9.9 | 111 / 164 / 0.35 / 9.7 |

- **FID / KID×1000** against 3,000 real train crops (`runs/analysis/fid_kid_v3.csv`): real against a second, disjoint real set 13.93 / 0.00 ± 0.16; B 22.69 / 3.84; B+ 23.00 / 4.46; C v2 23.60 / 4.72; D v2 24.69 / 6.35; C3 22.97 / 4.46; D3 23.04 / 4.52. The first-round values are reproduced exactly. All synthetic sets sit about 9 FID points above the real-vs-real reference, and the differences between methods (at most 2.0) are small beside that gap.
- **Gates** (thresholds of brief section 5, fixed beforehand; knife / wrench / scissors where per class):

| gate | RWSC v2 | concat v2 | **RWSC v3** | **concat v3** |
|---|---|---|---|---|
| G1 high-frequency ≤ 1.3 × real | fail / fail / pass | pass | pass | pass |
| G2 bright share ≤ reference + 0.05 | fail | fail | pass | pass |
| G3a saturation and value within 15 of the reference | fail | fail | pass | pass |
| G3b no further from real than B | fail | fail | pass / fail / fail | pass / fail / fail |
| G4 outMAE ≤ 3 | 6.24 fail | 12.17 fail | 2.17 pass | 3.15 **fail** |
| G5 channel ratios 0.93–1.07 | pass | pass | pass | pass |
| G6 visual | fail (dots) | fail (outlines) | pass | pass |
| G7 FID ≤ reference + 1.5 | n/a | n/a | 22.97 pass | 23.04 pass |

- G6 as seen: `runs/rwsc/rwsc_v3/samples/iter_012000.jpg` and `runs/analysis/synth_quality_panel_knife_v3.jpg`: the v3 outputs cannot be told from the calibrated composite at this size; item shape fully visible, no dot or stripe pattern, no coloured outlines, no hue swaps, bag unchanged. In the same panel the v2 RWSC knives are dotted and the v2 concat knives have orange and blue outlines.
- **Gates not met (recorded, not relaxed; L-020):** G3b for wrench cannot be met (the reference fails it, L-018); G3b for scissors is missed by 0.04 grey levels for C3 (value 163.50 against real 163.45; B is at 163.46, so the condition allows a distance of 0.01) and by 0.4 for D3; G4 is missed by concat v3 (3.15 against 3.0). The G4 pixels are replaced by the original bag when a set is rendered, so the D3 training images are not affected.
- The outcome expected in the brief (C3 ≈ calibrated composite) holds at image level: the network now reproduces the B+ composite to within about 4 grey levels inside the item.
- **Detector queue started 22:07** (one chained job with `check_run.py detector` after each run, stops at the first failure): `expC_rwsc_v3`, `expD_concat_v3` (seed 0), then seeds 1 and 2 in the order C3, B, A, B+, D3 (`<run>_s1`, `<run>_s2`); 12 runs, about 19.5 h.

## 2026-11-21: Synthesis analyses the course brief requires (Phase 5), on all six sets
- Run on the CPU while the detectors train; first-round files untouched (`--tag _v3`). Sets: B `multiplicative`, B+ `multiplicative_cal`, C v2 `rwsc`, D v2 `concat`, C3 `rwsc_v3`, D3 `concat_v3`.
- **PSNR / SSIM / MAE of the raw network output against the bag more than 8 px outside the item** (300 pairings, `runs/analysis/background_preservation_v3.csv`; SSIM with the standard 11×11 Gaussian window):

| generator | MAE | PSNR (dB) | SSIM |
|---|---|---|---|
| RWSC v2 | 6.11 | 28.54 | 0.828 |
| concat v2 | 12.18 | 21.30 | 0.754 |
| RWSC v3 | 2.02 | 37.17 | 0.988 |
| concat v3 | 3.01 | 34.33 | 0.976 |

  The paper's Table 1 reports MAE 1.938 and PSNR 39.08 dB for its model (2.091 and 38.40 without edge attention). The v2 rows reproduce the first-round values (6.11 / 28.5 and 12.18 / 21.3). With both loss versions the RWSC module preserves the background better than concatenation.
- **Edge-based fusion metrics** on the crop around the item, 3,000 images per set (`python scripts/analyze_fusion_metrics.py ...` → `runs/analysis/fusion_metrics_by_set.csv/.md`): Q^AB/F (Xydeas–Petrović; sources = the item the method was given and the bag) / edge intensity:

| set | all | knife | wrench | scissors |
|---|---|---|---|---|
| B | 0.803 / 95.1 | 0.826 / 89.6 | 0.775 / 100.8 | 0.806 / 94.8 |
| B+ | 0.775 / 97.8 | 0.771 / 93.4 | 0.749 / 105.2 | 0.806 / 94.8 |
| C v2 | 0.739 / 96.7 | 0.760 / 93.1 | 0.728 / 101.1 | 0.728 / 95.9 |
| D v2 | 0.757 / 97.9 | 0.775 / 93.1 | 0.751 / 103.9 | 0.746 / 96.8 |
| C3 | 0.778 / 97.6 | 0.772 / 93.2 | 0.758 / 104.7 | 0.803 / 94.9 |
| D3 | 0.776 / 97.2 | 0.772 / 92.9 | 0.760 / 104.2 | 0.796 / 94.4 |

  The v3 networks preserve source edges as well as the calibrated composite they are trained toward (0.778 and 0.776 against 0.775) and better than v2 (0.739, 0.757). B and B+ are scored against different item sources (raw and calibrated), so their values are not a ranking of the two; calibrated metal is near-black, which leaves fewer of the bag's edges visible under the item. For scale only: the paper's Table 2 gives Q^AB/F 0.647 and edge intensity 81.4 for its model on whole images of its own data.
- **Analysis by class, overlap, scale and location** (`runs/analysis/fusion_metrics_binned.md/.csv/.png`, examples `fusion_metrics_bin_examples.jpg`; terciles over the 3,000 pairings: overlap density ≤ 0.288 / > 0.423, item long side ≤ 144 / > 187 px; 2,550 item centres in the inner half of the bag region and 450 in the outer half, because 90% of each item must lie on the bag):
  - Q^AB/F falls with overlap for every method (B 0.823 → 0.782, C3 0.812 → 0.742, C v2 0.750 → 0.729): edges are harder to keep over dense contents. Size and location change it by at most 0.014.
  - The v2 RWSC dot pattern is present in every bin (high-frequency energy 14.2–17.0 against 6.1–7.6 for B+); v3 stays within 0.5 of B+ in every bin (5.8–7.8).
  - Bright share and value follow the bag: over dense contents the item region is darker for all methods (value 84–86 for B+, C3, D3 at high overlap against 126–128 at low overlap).
  - Example figure viewed: in all 11 bins C3 and D3 look like B+; C v2 is dotted and D v2 has coloured outlines in every bin.
- **Style comparison** regenerated (`runs/analysis/style_comparison_v3.png/.csv`, 300 images per class and set; saturation / value): knife real 162 / 118, B 117 / 143, B+ 167 / 110, C v2 187 / 176, D v2 171 / 160, C3 172 / 112, D3 172 / 110; wrench real 113 / 55, B 141 / 96, B+ 196 / 48, C3 190 / 48, D3 199 / 46; scissors real 126 / 165, B = B+ 111 / 162, C3 114 / 162, D3 114 / 162.
- **Side-by-side panel** `runs/analysis/synthesis_side_by_side_v3.jpg` (bag, alpha paste, B, B+, C v2, C3, D3; same six pairings as the first-round figure), viewed: C3 and D3 match B+; C v2 shows the green outlines and dots.
- FID/KID and the real-vs-real reference are in the previous entry. The scissors analysis on test_hidden waits for the final detector runs.

## 2026-11-21: Experiment C3 (real + RWSC-Fusion v3), seed 0
- Run `runs/detect/expC_rwsc_v3` (settings identical to A–D, seed 0; 11,650 real + 3,000 images of `data/synth/rwsc_v3`): 105.1 min including evaluation, finished 23:51. `check_run.py detector`: all checks and canaries pass (val mAP50-95 0.891, wrench 0.943 / 0.922).
- mAP50-95 on test_easy / test_hard / test_hidden, seed 0 (`runs/analysis/comparison.md`):

| exp | all | knife |
|---|---|---|
| A real only | 0.713 / 0.752 / 0.598 | 0.339 / 0.535 / 0.288 |
| B + multiplicative | 0.778 / 0.780 / 0.616 | 0.521 / 0.588 / 0.341 |
| B+ + calibrated multiplicative | 0.753 / 0.774 / 0.612 | 0.458 / 0.573 / 0.351 |
| C v2 + RWSC-Fusion (first version) | 0.731 / 0.760 / 0.599 | 0.384 / 0.538 / 0.319 |
| C3 + RWSC-Fusion v3 | 0.765 / 0.776 / 0.610 | 0.465 / 0.572 / 0.354 |

- C3 minus C v2: +0.034 / +0.016 / +0.011 overall, +0.081 / +0.034 / +0.035 for knives. C3 minus B+: +0.012 / +0.002 / −0.002: the network trained toward the calibrated composite gives a detector on par with the composite itself, the outcome the brief expected if the loss fixes worked. C3 minus B: −0.013 / −0.004 / −0.006. All single seed; seeds 1 and 2 are queued.

## 2026-11-22: Optional item prepared: noise-matched calibrated composite (brief Phase 7, not yet a detector condition)
- Prepared on the CPU while the detector queue runs; no detector run and no decision yet.
- New blend method `multiplicative_noise` in `src/xray_tip/synthesis.py`: the calibrated multiplicative composite plus the part of the bag's fine-scale layer that the multiplication removed, `bag·t + (1 − t)·(bag − blur_σ1(bag))` with `t = item/255`. Reason: multiplying attenuates the bag's speckle under a dense item, so composites are smoother there than real scans.
- Rendered `data/synth/multnoise_cal` (`python scripts/make_synthetic.py render multiplicative_noise --calibration configs/calibration.yaml --out multnoise_cal`); `check_run.py rendered` passes (labels byte-identical, background untouched).
- Item statistics (`runs/analysis/synth_quality_noise.md`; saturation / value / V > 200 / V < 40 / high-frequency energy): knife 177 / 114 / 0.07 / 0.12 / 8.1 (B+ 172 / 108 / 0.06 / 0.15 / 4.8; real 162 / 119 / 0.13 / 0.19 / 12.3); wrench 190 / 59 / 0.04 / 0.50 / 7.7 (B+ 199 / 48 / 0.04 / 0.65 / 4.3; real 119 / 58 / 0.11 / 0.63 / 10.2); scissors 113 / 166 / 0.38 / 0.06 / 10.7 (B+ 108 / 163 / 0.36 / 0.06 / 9.5; real 128 / 163 / 0.43 / 0.12 / 11.8). High-frequency energy moves about halfway to real; G1, G2 and G3's first condition pass for all classes. Wrench value now equals the real value, but the share of near-black pixels falls to 0.50 (real 0.63) because the added layer lifts black pixels.
- Panel viewed (`runs/analysis/synth_quality_panel_wrench_noise.jpg`): the items keep their shape and darkness and show the grain of the surrounding bag. FID needs the GPU and is pending.

## 2026-11-22: Experiment D3 (real + concat ablation v3), seed 0; seed runs started
- Run `runs/detect/expD_concat_v3` (settings identical to A–D, seed 0; 11,650 real + 3,000 images of `data/synth/concat_v3`): 97.8 min including evaluation, finished 01:29. `check_run.py detector`: all checks and canaries pass.
- mAP50-95 on test_easy / test_hard / test_hidden, seed 0 (`runs/analysis/comparison.md`; `python scripts/compare_runs.py expA_real_only expB_multiplicative expBp_multcal expC_rwsc expD_concat expC_rwsc_v3 expD_concat_v3`):

| exp | all | knife | wrench | scissors |
|---|---|---|---|---|
| A real only | 0.713 / 0.752 / 0.598 | 0.339 / 0.535 / 0.288 | 0.942 / 0.910 / 0.938 | 0.858 / 0.811 / 0.568 |
| B + multiplicative | 0.778 / 0.780 / 0.616 | 0.521 / 0.588 / 0.341 | 0.938 / 0.920 / 0.945 | 0.875 / 0.831 / 0.562 |
| B+ + calibrated multiplicative | 0.753 / 0.774 / 0.612 | 0.458 / 0.573 / 0.351 | 0.927 / 0.917 / 0.945 | 0.875 / 0.833 / 0.541 |
| C v2 (first version) | 0.731 / 0.760 / 0.599 | 0.384 / 0.538 / 0.319 | 0.919 / 0.915 / 0.941 | 0.890 / 0.825 / 0.537 |
| D v2 (first version) | 0.752 / 0.776 / 0.611 | 0.421 / 0.580 / 0.335 | 0.950 / 0.920 / 0.946 | 0.887 / 0.827 / 0.552 |
| C3 + RWSC-Fusion v3 | 0.765 / 0.776 / 0.610 | 0.465 / 0.572 / 0.354 | 0.943 / 0.922 / 0.930 | 0.886 / 0.835 / 0.546 |
| D3 + concat v3 | 0.755 / 0.772 / 0.616 | 0.450 / 0.570 / 0.346 | 0.939 / 0.915 / 0.933 | 0.878 / 0.830 / 0.570 |

- At seed 0, B+, C3 and D3 lie within 0.012 of each other overall on every test set, above A everywhere and below B on test_easy (by 0.013 to 0.025). C3 minus D3: +0.009 / +0.004 / −0.007.
- Real test knives predicted as knife / scissors / missed (`scripts/knife_confusion.py`): test_easy (928) A 440 / 112 / 375, B 652 / 48 / 228, B+ 596 / 44 / 288, C v2 508 / 40 / 380, D v2 548 / 77 / 302, C3 608 / 39 / 281, D3 570 / 52 / 306; test_hard (829) knife: A 521, B 565, B+ 551, C v2 515, D v2 544, C3 544, D3 541; test_hidden (502) knife: A 168, B 189, B+ 190, C v2 178, D v2 181, C3 196, D3 182.
- **Failed launch (my queue script, no project code):** the first seed run `expC_rwsc_v3_s1` stopped after 6 s at 01:29 with `FileNotFoundError: '1/rwsc_v3/data.yaml'`. Cause: in the PowerShell queue script the loop variable `$s` replaced the path variable `$S` (PowerShell variable names are case-insensitive). Nothing had trained. The empty run directory is kept as `runs/detect/expC_rwsc_v3_s1_failed_launch`; the queue was restarted at 01:30 with distinct variable names and a check that the data file exists. No earlier job used that script form with a seed loop, so no earlier result is affected.
- **Seed runs started 01:30** (D-023): `--seed 1` and `--seed 2` for C3, B, A, B+, D3 in that order, `check_run.py detector <run> --seed0 <seed-0 run>` after each; about 16 h. First run confirmed: `snapshot/overrides.json` = seed 1, 14,650 training images, data `data/synth/rwsc_v3`.

## 2026-11-22: Seeds 1 and 2 finished; final comparison over three seeds (Phase 4)
- Ten runs, 01:30 to 17:04, all with `check_run.py detector <run> --seed0 <seed-0 run>` = all checks and canaries passed (validation mAP50-95 0.879–0.896, wrench ≥ 0.917 on test_easy and ≥ 0.905 on test_hard, every overall test number within 0.032 of its seed-0 run; the largest move is A seed 2 on test_hidden): `expC_rwsc_v3_s1/_s2` (97.0, 96.8 min), `expB_multiplicative_s1/_s2` (96.8, 96.5), `expA_real_only_s1/_s2` (76.7, 77.0), `expBp_multcal_s1/_s2` (103.6, 96.3), `expD_concat_v3_s1/_s2` (96.5, 96.6). Only the detector seed differs from the seed-0 runs (`snapshot/overrides.json`); settings, data and synthetic sets are unchanged (D-023).
- **Final table** (`python scripts/compare_seeds.py` → `runs/analysis/seeds_comparison.md`, `seeds_summary.csv`, `seeds_pairs.csv`, `seeds_mAP50-95.png`; run lists in `configs/final_runs.yaml`). mAP50-95, mean ± sample standard deviation over seeds 0, 1, 2; C v2 and D v2 are the first-version generators with one seed:

| condition | test_easy all | test_hard all | test_hidden all | test_easy knife | test_hard knife | test_hidden knife |
|---|---|---|---|---|---|---|
| A real only | 0.704 ± 0.010 | 0.753 ± 0.003 | 0.609 ± 0.018 | 0.308 ± 0.029 | 0.534 ± 0.005 | 0.322 ± 0.036 |
| B + multiplicative | 0.767 ± 0.013 | 0.775 ± 0.005 | 0.627 ± 0.017 | 0.490 ± 0.029 | 0.575 ± 0.014 | 0.356 ± 0.031 |
| B+ + calibrated multiplicative | 0.752 ± 0.005 | 0.770 ± 0.004 | 0.612 ± 0.011 | 0.443 ± 0.026 | 0.561 ± 0.010 | 0.342 ± 0.027 |
| C3 + RWSC-Fusion v3 | 0.769 ± 0.009 | 0.777 ± 0.006 | 0.618 ± 0.007 | 0.489 ± 0.021 | 0.580 ± 0.015 | 0.348 ± 0.011 |
| D3 + concat v3 | 0.751 ± 0.010 | 0.768 ± 0.007 | 0.611 ± 0.005 | 0.437 ± 0.035 | 0.555 ± 0.021 | 0.335 ± 0.019 |
| C v2 (1 seed) | 0.731 | 0.759 | 0.599 | 0.384 | 0.538 | 0.319 |
| D v2 (1 seed) | 0.752 | 0.775 | 0.611 | 0.421 | 0.580 | 0.335 |

- Per-seed overall values (seed 0 / 1 / 2): test_easy A 0.713 / 0.693 / 0.706, B 0.778 / 0.753 / 0.771, B+ 0.753 / 0.756 / 0.746, C3 0.765 / 0.764 / 0.779, D3 0.755 / 0.758 / 0.740; test_hard A 0.752 / 0.757 / 0.751, B 0.780 / 0.771 / 0.774, B+ 0.774 / 0.766 / 0.770, C3 0.776 / 0.783 / 0.771, D3 0.772 / 0.771 / 0.760; test_hidden A 0.598 / 0.599 / 0.630, B 0.616 / 0.618 / 0.646, B+ 0.612 / 0.602 / 0.623, C3 0.610 / 0.623 / 0.622, D3 0.616 / 0.608 / 0.608.
- Other metrics, all classes, test_easy / test_hard / test_hidden: mAP50 A 0.816 / 0.876 / 0.737, B 0.886 / 0.896 / 0.749, B+ 0.873 / 0.891 / 0.736, C3 0.887 / 0.896 / 0.746, D3 0.864 / 0.886 / 0.736; precision A 0.780 / 0.903 / 0.835, B 0.852 / 0.929 / 0.873, B+ 0.842 / 0.924 / 0.876, C3 0.861 / 0.921 / 0.860, D3 0.838 / 0.922 / 0.879; recall A 0.783 / 0.819 / 0.698, B 0.845 / 0.840 / 0.701, B+ 0.834 / 0.835 / 0.697, C3 0.850 / 0.842 / 0.711, D3 0.832 / 0.833 / 0.687. Knife recall on test_easy: A 0.387 ± 0.018, B 0.578 ± 0.033, B+ 0.548 ± 0.052, C3 0.590 ± 0.018, D3 0.544 ± 0.030.
- Wrench is 0.933–0.946 on test_easy, 0.909–0.919 on test_hard and 0.935–0.945 on test_hidden for every condition; scissors 0.857–0.882, 0.818–0.832 and 0.554–0.579.
- **Reading rule** (D-023): a difference is called supported only if the three-seed ranges do not overlap, otherwise inconclusive. Per pair, of 12 cells (3 test sets × all / knife / wrench / scissors), mAP50-95:
  - **A vs every synthetic condition: supported on test_easy and test_hard overall** for B (+0.063, +0.021), B+ (+0.048, +0.016), C3 (+0.066, +0.023), D3 (+0.047, +0.014), and for knives on test_easy (+0.129 to +0.183) and, except D3, on test_hard. **Nothing is supported on test_hidden** for any pair.
  - **B vs B+ (the calibration):** supported only for knife on test_easy, where B is higher (0.463–0.521 against 0.414–0.458, −0.047), and for scissors on test_easy (−0.008); 10 cells inconclusive. The calibration does not help and costs knife accuracy on test_easy.
  - **B+ vs C3 (the network):** C3 higher on test_easy overall (0.764–0.779 against 0.746–0.756, +0.018), knife (+0.046) and scissors (+0.012); 9 cells inconclusive.
  - **C3 vs D3 (the RWSC module):** C3 higher on test_easy overall (+0.018) and knife (+0.052) and on test_hard knife (+0.025); 9 cells inconclusive.
  - **B vs C3:** no cell supported; the means differ by at most 0.009 overall.
- Cautions for the reading: (1) with three seeds per condition, two identical conditions give non-overlapping ranges by chance in 10% of comparisons, so a single supported cell is weak evidence (L-021); (2) B and B+ contain byte-identical scissors images (L-018), yet the rule calls their scissors difference on test_easy supported (0.875–0.881 against 0.864–0.875), which is either an indirect effect of the changed knife and wrench images or such a chance result; (3) C3's images differ from B+'s by only 5.0 grey levels on average inside the item and 1.1 in a 6-px ring around it, with no brightness offset (`python scripts/compare_sets_pixelwise.py multiplicative_cal rwsc_v3 concat_v3` → `runs/analysis/pixelwise_vs_multiplicative_cal.csv`; D3: 4.9 and 1.7), so the C3-over-B+ gain on test_easy has no obvious cause in the images.
- Against the first versions: C3 is above the single C v2 run by 0.038 / 0.018 / 0.019 in the mean (C v2's values lie below all three C3 seeds on test_easy and test_hard); D3's mean is within 0.001 of the single D v2 run on test_easy and test_hidden and 0.007 below it on test_hard, all inside D3's seed range.
- **Scissors on test_hidden** (the first round's worry, L-012 / 2026-10-25): over three seeds A 0.564 ± 0.022, B 0.579 ± 0.018, B+ 0.554 ± 0.012, C3 0.571 ± 0.022, D3 0.557 ± 0.020; all ranges overlap. A's own seeds span 0.541–0.584, so the single-seed drops of 0.006–0.031 seen on 2026-10-25 were within seed variation. Seed-0 counts (`python scripts/analyze_hidden_scissors.py expA_real_only expB_multiplicative expBp_multcal expC_rwsc_v3 expD_concat_v3` → `runs/analysis/hidden_scissors.md`): of 503 real scissors, found by A 458, B 464, B+ 454, C3 442, D3 455; the scissors a synthetic run loses relative to A sit in darker box regions (median darkness 0.55–0.58 against 0.49 for all) and are slightly smaller (138–158 px against 158 px); 12 are found by no run.
- **Failed launch** of the first seed run is in the previous entry; no other job failed.

## 2026-11-22: Optional items (brief Phase 7): no-edge-attention ablation and noise-matched composite, image-level results
- Started after every job of phases 1–4 had finished; documentation for the final results was written in parallel on the CPU.
- **No-edge-attention ablation** (D-006 lists it): `python scripts/train_rwsc.py --name rwsc_v3_noea --no-edge-attention` (v3 settings, the EA module replaced by identity; same 0.67M parameters since the module has none). 44.3 min; `check_run.py generator` passes. Rendered `data/synth/rwsc_v3_noea` (render check passes).
  - With / without edge attention: colour check outMAE 2.17 / 2.12, inside MAE 3.86 / 3.73, R/G/B 1.00 / 1.04 / 1.02 for both; background more than 8 px outside the item MAE 2.02 / 1.97, PSNR 37.17 / 37.32 dB, SSIM 0.988 / 0.989 (`runs/analysis/background_preservation_v3.csv`); FID 22.97 / 22.96; knife saturation / value / high-frequency energy 175 / 110 / 5.1 against 174 / 110 / 5.1. Same gate results as RWSC v3 (`runs/analysis/synth_quality_phase7.md`).
  - Edge attention makes no measurable difference to the images in our reimplementation. The paper reports a gain from it (MAE 2.091 → 1.938, PSNR 38.40 → 39.08 dB); ours goes 1.97 → 2.02 and 37.32 → 37.17 dB, the other way and within what one training run can resolve.
- **Noise-matched calibrated composite** `data/synth/multnoise_cal` (prepared earlier today): FID 22.02 and KID×1000 3.43 ± 0.49 (`runs/analysis/fid_kid_phase7.csv`), against 23.00 / 4.46 for B+, 22.97 / 4.46 for C3 and 22.69 / 3.84 for B: the lowest FID of all sets. It passes the same gates as B+. By the brief's rule (judge by the gates and FID before any detector run) it qualifies for a detector run.
- **Detector runs started 17:53** (seed 0, settings unchanged, `check_run.py detector` after each): `expE_rwsc_v3_noea` and `expF_multnoise_cal`.

## 2026-11-22: Optional condition E (C3 without edge attention), detector seed 0
- Run `runs/detect/expE_rwsc_v3_noea` (seed 0; 11,650 real + 3,000 images of `data/synth/rwsc_v3_noea`): 96.9 min, finished 19:30; all checks and canaries pass.
- mAP50-95 all / knife: test_easy 0.752 / 0.457, test_hard 0.771 / 0.565, test_hidden 0.619 / 0.354. C3's three seeds: 0.764–0.779 / 0.465–0.506, 0.771–0.783 / 0.570–0.598, 0.610–0.623 / 0.336–0.355.
- One seed, so no verdict under the reading rule. Two things can be said: (1) removing edge attention does not change the images measurably (previous entry), and the detector result lies inside the cloud of the other calibrated conditions (B+ 0.746–0.756, D3 0.740–0.758 on test_easy); (2) this run is below every C3 seed on test_easy although its training images are, by every measure we have, the same as C3's. A different generator instance can therefore move the detector by about as much as the gaps on which C3 was called better than B+ and D3 (0.018). The generators were each trained once (L-008), so those two supported differences may reflect the particular `rwsc_v3` instance rather than the method.

## 2026-11-22: Optional condition F (noise-matched calibrated composite), detector seed 0; adversarial attempt 1 started
- Run `runs/detect/expF_multnoise_cal` (seed 0; 11,650 real + 3,000 images of `data/synth/multnoise_cal`): 97.0 min, finished 21:07; all checks and canaries pass.
- mAP50-95 all / knife: test_easy 0.762 / 0.492, test_hard 0.774 / 0.571, test_hidden 0.588 / 0.291. For comparison, B+ (same items without the added noise layer) over three seeds: 0.746–0.756 / 0.414–0.458, 0.766–0.774 / 0.555–0.573, 0.602–0.623 / 0.312–0.364; A: test_hidden 0.598–0.630 / 0.288–0.361.
- One seed, so no verdict. It is above every B+ seed on test_easy and below every B+ seed on test_hidden (and below A's seed range there, though inside the 0.04 canary); test_hard is inside B+'s range. The lower FID (22.02 against 23.00) did not translate into a uniformly better detector.
- **Adversarial style term** (last optional item; cap of two training attempts): code added on 2026-11-22 (`PatchDiscriminator`, `RealItemDataset`, `adversarial_losses` in `src/xray_tip/rwsc.py`; `scripts/train_rwsc.py --lambda-adv --adv-start`; off by default). Real side: 256×256 crops around real knives, wrenches and scissors from 9,232 images of our train split, with their instance masks; least-squares GAN loss counted only on cells that contain item pixels; the discriminator sees about 38×38 pixels per score. A 120-iteration smoke test ran without error (`runs/rwsc/adv_smoke`). **Attempt 1** started 21:08: `python scripts/train_rwsc.py --name rwsc_v3_adv1 --lambda-adv 1.0 --adv-start 2000` (v3 settings plus the term from iteration 2,000), followed by the generator check, colour check, render, gates and FID. It is judged on the gates and FID before any detector run.

## 2026-11-22: Adversarial style term, attempt 1 (λ_adv 1.0): fails the gates
- `runs/rwsc/rwsc_v3_adv1`: 12,000 iterations in 51.6 min; `check_run.py generator` passes. After the term is switched on at iteration 2,000 the discriminator loss falls from 0.34 (mean of the first 1,000 iterations) to 0.21 (last 1,000) and the generator's adversarial loss rises from 0.57 to 0.69: the discriminator keeps the upper hand.
- Against RWSC v3 (`runs/analysis/colour_check_adv1.csv`, `synth_quality_adv1.md`, `fid_kid_adv1.csv`): outMAE 2.39 (2.17); inside MAE to the composite 11.3 (3.9); **R / G / B ratios 1.10 / 1.14 / 1.09** (1.00 / 1.04 / 1.02); knife value 120 (110) and bright share 0.12 (0.05); scissors value 181 (163) and bright share 0.50 (0.34); wrench 201 / 52 (192 / 49). Background MAE 2.27, PSNR 37.1 dB. **FID 22.61** and KID×1000 4.02 (v3: 22.97 and 4.46; B+: 23.00 and 4.46).
- Gates: G1 pass; **G2 fail** for knife (0.120 against the limit 0.107) and scissors (0.496 against 0.410); **G3 fail** for scissors (value 17 above the composite); G4 pass; **G5 fail** (all three ratios above 1.07); **G6 fail**: in the training samples from iteration 4,000 on and in `runs/analysis/synth_quality_panel_knife_adv1.jpg` the orange (organic) knife handles are turned green and the blades are paler, a hue swap; G7 pass.
- Reading: the discriminator pulls the items toward the brighter, greener look of real PIDray item regions and improves FID by 0.4, but it changes the material colour of the handles. Not used for a detector run.
- **Attempt 2** (the last one allowed) started 22:04 with a five times smaller weight: `python scripts/train_rwsc.py --name rwsc_v3_adv2 --lambda-adv 0.2 --adv-start 2000`.

## 2026-11-22: Adversarial style term, attempt 2 (λ_adv 0.2): G5 missed narrowly; the term is dropped
- `runs/rwsc/rwsc_v3_adv2`: 12,000 iterations in 51.4 min; `check_run.py generator` passes; rendered set `data/synth/rwsc_v3_adv2` passes the render check.
- Against RWSC v3 (`runs/analysis/colour_check_adv.csv`, `synth_quality_adv.md`, `fid_kid_adv.csv`): outMAE 2.10 (2.17); inside MAE to the composite 5.2 (3.9); R / G / B ratios 1.03 / 1.075 / 1.04 (1.00 / 1.04 / 1.02); knife saturation / value 177 / 113 (175 / 110), bright share 0.078; wrench 196 / 50; scissors 112 / 170 (111 / 163), bright share 0.395; background MAE 1.95, PSNR 37.6 dB. FID 22.88 and KID×1000 4.35 (v3: 22.97 and 4.46; attempt 1: 22.61 and 4.02).
- Gates: G1, G2, G3 (first condition) and G4 pass; **G5 fails** by 0.005 (green ratio 1.075, limit 1.07); G6: the final sample grid shows no hue swap and no pattern at this weight (`runs/rwsc/rwsc_v3_adv2/samples/iter_012000.jpg`, viewed); G7 passes.
- The term trades brightness for realism: at λ_adv 1.0 it improves FID by 0.36 and breaks four gates; at 0.2 it almost passes and improves FID by 0.09, less than the difference between two sets we consider equal. The gates are not relaxed, and the brief caps the term at two attempts, so it is **dropped**: no detector run (L-022). The code stays in the repository, off by default.
- **Follow-up queue started 23:00** (one chained job, checks after every step): a second instance of the v3 RWSC generator with generator seed 1 (`python scripts/train_rwsc.py --name rwsc_v3_g1 --seed 1`; render `data/synth/rwsc_v3_g1`, gates, FID), its detector runs with seeds 0, 1, 2 (`expC_rwsc_v3_g1`, `_s1`, `_s2`), then seeds 1 and 2 for the optional conditions E and F. Reason for the second instance: each generator was trained once, and run E showed that a generator with the same image statistics as C3 can give a detector 0.012–0.027 lower on test_easy; the replicate measures how much of C3's lead over B+ and D3 belongs to the particular generator instance (L-008, L-021). This goes beyond the brief's list; nothing in the main comparison is changed by it.

## 2026-11-22: Real item statistics per split (reporting only): the test sets do not look like the train split
- Run only after every generator decision was final (calibration, v3 losses, adversarial term dropped), because it reads test images: `python scripts/analyze_item_stats_by_split.py multiplicative multiplicative_cal rwsc_v3` → `runs/analysis/item_stats_by_split.md/.csv`. Nothing was or will be tuned on it (D-005).
- 200 real instances per class and split with their PIDray masks (saturation / value / share V > 200 / share V < 40 / high-frequency energy):

| class | train (ours) | test_easy | test_hard | test_hidden | B | B+ | C3 |
|---|---|---|---|---|---|---|---|
| knife | 162 / 119 / 0.13 / 0.19 / 12.3 | 124 / 182 / 0.46 / 0.04 / 12.6 | 158 / 133 / 0.21 / 0.14 / 13.3 | 192 / 83 / 0.04 / 0.14 / 4.7 | 117 / 142 / 0.21 / 0.08 / 7.3 | 166 / 108 / 0.06 / 0.15 / 5.1 | 171 / 110 / 0.05 / 0.14 / 5.4 |
| wrench | 119 / 58 / 0.11 / 0.63 / 10.2 | 76 / 80 / 0.19 / 0.53 / 15.6 | 165 / 55 / 0.09 / 0.66 / 8.7 | 216 / 43 / 0.02 / 0.69 / 3.9 | 138 / 98 / 0.08 / 0.14 / 6.3 | 194 / 49 / 0.04 / 0.65 / 4.6 | 190 / 49 / 0.04 / 0.64 / 4.6 |
| scissors | 128 / 163 / 0.43 / 0.12 / 11.8 | 95 / 144 / 0.40 / 0.26 / 19.9 | 142 / 146 / 0.34 / 0.16 / 13.7 | 170 / 116 / 0.14 / 0.12 / 7.0 | 112 / 160 / 0.34 / 0.07 / 9.4 | 112 / 160 / 0.34 / 0.07 / 9.4 | 115 / 161 / 0.32 / 0.07 / 9.8 |

  (The synthetic columns use this script's own sample of 120 pairings per class, so they differ slightly from the quality-check table.)
- **The three test sets differ from the train split and from each other in how the items look.** Real knives in test_easy are much paler and brighter than train knives (value 182 against 119, 46% of pixels above 200 against 13%); knives in test_hidden are darker, more saturated and much smoother (value 83, high-frequency energy 4.7 against 12.3); test_hard is close to train. Wrenches and scissors show the same ordering (test_easy palest, test_hidden darkest and smoothest).
- This offers an explanation for the calibration result (B vs B+), consistent with the numbers but not a controlled test: the calibration moved the lab knives from value 142 to 108, toward the train knives (119) and away from the test_easy knives (182), and B+ lost knife accuracy on test_easy (0.443 against 0.490). On test_hidden, where real knives are dark (83), the calibrated knives are the closer ones, and there B+ and B do not differ (0.342 ± 0.027 against 0.356 ± 0.031).
- Consequence for the report: "the PIDray style" is not one target. A style adaptation fitted on the train split is fitted to something the test sets do not share, which the train-split-only rule (D-005) cannot detect by construction. No change is made because of this (it would be a test-informed change).

## 2026-11-22: Second instance of the RWSC v3 generator (generator seed 1): same image measures
- `python scripts/train_rwsc.py --name rwsc_v3_g1 --seed 1` (v3 settings; the seed changes the network initialisation and the triplet sequence): 49.4 min; `check_run.py generator` passes. Rendered `data/synth/rwsc_v3_g1` (render check passes: labels byte-identical, background untouched).
- First instance / second instance: colour check outMAE 2.17 / 2.44, inside MAE 3.86 / 3.93, R/G/B 1.00 / 1.04 / 1.02 and 0.99 / 1.03 / 1.02; knife saturation / value / high-frequency energy 175 / 110 / 5.1 and 175 / 110 / 5.1; wrench 192 / 49 and 192 / 49; scissors 111 / 163 and 111 / 161; FID 22.97 and 22.97, KID×1000 4.46 and 4.45; background MAE 2.02 / 2.31, PSNR 37.2 / 36.3 dB (`runs/analysis/colour_check_g1.csv`, `synth_quality_g1.md`, `fid_kid_g1.csv`, `background_preservation_v3.csv`). Same gate results. The generator training is reproducible at image level across seeds.
- Detector runs `expC_rwsc_v3_g1` (seeds 0, 1, 2) started 23:52.

## 2026-11-23: Second generator instance, detector seeds 0–2: C3's lead over B+ and D3 is within generator-to-generator variation
- Runs `runs/detect/expC_rwsc_v3_g1`, `_s1`, `_s2` (11,650 real + 3,000 images of `data/synth/rwsc_v3_g1`; settings unchanged): 97.3, 96.7 and 96.7 min, finished 04:43; all checks and canaries pass.
- mAP50-95, mean ± std over detector seeds (`runs/analysis/seeds_comparison.md`; per-seed values in brackets):

| condition | test_easy all | test_hard all | test_hidden all | test_easy knife |
|---|---|---|---|---|
| C3, first generator instance | 0.769 ± 0.009 (0.765 / 0.764 / 0.779) | 0.777 ± 0.006 | 0.618 ± 0.007 | 0.489 ± 0.021 |
| C3-g1, second instance | 0.757 ± 0.004 (0.761 / 0.755 / 0.754) | 0.774 ± 0.005 (0.777 / 0.776 / 0.768) | 0.616 ± 0.006 (0.620 / 0.618 / 0.609) | 0.468 ± 0.027 (0.479 / 0.488 / 0.437) |
| B+ | 0.752 ± 0.005 (0.753 / 0.756 / 0.746) | 0.770 ± 0.004 | 0.612 ± 0.011 | 0.443 ± 0.026 |
| D3 | 0.751 ± 0.010 (0.755 / 0.758 / 0.740) | 0.768 ± 0.007 | 0.611 ± 0.005 | 0.437 ± 0.035 |
| B | 0.767 ± 0.013 (0.778 / 0.753 / 0.771) | 0.775 ± 0.005 | 0.627 ± 0.017 | 0.490 ± 0.029 |

- **Two instances of the same generator differ as much as the conditions do.** Under the reading rule, C3 against C3-g1 is "supported" on test_easy overall (0.764–0.779 against 0.754–0.761, −0.012), although both are the same method, settings and image statistics. C3-g1 against B+ is inconclusive in 11 of 12 cells (the exception: scissors on test_easy, +0.009), and C3-g1 against D3 in all 12.
- **Consequence for the main comparison.** The two differences recorded on 2026-11-22 as supported, C3 above B+ and C3 above D3 on test_easy, do not survive a second generator instance: they are within generator-to-generator variation, which the detector seeds do not capture (L-008, L-021). Pooling both instances (six runs), RWSC-Fusion v3 spans 0.754–0.779 on test_easy, overlapping B (0.753–0.778), B+ (0.746–0.756) and D3 (0.740–0.758).
- What still stands: every synthetic condition, including C3-g1, is above A on test_easy and test_hard (A: 0.693–0.713 and 0.751–0.757; C3-g1: 0.754–0.761 and 0.768–0.777); B is above B+ for knives on test_easy; nothing is conclusive on test_hidden. B, B+ and D3 each rest on one rendered set (B and B+ have no generator, but D3's concat generator was also trained once).

## 2026-11-23: Optional conditions E and F with three seeds; one canary flag investigated; all GPU work finished
- Runs `expE_rwsc_v3_noea_s1/_s2` (97.2, 96.8 min) and `expF_multnoise_cal_s1/_s2` (96.5, 96.3 min), finished 11:10. All checks pass except one canary for the last run (below).
- mAP50-95, mean ± std over seeds (per-seed values in brackets; `runs/analysis/seeds_comparison.md`):

| condition | test_easy all | test_hard all | test_hidden all | test_easy knife |
|---|---|---|---|---|
| E: C3 without edge attention | 0.756 ± 0.004 (0.752 / 0.758 / 0.758) | 0.771 ± 0.003 (0.771 / 0.773 / 0.768) | 0.611 ± 0.012 (0.619 / 0.597 / 0.616) | 0.463 ± 0.014 |
| F: noise-matched calibrated composite | 0.763 ± 0.019 (0.762 / 0.783 / 0.745) | 0.774 ± 0.004 (0.774 / 0.778 / 0.769) | 0.614 ± 0.023 (0.588 / 0.622 / 0.632) | 0.479 ± 0.055 |
| for comparison: B+ | 0.752 ± 0.005 | 0.770 ± 0.004 | 0.612 ± 0.011 | 0.443 ± 0.026 |
| C3 / C3-g1 (two generator instances) | 0.769 ± 0.009 / 0.757 ± 0.004 | 0.777 ± 0.006 / 0.774 ± 0.005 | 0.618 ± 0.007 / 0.616 ± 0.006 | 0.489 ± 0.021 / 0.468 ± 0.027 |

- **E (edge attention removed):** the same as the second RWSC instance within 0.005 in the mean on every test set, and inside the ranges of B+ and D3. The rule calls C3 (first instance) against E supported on test_easy overall (−0.013), which is again the first instance standing above everything trained like it; against C3-g1 the ranges overlap (0.752–0.758 and 0.754–0.761). Edge attention shows no effect on the images (2026-11-22) or on the detector. The paper reports a small image-quality gain from it.
- **F (noise layer added to B+):** inconclusive against B+ in 11 of 12 cells (the exception: wrench on test_hidden, −0.008). Its mean on test_easy is 0.011 above B+, but its three seeds spread over 0.038 (0.745–0.783), the widest of any condition; the better FID (22.02 against 23.00) did not give a measurably better detector.
- **Canary flag, investigated:** `check_run.py detector expF_multnoise_cal_s2 --seed0 expF_multnoise_cal` failed one check: overall test_hidden 0.632 against 0.588 for seed 0, a difference of 0.044 where the canary allows 0.04. Every other check passes (50 epochs, 14,650 images, settings unchanged, only the seed overridden, validation 0.890, wrench 0.937 / 0.912). Re-evaluating both checkpoints on test_hidden reproduces the numbers exactly (0.5881 and 0.6325). **Cause: seed variation on test_hidden, not a defect.** Seed 0 was low on the two classes that vary most there: knife 0.291 against 0.345 and 0.354 for seeds 1 and 2, scissors 0.542 against 0.590 and 0.609; wrench is 0.932–0.935 in all three. A's own seeds span 0.288–0.361 for knives and 0.598–0.630 overall on test_hidden. The 0.04 limit was set before seed variation on test_hidden had been measured; it is not changed, and the flag is recorded here. No earlier run is affected.
- This run ended the follow-up queue (the chain stops on a failed check; it was the last job). **No GPU job is running; all GPU work finished on 2026-11-23 11:10**, well before the 2026-11-29 12:00 cutoff.

## 2026-11-23: Team notebooks checked, report assets regenerated, one rounding inconsistency fixed; final-push work closed
- **Team notebooks:** `python scripts/make_team_notebooks.py --check` regenerated and executed all 15 notebooks (00–14): 15 of 15 "ran ok", exit code 0, 11:20–11:30 (`runs/joblogs/team_notebooks_check.log`). Repeated after the change below: again 15 of 15, exit code 0, finished 11:39 (`runs/joblogs/team_notebooks_check_2.log`). The notebooks' scratch outputs of before 2026-11-21 (`runs/notebooks`, `runs/rwsc/nb_smoke`, `data/synth/nb_demo_*`) were copied to `*_bak_pre_2026-11-21` first.
- **Report assets:** `python scripts/make_report_assets.py` (all sections, CPU, 71 s, exit code 0; `runs/joblogs/report_assets_final.log`) after `python scripts/compare_seeds.py`. `report_assets/10_final/` and `09_tables/final_*` now include the optional conditions with three seeds (`seeds_mAP50-95_optional_*.png`, `final_optional_conditions_mAP50-95.*`) and `item_stats_by_split.md`. Viewed: `10_final/seeds_mAP50-95_all.png`, `10_final/seeds_mAP50-95_optional_all.png`.
- **Defect found while viewing the figures: tables and charts disagreed by 0.001 in a few cells.** Cause: `compare_seeds.py` wrote `seeds_summary.csv` with four decimals and `make_report_assets.py` rounded those values a second time, half up in the tables and by float formatting in the chart labels. Cells affected: B knife on test_easy (table 0.491, correct 0.490 from 0.49047), D3 overall on test_hard (chart 0.767, correct 0.768 from 0.76753), C3-g1 overall on test_hard (chart 0.773, correct 0.774), B+ standard deviation on test_easy (table 0.006, correct 0.005). The one-seed values that are exact ties in the run files (C v2 test_hard 0.7595, D v2 test_hard 0.7755) were printed 0.759 / 0.775 by `compare_seeds.py` and 0.760 / 0.776 in the first-round tables.
- **Fix:** `seeds_summary.csv` and `seeds_pairs.csv` keep six decimals; `compare_seeds.py` prints every value with one rule (`hu`: half up on the decimal value) and the chart labels in `make_report_assets.py` use the same rule; notebook 14 copies `hu`. Tables, charts and `seeds_comparison.md` now agree. **No verdict of the reading rule changed** (verdicts are computed on the unrounded values; 39 supported cells before and after) and no mean or standard deviation quoted in the logs changed.
- Documents aligned with the rule: C v2 / D v2 on test_hard read 0.760 / 0.776 in `docs/project_overview.md` and `summaries/07_results.md`, as in the first-round tables. Per-seed values that are exact ties print 0.001 higher in the regenerated tables than in earlier entries of this log, which stay as written: D3 test_easy seed 0 (0.7555: 0.755 → 0.756), C3-g1 test_easy seed 1 (0.7555), E test_easy seed 1 (0.7585), F test_hidden seed 2 (0.6325: 0.632 → 0.633).
- `summaries/11_reproduce.md`: commands added for seeds 1 and 2 of E and F (7.6), the second generator instance C3-g1 (7.7) and the two adversarial attempts (7.8).
- **Stop conditions of `docs/final_push_agent_brief.md`, section 9:** every job of phases 1–4 finished and passed the section 6 checks (the one failed launch, `expC_rwsc_v3_s1_failed_launch`, was rerun; the one canary flag, `expF_multnoise_cal_s2`, was reproduced and is seed variation); the v3 generators' gate results are recorded (RWSC v3 fails only G3's second condition for wrench and scissors; concat v3 also G4); phases 5, 6 and 7 are done; no job is running. Nothing was cut. No test-informed change was made. Nothing was committed or pushed.
- Left for the team: the final report, slides and video; the pending decisions in `docs/decisions.md`; reviewing and committing the working tree.

## 2026-11-28: Final presentation and final report written (branch `worktree-final-deliverables`)
- Scope and format decided by the user: D-025. Work done in a separate git worktree on branch `worktree-final-deliverables`, cut from `main` at 8c27f1f; `main` was not touched.
- **Final deck:** `docs/presentation/xray_tip_final_presentation.pptx`, 18 slides, 16:9, 4.5 MB, speaker notes on every slide (96–195 words each), no code blocks. Same theme, fonts, layouts, footer and slide numbers as the midterm decks (read from `xray_tip_presentation_short.pptx`: Calibri, navy 14213D, orange EA6A35, blue 2A78D6, green 1BAF7A). Every slide after the recap shows the midterm state next to the final state. Slides: title; problem and idea; data; pipeline (new steps marked); midterm status; midterm → final table; diagnosis of the first-version generator; calibration; v3 losses; same pairings in all sets; synthesis quality; evaluation protocol; main result; knives; controls and the withdrawn result; analyses by class / overlap / scale / location; requirements and limitations; closing.
  - Built by `node scripts/make_final_presentation.js` (pptxgenjs 4.0.1; Node.js 24). Unlike the midterm decks, the generator is in the repository. pptxgenjs is not in `environment.yml`: `npm install pptxgenjs` once.
  - Checked by rendering all 18 slides with PowerPoint and viewing them: no overflow, overlap or cut text after two rounds of fixes (wrapped card headings on slide 2, bullets over the footer on slide 3, a table over its footnote on slide 11, a two-line title on slide 16). PowerPoint opens the file without a repair prompt. The XSD validator of the deck tooling could not load its schema files on this Windows machine (path length), so no schema validation was run.
- **Figures for the deck and report:** `python scripts/make_final_presentation_figures.py --data-root <checkout with data/synth>` → `report_assets/11_final_presentation/` (20 files; captions in `report_assets/README.md`): the same three pairings in the midterm sets (B, C v2, D v2) and the final sets (B+, C3, D3); a close-up of one knife (dot pattern and outline against v3); midterm-against-final detection charts (overall and knife); four quality measures of the RWSC generator then and now; lab cutouts before and after calibration; real knife brightness per split; formulas. Numbers are read from `report_assets/09_tables/final_*.csv`; the midterm values are the seed-0 values of 2026-10-25.
- **Final report:** `docs/report/final_report.docx` (1.9 MB) and `final_report.pdf` (8 pages, 0.8 MB), built by `python scripts/make_final_report.py --pdf` with the layout helpers of `scripts/make_midterm_report.py` (IEEE two-column, Times New Roman 10 pt). 10 figures, 12 tables, 8 numbered equations, 11 references (the 9 of the midterm report plus Xydeas and Petrović for Q^AB/F and Wang et al. for SSIM). Sections: introduction with a midterm-against-final table, related work, data, method (calibration, v2 and v3 losses, controls, gates, seeds and reading rule), results (diagnosis and loss tests, synthesis quality, gates, analysis by bin, detection over seeds, per class, controls), discussion, requirements, reproducibility, limitations, conclusion. All eight pages viewed as images; figure and table numbers in the text checked against the document.
- **Framing (D-025):** both documents say that the corrected RWSC-Fusion ties the multiplicative composite (test_easy 0.769 ± 0.009 against 0.767 ± 0.013; midterm 0.731 against 0.778) and does not beat it, that the calibration does not help, and that the lead of C3 over B+ and D3 is not claimed (L-021).
- **Correction found while writing:** `summaries/07_results.md` (7.0.9) and the entry of 2026-11-23 above give condition E as 0.756 ± 0.004 on test_easy with knife 0.463 ± 0.014. Those came from the tables as they were before the rounding fix of 2026-11-23; the regenerated table `report_assets/09_tables/final_optional_conditions_mAP50-95.csv` has 0.756 ± 0.003 and 0.462 ± 0.014. The summary is corrected; the deck and report use the table values. No conclusion changes.
- **Not done:** the demo video. The team notebooks were not regenerated: no existing code changed, only three new scripts were added, and the rendered sets and PIDray are not in this worktree. Nothing was trained or measured for these documents.

## 2026-11-28: Code release prepared: Drive archives built, portability fixed, cleanup brief written
- Decisions of the user: D-026 (library plus notebooks, no scripts), D-027 (Google Drive bundle), D-028 (`team-docs` branch, minimal `main`), D-029 (raw scans to `data/lab/raw/`). The cleanup itself (branches, new notebooks, README, lock file) is specified in `docs/repo_cleanup_agent_prompt.md` and is **not done yet**.
- **Drive archives (D-027)**, in `drive_bundle/` (not in git), uploaded by the user to the Drive folder "rwsc":
  - `pidray.zip`: 11,650,583,317 bytes, 47,681 files (47,677 PNG, 4 annotation JSON), stored without compression, SHA-256 `b8e460a4d0726699c5c48dedd1cd07278537cf3bfb4f06b2298398e2fd141022`.
  - `xray_tip_artifacts.zip`: 1,351,992,159 bytes, 4,141 files (1.62 GB extracted), SHA-256 `91b4c7d96a38d486c16d96c2ef4d25f738c4a7bbb95f1f511eba88f9942e3f14`: 26 detector runs without `last.pt` (1.32 GB), generators `rwsc_v3`, `concat_v3`, `rwsc`, `concat`, `rwsc_v3_g1`, `rwsc_v3_noea` (64 MB), `runs/analysis/` (31 MB), `data/synth_samples/<set>/` with the first 100 images, labels and meta rows of `multiplicative`, `multiplicative_cal`, `rwsc_v3`, `concat_v3`, `rwsc`, `concat` (188 MB), `yolo26s.pt`.
  - Both checked member by member against their manifests (names, sizes, CRC) and opened with `unzip` and Windows `tar`. In the sample `meta.csv` files the background column is repo-relative.
- **Portable paths (L-023):** new `src/xray_tip/paths.py`; background column of `data/synth/pairings.csv` and `pairings_v1_flipbug.csv` rewritten to `pidray/train/<file>` (3,000 rows each, no other byte changed); `load_pairings`, `save_pairings`, `background_pool`, `build_yolo_dataset` and `make_synthetic.py render` (its `meta.csv`) read and write relative paths.
- **Device selection (L-024):** `pick_device` / `yolo_device` replace the fixed GPU in `detector.py` (`train`, `evaluate`, `error_gallery`), `rwsc.Fuser`, `scripts/train_rwsc.py`, `analyze_synthesis.py` and `eval_rwsc_colour.py`. On this machine the choice is unchanged (CUDA, device 0).
- **Shared functions moved into the library**, so no script imports another pipeline script: `background_pool` to `xray_tip/synthesis.py` (was in `make_synthetic.py`; used by `train_rwsc.py`, `check_rwsc_losses.py`, `eval_rwsc_colour.py`); `hsv_stats` and `hf_energy` to the new `xray_tip/quality.py` (were in `check_synth_quality.py`; used by three other scripts). `make_final_report.py` still imports the layout helpers of `make_midterm_report.py`.
- **Seven tracked `.DS_Store` files removed**; `.DS_Store` added to `.gitignore`.
- **Checks that outputs did not change** (all scratch outputs deleted afterwards):
  - First 50 pairings rendered again as `multiplicative`, `multiplicative_cal` (calibrated), `rwsc` with `runs/rwsc/rwsc_v3` and `concat` with `runs/rwsc/concat`: all 200 images byte-identical to `data/synth/multiplicative`, `multiplicative_cal`, `rwsc_v3`, `concat`; all labels identical.
  - `check_synth_quality.py` (six sets, `--tag v3`): `synth_quality_v3.csv` and `synth_quality_gates_v3.csv` identical to the files in `runs/analysis/`. `eval_rwsc_colour.py` on the four v2 and v3 checkpoints: identical to `colour_check_v3.csv`.
  - `build_yolo_dataset` into a scratch folder: `split_info.json`, `train.txt`, `val.txt` and all 32,816 label files identical to `data/pidray_yolo/`; the background pool (14,861 bags) identical.
  - `train_rwsc.py`, 20 iterations with the v3 settings: the losses of iteration 1 equal the first row of `runs/rwsc/rwsc_v3/losses.csv` to the last digit. `check_rwsc_losses.py` and `check_run.py rendered rwsc_v3` pass.
  - RWSC v3 on the CPU: 0.24 s per image, at most 1 grey level from the GPU output (5 samples).
- **Team notebooks regenerated** (`python scripts/make_team_notebooks.py`): notebook 00 now explains `paths.py`; 03 and 14 show `background_pool`, `hsv_stats` and `hf_energy` from their new modules. The coverage check skips the two document generators added with D-025 (`make_final_report.py`, `make_final_presentation_figures.py`; `DOCUMENT_GENERATORS` in `scripts/nbgen.py`), which it had been failing on since they were added.
- Not done here: no detector was trained or evaluated; Apple MPS and Linux were not run; nothing was committed.
- **Team notebooks executed after the changes:** `python scripts/make_team_notebooks.py --check` ran all 15 notebooks (00–14) with their default settings: every notebook reported "ran ok" and the run ended after notebook 14 without an error.

## 2026-11-28: Repository organized on branch `team-docs` (cleanup Phase 1)
- Cleanup started as specified in `docs/plans/repo_cleanup_agent_prompt.md` (D-026 to D-029). Safety tag `pre-cleanup-2026-11-28` set on `main` at 21001fe before any change; new branch `team-docs` cut from it.
- Moves, all with `git mv` (file contents unchanged):
  - `Data Aug Project/` → `data/lab/raw/` (52 scans and one JSON; D-029);
  - `summaries/` → `docs/summaries/`; `report_assets/` → `docs/figures/`;
  - `docs/week1.md`, `week2.md`, `week3.md`, `final_push_agent_brief.md`, `Project_3_Discussion_Summary.md`, `repo_cleanup_agent_prompt.md` → `docs/plans/`;
  - the three paper PDFs and the course brief → `docs/references/`.
- References to the moved paths updated in 11 scripts (constants `RAW`/`OUT` in `make_report_assets.py`, `ASSETS` in `make_midterm_report.py`, `TABLES`/`OUT` in `make_final_presentation_figures.py`, `A()` in `make_final_presentation.js`, the checks and text of `make_team_notebooks.py`, docstrings), in `AGENTS.md`, `docs/project_overview.md`, `docs/figures/README.md`, `docs/summaries/` (10 files), `docs/plans/final_push_agent_brief.md` and `docs/plans/week3.md`. The logs (`decisions.md`, `limitations.md`, `progress.md`), the cleanup brief, `docs/report/midterm_report_draft.md` and the saved outputs of `notebooks/demo/` and `notebooks/exp_A_real_only.ipynb` keep the old names: they describe the past.
- Team notebooks regenerated with `python scripts/make_team_notebooks.py` (15 notebooks, no outputs). New `README.md` on this branch: archive of the full project, release on `main`.
- Checks: `python -m compileall src scripts` passes; every blob of the tree at `pre-cleanup-2026-11-28` (938 files) is present on `team-docs`, except the 43 files edited above to update references (the 11 scripts, 15 team notebooks, `AGENTS.md`, `docs/decisions.md`, `docs/progress.md`, `docs/project_overview.md`, `docs/figures/README.md`, `final_push_agent_brief.md`, `week3.md` and 10 summary files).


## 2026-11-28: Code release on `main`: packaging, ten notebooks, README (cleanup Phases 2-6)
- Done as specified in `docs/plans/repo_cleanup_agent_prompt.md` (D-026 to D-029). Commits on `main` after `team-docs` (all local, nothing pushed): df2e86b (packaging, uv lock), 6d2f7b8 (ten notebooks; scripts and old notebooks removed), c0008b9 (README, `.gitignore`, `docs/` and agent files removed, final report to `report/`), f700d27 (measured run times, last ports, README test notes). Safety tag `pre-cleanup-2026-11-28` at 21001fe.
- **Packaging:** `pyproject.toml` (package `xray-tip`, Python 3.11, `uv_build`, editable install), `uv.lock` (156 packages; torch 2.11.0+cu128 from the PyTorch CUDA 12.8 index on Windows and Linux, torch 2.11.0 from PyPI on macOS arm64), `.python-version`. uv 0.13.10 installed with the official Windows installer. `environment.yml` and `src/xray_tip/lab_masks.py` removed from `main`.
- **Library additions:** `xray_tip/lab.py` (library build, was `scripts/build_lab_library.py`), `synthesis.render_set` (was `make_synthetic.py render`; refuses an existing folder unless `overwrite=True`), `xray_tip/checks.py` (was `scripts/check_run.py`; the detector check accepts the missing `status.txt` of `expA_real_only`), `xray_tip/display.py` (notebook display helpers), `quality.PIDRAY_NAMES` and `quality.polygon_mask`. `synthesis.real_long_sides` reads image sizes from the PNG headers: same values, 1.4 s instead of 21 s.
- **Notebooks** `notebooks/00`-`09` (5.3 MB with outputs, largest 1.7 MB): every function of the 19 ported scripts is in the library or a notebook (the scripts' `main` / `cmd_*` became named functions). All ten run top to bottom with the defaults in 9-22 s each, without errors, with no absolute path in any output.
- **Regression checks, all passed:**
  - lab library rebuilt into a scratch folder: all 172 files identical to `data/lab/`;
  - first 50 pairings rendered as `multiplicative`, `multiplicative_cal` and with `rwsc_v3`: byte-identical images and labels; a full 3,000-image `rwsc_v3` re-render (1.9 min): all 3,000 images byte-identical to `data/synth/rwsc_v3/`;
  - PIDray conversion into a scratch folder (37 s): `split_info.json` counts and all 32,816 label files identical; the new `backgrounds_train.txt` stores repo-relative paths (the old file holds absolute ones) with identical file names;
  - notebook 03 with its flags: the full pairing file equals `data/synth/pairings.csv`, the calibration fit equals `configs/calibration.yaml` (5.5 min together);
  - notebook 04: colour check equals `colour_check_v3.csv` exactly; 20-iteration smoke training (`runs/rwsc/_smoke_cleanup`, deleted): iteration 1 losses equal the first row of `runs/rwsc/rwsc_v3/losses.csv`;
  - notebook 06 with every recompute flag (8 min): `synth_quality_v3.csv` and its gates, `style_comparison_v3.csv`, `fid_kid_v3.csv`, `fusion_metrics_by_set.csv`, `pixelwise_vs_multiplicative_cal.csv` identical; `background_preservation_v3.csv` within 0.001 (rounding);
  - notebook 07 checks of all 26 runs: all pass except the known canary of `expF_multnoise_cal_s2` (2026-11-23 entry); detector smoke test (`runs/detect/_cleanup_smoke`, about 10 min, deleted) ran end to end;
  - notebook 08: `seeds_summary.csv`, `seeds_pairs.csv`, `hidden_scissors.csv` and `item_stats_by_split.csv` identical to `runs/analysis/`.
- **Fresh-user tests:** clone of `main` outside the repository, `uv sync` (78 s), both archives copied from `drive_bundle/` and extracted with Windows `tar` (62 s and 6 s), notebooks 00, 02 (first build 44 s) and 09 run; `uv run jupyter lab` starts. Same on Ubuntu 26.04 under WSL2 with the repository on the Linux file system (`uv sync` 109 s, `python3 -m zipfile` because `unzip` is not installed, notebook 02 first build 3 s). Notebook 09 also completes with `DEVICE = "cpu"`. Updated L-024.
- **Drive archives** unchanged; both match `drive_bundle/SHA256SUMS.txt` (checked with `sha256sum`; the file has Windows line endings, so `sha256sum -c` needs them stripped). `data/synth_samples/` extracted from the artifacts archive.
- **README** on `main`: run first (quick start, setup per OS, download section with link, sizes, checksums and target tree, demo, pipeline, git-ignored paths, troubleshooting), then the description; results tables generated from `runs/analysis/seeds_summary.csv`. macOS and the no-uv fallback are marked as not run.
- **Open for the team:** license (README says "to be decided by the team"; Ultralytics is AGPL-3.0, PIDray has academic-use terms); spelling of the three names; course name printed as COSC 635 (the brief file says ECCE 735); the clone URL in the README is the `origin` remote and was not tested from GitHub.
