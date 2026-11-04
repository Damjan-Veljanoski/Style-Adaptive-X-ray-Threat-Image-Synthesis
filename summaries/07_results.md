# 7. Results

All numbers are measured; nothing is estimated. Every detector run uses seed 0 and was run **once**.

- Current results use pairing file **v2**. Full tables: `results/comparison_v2.md`. Run summaries: `results/summary_exp*.md`.
- First-round (v1) numbers are in `results/comparison_v1_flipbug.md`.

## 7.1 Detection: overall mAP50-95 on the real test sets

| exp | training data | val | test_easy | test_hard | test_hidden |
|---|---|---|---|---|---|
| A | real only (11,650) | 0.879 | 0.713 | 0.752 | 0.598 |
| B | + 3,000 multiplicative TIP | 0.894 | **0.778** (+0.065) | **0.780** (+0.028) | **0.616** (+0.018) |
| C | + 3,000 RWSC-Fusion | 0.891 | 0.731 (+0.018) | 0.760 (+0.007) | 0.599 (+0.001) |
| D | + 3,000 concat ablation | 0.891 | 0.752 (+0.040) | 0.776 (+0.023) | 0.611 (+0.013) |

## 7.2 Per class, mAP50-95

| split | exp | knife | wrench | scissors |
|---|---|---|---|---|
| test_easy | A | 0.339 | 0.942 | 0.858 |
| | B | **0.521** | 0.938 | 0.875 |
| | C | 0.384 | 0.919 | **0.890** |
| | D | 0.421 | **0.950** | 0.887 |
| test_hard | A | 0.535 | 0.910 | 0.811 |
| | B | **0.588** | **0.920** | **0.831** |
| | C | 0.538 | 0.915 | 0.825 |
| | D | 0.580 | **0.920** | 0.827 |
| test_hidden | A | 0.288 | 0.938 | **0.568** |
| | B | **0.341** | 0.945 | 0.562 |
| | C | 0.319 | 0.941 | 0.537 |
| | D | 0.335 | **0.946** | 0.552 |

**Knives are the weakest class** in every condition: 0.29–0.54 on the test sets, against 0.88 on validation (L-012). Wrench is about 0.92–0.95 everywhere.

## 7.3 Overall mAP50, precision and recall (test_easy / test_hard / test_hidden)

| exp | mAP50 | precision | recall |
|---|---|---|---|
| A | 0.827 / 0.877 / 0.727 | 0.799 / 0.896 / 0.808 | 0.784 / 0.829 / 0.693 |
| B | 0.898 / 0.901 / 0.743 | 0.863 / 0.935 / 0.870 | 0.854 / 0.846 / 0.699 |
| C | 0.839 / 0.876 / 0.721 | 0.813 / 0.929 / 0.871 | 0.810 / 0.817 / 0.662 |
| D | 0.864 / 0.895 / 0.750 | 0.831 / 0.939 / 0.881 | 0.820 / 0.832 / 0.704 |

**Knife on test_easy:**

| exp | mAP50 | recall |
|---|---|---|
| A | 0.529 | 0.393 |
| B | 0.754 | 0.616 |
| C | 0.588 | 0.474 |
| D | 0.631 | 0.499 |

## 7.4 Where real test knives go (`scripts/knife_confusion.py`)

Each count is the class of the best prediction with IoU ≥ 0.5 and score ≥ 0.25, or "missed".

| split (knives) | exp | → knife | → scissors | → wrench | missed |
|---|---|---|---|---|---|
| test_easy (928) | A | 440 | 112 | 1 | 375 |
| | B | **652** | 48 | 0 | **228** |
| | C | 508 | **40** | 0 | 380 |
| | D | 548 | 77 | 1 | 302 |
| test_hard (829) | A | 521 | 60 | 0 | 248 |
| | B | **565** | 50 | 0 | **214** |
| | C | 515 | 38 | 0 | 276 |
| | D | 544 | 47 | 0 | 238 |
| test_hidden (502) | A | 168 | 55 | 0 | 279 |
| | B | **189** | 49 | 0 | **264** |
| | C | 178 | 57 | 0 | 267 |
| | D | 181 | 47 | 0 | 274 |

These counts use a score threshold, so they differ from Experiment A's confusion matrix quoted in L-012 (599 knife, 237 scissors, 81 missed on test_easy), which uses Ultralytics' own matching.

## 7.5 Synthesis quality (v2 sets; `results/fid_kid.csv`, `background_preservation.csv`, `style_comparison.csv`)

| measure | multiplicative (B) | RWSC-Fusion (C) | concat (D) |
|---|---|---|---|
| FID, item crops vs real PIDray (lower is better) | **22.69** | 23.60 | 24.69 |
| KID × 1000 (± std) | **3.84** ± 0.55 | 4.72 ± 0.58 | 6.35 ± 0.70 |
| network output vs bag more than 8 px outside the item: MAE / PSNR | n/a (exactly the bag) | **6.11 / 28.5 dB** | 12.18 / 21.3 dB |

**Item colour statistics** (mean HSV saturation / value on item pixels):

| class | lab items | real PIDray | multiplicative | RWSC | concat |
|---|---|---|---|---|---|
| knife | 77 / 214 | 162 / 118 | 117 / 143 | 187 / 176 | 171 / 160 |
| wrench | 123 / 141 | 113 / 55 | 141 / 96 | 208 / 124 | 206 / 115 |
| scissors | 45 / 224 | 126 / 165 | 111 / 162 | 165 / 188 | 149 / 172 |

- RWSC and concat items are **over-saturated** compared with real items, and all synthetic items are brighter.
- Multiplicative items are closest to real in value for all three classes and in saturation for wrench and scissors. For knives they undershoot (117 vs 162 real), and concat is closer in saturation (171).
- Visual comparison: `report_assets/03_synthesis_before_after/before_after_overview_zoom.jpg`. RWSC items look speckled and over-saturated, for example green scissors.

## 7.6 RWSC-Fusion training and loss variants (`scripts/eval_rwsc_colour.py`, 48 random triplets)

**Final training runs** (12,000 iterations):

| run | iterations | time | final L_LL / L_CSD / recon |
|---|---|---|---|
| `rwsc_v1_paperloss` (λ_LL 1) | 12,000 | 49.9 min | 1.04 / 0.19 / 0.036 |
| `rwsc` (λ_LL 30, used for C) | 12,000 | 50.5 min | 1.002 / 0.229 / 0.031 |
| `concat` (λ_LL 30, used for D) | 12,000 | 40.4 min | n/a |

**Colour fidelity of the loss variants.** outMAE and inMAE are in grey levels; R/G/B is the per-channel ratio inside the item against the multiplicative composite.

| run | settings | outMAE | inMAE vs multiplicative | R / G / B |
|---|---|---|---|---|
| `rwsc_v1_paperloss` | paper weights, 12,000 iterations | 18.8 | 39.5 | 1.12 / 1.21 / 0.77 |
| `t_bg1` | λ_bg 1, 1,500 iterations | 11.4 | 48.7 | 1.11 / 1.51 / 0.47 |
| `t_ll10` | λ_LL 10, 1,500 iterations | 12.3 | 30.9 | 0.96 / 1.22 / 0.91 |
| `t_ll10_bg1` | λ_LL 10 + λ_bg 1, 1,500 iterations | 9.0 | 28.9 | 0.92 / 1.22 / 0.88 |
| `t_ll30` | λ_LL 30, 1,500 iterations | 11.7 | 19.2 | 0.95 / 1.11 / 0.95 |
| **`rwsc`** (C) | λ_LL 30, 12,000 iterations | **6.2** | 31.2 | 0.97 / 1.05 / 0.96 |
| `concat` (D) | λ_LL 30, 12,000 iterations | 12.2 | 23.9 | 0.97 / 1.05 / 0.98 |

**Background preservation of the paper-loss model:** v1 had MAE 17.98 and PSNR 17.6 dB, against 6.11 and 28.5 dB for the λ_LL 30 model. Samples: `report_assets/05_rwsc_training/samples/rwsc_v1_paper_weights_iter012000.jpg` vs `C_rwsc_lambda30_iter012000.jpg`.

## 7.7 First round (v1 pairing file with the item-size bug) vs v2

mAP50-95 on test_easy / test_hard / test_hidden:

| exp | v1 (flip bug) | v2 (fixed) | change |
|---|---|---|---|
| B | 0.770 / 0.777 / 0.625 | 0.778 / 0.780 / 0.616 | +0.008 / +0.003 / −0.009 |
| C | 0.727 / 0.760 / 0.600 | 0.731 / 0.760 / 0.599 | +0.004 / −0.001 / −0.001 |
| D | 0.744 / 0.768 / 0.595 | 0.752 / 0.776 / 0.611 | +0.009 / +0.008 / +0.016 |
| knife B | 0.489 / 0.587 / 0.352 | 0.521 / 0.588 / 0.341 | +0.032 / +0.001 / −0.011 |

Changes are computed from unrounded values. The overall and knife numbers moved by −0.011 to +0.032, and all per-class test numbers by −0.030 to +0.032 (largest drop: C wrench on test_easy). The changes go both ways. The ranking on test_easy and test_hard was B > D > C in both rounds. On test_hidden, v1 had D below C; v2 has B > D > C there too.

## 7.8 Run times (RTX 5070)

| job | time |
|---|---|
| Experiment A detector training | 76.5 min, plus 2.6 min evaluation |
| B / C / D detector training (v2) | 94.4 / 92.5 / 91.8 min, plus 2.5 min evaluation each |
| RWSC-Fusion training | about 50 min (0.26 s per iteration in bf16) |
| concat training | 40 min |
| Rendering 3,000 images | multiplicative about 1 min; RWSC and concat rendering not timed separately |
