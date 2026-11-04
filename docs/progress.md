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

## Milestones: final (due 2026-11-25)

| Item | Status |
|---|---|
| RWSC-Fusion trained | first version done 2026-10-24 (`runs/rwsc/rwsc`, L-016) |
| Ablation model(s) for Experiment D | concat ablation done 2026-10-24 (`runs/rwsc/concat`) |
| Experiments B, C, D trained and evaluated on real test images | done once (seed 0) on pairing file v2, 2026-10-25; repeated seeds pending |
| Synthesis metrics (FID/KID, edge-based measures) and analysis by class, location, scale and overlap | FID/KID, background preservation, colour statistics done; analysis by location/scale/overlap pending |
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
