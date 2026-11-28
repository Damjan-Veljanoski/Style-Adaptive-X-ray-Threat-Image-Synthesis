# 3. Code and scripts

Everything runs from the repository root with the conda environment `xray-tip`. On the project machine the interpreter is `C:\Users\mepix\anaconda3\envs\xray-tip\python.exe`. Scripts add `src/` to `sys.path` themselves.

## Library: `src/xray_tip/`

### `pidray.py`: PIDray to YOLO

- **What it does:** `build_yolo_dataset(pidray_root, out_dir, val_fraction=0.1, neg_ratio=0.25, seed=0)` reads the original PIDray COCO JSON (`pidray/annotations/xray_*.json`). It keeps only knife, wrench and scissors boxes and writes `data/pidray_yolo/`.
- **Images** are hard links, so they take no extra disk space.
- **Labels:** YOLO `.txt` files; an empty file means none of our classes is present.
- **Data files:** `data.yaml` for train/val, and one yaml per test set.
- **Splits** (`splits/`):
  - Training uses every train image that contains one of our classes, plus a random 25% that many negatives.
  - Validation is a fixed random 10% of the official train split.
  - `backgrounds_train.txt` lists the train-split images with none of our classes, which form the synthesis background pool.
  - `split_info.json` holds the counts.
- **Called from:** the Experiment A notebook. It takes about 20 s and later runs reuse its output.

### `detector.py`: shared detector code for A–D

`load_config` and `check_cuda` read the configuration and check the GPU.

**Training and evaluation**

| Function | What it does |
|---|---|
| `new_run_dir` | creates the run directory |
| `snapshot` | stores the config, environment, `pip freeze` and git commit |
| `train(cfg, data_yaml, run_dir)` | Ultralytics YOLO training with the settings of `configs/detector.yaml`; JPEG-compression augmentation is injected through Albumentations (`jpeg_augmentations`, D-008) |
| `evaluate(run_dir, data_dir, cfg)` | validation plus the three test sets; per-class mAP50-95, mAP50, precision and recall in `test_metrics.csv`; plots and `predictions.json` per split |

**Monitoring and reporting**

| Function | What it does |
|---|---|
| `recorded(run_dir, stage)` | context manager: logs, `nvidia-smi` sampling, timings, and tracebacks to `logs/error_<stage>.txt` |
| `plot_training_curves`, `plot_gpu` | training-curve and GPU-usage plots |
| `error_gallery` | worst misses and false alarms on 300 sampled test images per split |
| `write_summary` | writes `summary.md` |

### `synthesis.py`: threat image projection (D-017)

**Loading items and bags**

| Function | What it does |
|---|---|
| `Item` (dataclass) | `instance_id`, `cls`, cutout image and mask |
| `load_items()` | reads `data/lab/instances.csv` and the cutouts |
| `bag_mask(bag)` | the region covered by the bag and its contents, used for placement (see 05) |
| `real_long_sides(labels, images)` | long side in pixels of every real PIDray training box per class; the target size distribution |

**Geometry**

| Function | What it does |
|---|---|
| `transform_item(item, angle, flip, scale)` | flip, then resize, then rotate; returns the item image and a feathered alpha (about 1 px, D-008) |
| `rotated_long_side(item, angle, flip)` | the item's long side after flip and rotation, before scaling; used to hit the target size. The `flip` argument fixes L-015 |

**Pairing file**

- `make_pairings(...)` builds the pairing file: one item per image, class-balanced, every background used once, items cycled evenly.
- `save_pairings` and `load_pairings` write and read it.
- Columns: `sample_id, background, instance_id, cls, angle, flip, scale, x0, y0, target_long_side`.

**Compositing**

| Function | What it does |
|---|---|
| `place(pair, items)` | bag, item canvas (white outside the item), alpha canvas, pixel box |
| `blend(bag, item, alpha, method)` | `multiplicative` (bag·item/255) or `alpha` (copy-paste) |
| `yolo_line` | YOLO label from the box of the transformed mask |
| `overlap_density` | mean bag darkness under the item, stored in `meta.csv` for later analysis |
| `write_dataset` | `data.yaml` that trains on real PIDray train plus the synthetic set; validation stays real |

### `rwsc.py`: RWSC-Fusion reimplementation (D-018, L-013, L-016)

**Network**

| Name | What it is |
|---|---|
| `EdgeAttention`, `EADense` | edge-attention dense block (paper Eq. 5–6) |
| `RWSCModule` | region-wise style control (Eq. 8–9) |
| `ConcatFusion` | the ablation |
| `FusionNet(fusion="rwsc"/"concat", c=64, cmid=32)` | shared encoder, fusion, a reconstruction decoder (shared for both inputs) and a fused-image decoder |

Details are in [05_implementation.md](05_implementation.md).

**Training and inference**

| Name | What it does |
|---|---|
| `losses(...)` | L_LL (log-luminance), L_CSD (correlation of saturation differences), L1 reconstruction, plus the optional weights `lam_ll` and `lam_bg` |
| `TripletDataset` | random 256×256 (item, bag, mask) crops, made on the fly from the lab items and the background pool |
| `Fuser(weights)` | inference on a full-resolution bag: fuses a crop of at least 256×256 around the item and blends it back, so far-away pixels keep the original bag |
| `save_checkpoint` | stores the state dict, model args and iteration |

### `lab_masks.py`

The old automatic colour-threshold masks. **Not used any more** (D-016); kept for the record.

## Scripts: `scripts/`

### Building the data

| Script | Purpose | Command |
|---|---|---|
| `build_lab_library.py` | Rebuild `data/lab/` from the hand-drawn labelme JSON in `data/lab/manual/` only: masks (`hole` polygons cut out), cutouts with white outside the mask (8 px margin), cutout masks, overlays, `manifest.csv`, `instances.csv`. Rejects unknown labels. | `python scripts/build_lab_library.py` |
| `make_exp_a_notebook.py` | Generates `notebooks/exp_A_real_only.ipynb`, which builds the PIDray YOLO set and trains and evaluates Experiment A. Edit the script, not the notebook. | `python scripts/make_exp_a_notebook.py` |

### Making synthetic sets

| Script | Purpose | Command |
|---|---|---|
| `make_synthetic.py pairings` | Create `data/synth/pairings.csv` from `configs/synthesis.yaml` | `python scripts/make_synthetic.py pairings` |
| `make_synthetic.py render <method>` | Render a synthetic set from the pairing file to `data/synth/<method>/` (`images/`, `labels/`, `meta.csv`, `data.yaml`) | `... render multiplicative`; `... render rwsc --weights runs/rwsc/rwsc/weights/last.pt`; `... render concat --weights runs/rwsc/concat/weights/last.pt`; `... render alpha --limit 200` (figures only). `--out <name>` sets the folder name under `data/synth`. |
| `preview_synthetic.py` | Contact sheet with the YOLO boxes drawn, for visual checks | `python scripts/preview_synthetic.py data/synth/multiplicative 24 out.jpg` |

### Training

| Script | Purpose | Command |
|---|---|---|
| `train_rwsc.py` | Train a fusion network. Adam (lr 1e-4) with cosine decay, gradient clipping at 1.0, bf16 autocast. Writes `runs/rwsc/<name>/`. Since 2026-11-21 it refuses to replace an existing run unless `--overwrite` is given, and every loss option has a flag. | v3: `python scripts/train_rwsc.py --name rwsc_v3`; `--name concat_v3 --fusion concat`. v2: add `--config configs/rwsc_v2.yaml`. Overrides: `--iterations`, `--lambda-ll`, `--lambda-bg`, `--lambda-grad`, `--ll-windows`, `--ll-eps`, `--csd`, `--calibration`, `--amp`, `--no-edge-attention` |
| `run_detector.py` | One detector experiment end to end (train, evaluate, error galleries, summary), on the same code path as the notebook. `--seed N` replaces only the seed (D-023). | `python scripts/run_detector.py --name expB_multiplicative --data data/synth/multiplicative/data.yaml --notes "..."`; `... --name expB_multiplicative_s1 --seed 1 ...` |

### Analysis

| Script | Purpose | Command |
|---|---|---|
| `compare_runs.py` | Per-split, per-class tables (mAP50-95, mAP50, precision, recall) against the first run, plus bar charts. Writes `runs/analysis/comparison.{md,csv}` and `comparison_<metric>.png`. | `python scripts/compare_runs.py expA_real_only expB_multiplicative expC_rwsc expD_concat` |
| `knife_confusion.py` | For every real test knife: the class of the best prediction with IoU ≥ 0.5 and score ≥ 0.25, or "missed" | `python scripts/knife_confusion.py expA_real_only expB_multiplicative expC_rwsc expD_concat` |
| `analyze_synthesis.py style` | HSV statistics on item pixels: lab, real PIDray and synthetic sets. Writes `runs/analysis/style_comparison.{png,csv}`. | `python scripts/analyze_synthesis.py style multiplicative rwsc concat` |
| `analyze_synthesis.py fid` | FID/KID of synthetic item crops against 3,000 real PIDray item crops (Inception v3). Writes `fid_kid.csv`. | `python scripts/analyze_synthesis.py fid multiplicative rwsc concat` |
| `analyze_synthesis.py background` | Background preservation of a fusion network: MAE and PSNR more than 8 px outside the item, 300 pairings. Appends to `background_preservation.csv`. | `... background --weights runs/rwsc/rwsc/weights/last.pt --name rwsc_v2` |
| `analyze_synthesis.py panel` | Side-by-side figure (bag, alpha, multiplicative, RWSC, concat) | `... panel --weights runs/rwsc/rwsc/weights/last.pt --concat runs/rwsc/concat/weights/last.pt` |
| `make_final_report.py` | Builds the final report `docs/report/final_report.docx` (8 pages, IEEE two-column) with the layout helpers of `make_midterm_report.py`; the detection tables are read from `report_assets/09_tables/final_*.csv`. | `python scripts/make_final_report.py --pdf` |
| `make_final_presentation_figures.py` | Figures used only by the final deck and report (`report_assets/11_final_presentation/`): the same pairings in the midterm and final sets, close-up of the first-version artefacts, midterm-against-final charts, calibration before/after, formulas. The image figures need `data/synth` (`--data-root`). | `python scripts/make_final_presentation_figures.py` |
| `make_final_presentation.js` | Builds the final deck `docs/presentation/xray_tip_final_presentation.pptx` (18 slides, theme and layouts of the midterm decks, speaker notes) with pptxgenjs. Needs Node.js and `npm install pptxgenjs`. | `node scripts/make_final_presentation.js` |
| `make_report_assets.py` | Builds `report_assets/`: pipeline diagrams, data figures, before/after synthesis examples, RWSC and detector training curves, result charts, qualitative detections, tables (md/csv/png). Read-only on runs and data. | `python scripts/make_report_assets.py [section ...]` |
| `eval_rwsc_colour.py` | Colour fidelity of fusion checkpoints on 48 random triplets (seed 999; new seed, same item and bag pools as training): outMAE, inMAE against multiplicative, R/G/B ratios, L_LL, L_CSD | `python scripts/eval_rwsc_colour.py runs/rwsc/rwsc/weights/last.pt` |

### Final experiments (added 2026-11-21; D-020 to D-024)

Library changes: `synthesis.py` gained `load_calibration` and `calibrate_item` (item raised to per-class, per-channel exponents; `place(..., calibration)`); `rwsc.py` gained the v3 loss options of `losses` (`ll_windows`, `ll_eps`, the log-gradient term `_log_grad`, `csd` = global / masked / pointwise), `loss_options`, calibrated items in `TripletDataset`, the calibration stored in checkpoints, and `FusionNet(ea=False)`; `detector.py` records command-line overrides (`snapshot/overrides.json`).

| Script | Purpose | Command |
|---|---|---|
| `fit_item_calibration.py` | Fit the item exponents per class and R/G/B channel on train-split statistics (1-D Wasserstein distance between composite and real item pixels). Writes `configs/calibration.yaml`, `runs/analysis/calibration_fit.{csv,png}`. | `python scripts/fit_item_calibration.py` |
| `make_synthetic.py render ... --calibration` | Render with calibrated items; `--out` names the new set. Refuses a network whose checkpoint was trained with other items. | `... render multiplicative --calibration configs/calibration.yaml --out multiplicative_cal` |
| `check_synth_quality.py` | Item-region statistics (saturation, value, bright and dark shares, high-frequency energy) of sets against real train items; class panels; gates G1–G3. A set can be `name=weights.pt` (rendered on the fly). | `python scripts/check_synth_quality.py multiplicative multiplicative_cal rwsc_v3 concat_v3 --reference multiplicative_cal --baseline multiplicative --tag v3` |
| `check_rwsc_losses.py` | CPU checks of the fusion losses: v2 reproduced bit for bit with the options off; what each term prefers; the per-pixel optimum of L_LL (L-019). | `python scripts/check_rwsc_losses.py` |
| `eval_rwsc_colour.py` (rewritten) | Colour and texture check per checkpoint on the items it was trained on; adds high-frequency energy, bright share and gates G4, G5. | `python scripts/eval_rwsc_colour.py <weights ...> [--csv out.csv]` |
| `summarise_loss_tests.py` | One table of all loss-test variants (settings, colour check, gates). Writes `runs/analysis/loss_tests.{csv,md}`. | `python scripts/summarise_loss_tests.py` |
| `check_run.py` | Checks after every detector run, generator training and render (logs, counts, canaries); exit code 1 stops a job chain. | `python scripts/check_run.py detector <run> [--seed0 <run>] [--real-only]`; `... generator <name>`; `... rendered <set>` |
| `compare_seeds.py` | Mean ± std over seeds, per-seed values and the reading rule per pair of conditions, from the run lists in `configs/final_runs.yaml`. Writes `runs/analysis/seeds_*` (the CSV files keep six decimals; printed values use one rounding rule, half up, `hu`). | `python scripts/compare_seeds.py` |
| `analyze_synthesis.py` (extended) | `--tag` keeps earlier files; `fid real_vs_real ...` adds a real-vs-real reference; `background` adds SSIM; `panel --more ... --calibration ...` adds columns. | see `11_reproduce.md`, section 7.5 |
| `analyze_fusion_metrics.py` | Q^AB/F and edge intensity per image and set; analysis by class, overlap, scale and location. Writes `runs/analysis/fusion_metrics_*`. | `python scripts/analyze_fusion_metrics.py "B=multiplicative" "B+=multiplicative_cal" ... "D3=concat_v3"` |
| `analyze_hidden_scissors.py` | Real scissors on test_hidden: found, lost and gained per run, with size and occlusion. Reporting only. | `python scripts/analyze_hidden_scissors.py expA_real_only expB_multiplicative ...` |
| `analyze_item_stats_by_split.py` | Item statistics of real threats per split (train and the three test sets) next to synthetic sets. Reporting only; run after the generator was frozen. | `python scripts/analyze_item_stats_by_split.py multiplicative multiplicative_cal` |

New configs: `configs/calibration.yaml` (exponents and fit record), `configs/rwsc.yaml` (v3 loss settings since 2026-11-21), `configs/rwsc_v2.yaml` (the settings of the first C and D), `configs/final_runs.yaml` (runs per condition and seed, pairs for the reading rule).

## Configs

**`configs/detector.yaml`**

| Setting | Value |
|---|---|
| model | `yolo26s.pt` |
| imgsz, epochs, batch | 640, 50, 16 |
| seed, deterministic | 0, true |
| patience | 100 (no early stopping) |
| hsv_h, hsv_s, hsv_v | 0.0, 0.3, 0.4 |
| jpeg_aug | quality 60–95, p 0.5 |
| PIDray split | val_fraction 0.1, neg_ratio 0.25, seed 0 |

**`configs/synthesis.yaml`**

| Setting | Value |
|---|---|
| seed | 0 |
| n_per_class | 1000 |
| scale_range | [0.4, 1.5] |
| min_inside | 0.9 |
| pairings | `data/synth/pairings.csv` |

**`configs/rwsc.yaml`**

| Setting | Value |
|---|---|
| fusion | rwsc |
| channels, mid_channels | 64, 32 |
| crop, batch, iterations | 256, 8, 12000 |
| lr, seed | 1e-4, 0 |
| amp | true (bf16) |
| w1, w2 | 1, 1 |
| lambda_ll | 30 |
| lambda_bg | 0 |
