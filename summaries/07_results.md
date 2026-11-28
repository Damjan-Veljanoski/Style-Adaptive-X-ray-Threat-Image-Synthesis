# 7. Results

All numbers are measured; nothing is estimated.

- **Final results (2026-11-22): section 7.0.** Conditions A, B, B+, C3 and D3 with detector seeds 0, 1, 2 (D-023), pairing file v2. Source: `runs/analysis/seeds_comparison.md` (`python scripts/compare_seeds.py`), copied to `report_assets/10_final/` and `report_assets/09_tables/final_*`.
- **First round (midterm): sections 7.1 to 7.8.** A, B, C v2 and D v2 with seed 0 only. Full tables: `results/comparison_v2.md`. Run summaries: `results/summary_exp*.md`. The first-round C and D used the v2 generators, whose items are dotted and over-saturated (L-017); they are kept as historical results.
- Pairing-file v1 numbers are in `results/comparison_v1_flipbug.md`.

## 7.0 Final comparison over three seeds

Conditions: **A** real only; **B** + 3,000 multiplicative composites; **B+** + 3,000 multiplicative composites of calibrated items (D-021, D-022); **C3** + 3,000 RWSC-Fusion v3 images; **D3** + 3,000 images of the concat ablation with the same v3 losses (D-024). Same pairings and labels for all synthetic sets; same detector settings; only the seed differs between the three runs of a condition.

**Reading rule.** A difference between two conditions is called *supported* only if their three-seed ranges (minimum to maximum) do not overlap; otherwise it is *inconclusive*. With three seeds per condition, two identical conditions give non-overlapping ranges by chance in 10% of comparisons (L-021), so single supported cells are weak evidence.

### 7.0.1 mAP50-95, mean ± standard deviation over seeds

| condition | test_easy | test_hard | test_hidden | val |
|---|---|---|---|---|
| A | 0.704 ± 0.010 | 0.753 ± 0.003 | 0.609 ± 0.018 | 0.881 ± 0.003 |
| B | 0.767 ± 0.013 | 0.775 ± 0.005 | 0.627 ± 0.017 | 0.892 ± 0.002 |
| B+ | 0.752 ± 0.005 | 0.770 ± 0.004 | 0.612 ± 0.011 | 0.891 ± 0.001 |
| C3 | **0.769 ± 0.009** | **0.777 ± 0.006** | 0.618 ± 0.007 | 0.892 ± 0.004 |
| D3 | 0.751 ± 0.010 | 0.768 ± 0.007 | 0.611 ± 0.005 | 0.892 ± 0.002 |
| C v2 (one seed) | 0.731 | 0.760 | 0.599 | 0.891 |
| D v2 (one seed) | 0.752 | 0.776 | 0.611 | 0.891 |

Per class (test_easy / test_hard / test_hidden):

| condition | knife | wrench | scissors |
|---|---|---|---|
| A | 0.308 ± 0.029 / 0.534 ± 0.005 / 0.322 ± 0.036 | 0.946 ± 0.004 / 0.909 ± 0.003 / 0.941 ± 0.005 | 0.857 ± 0.010 / 0.818 ± 0.006 / 0.564 ± 0.022 |
| B | 0.490 ± 0.029 / 0.575 ± 0.014 / 0.356 ± 0.031 | 0.933 ± 0.014 / 0.917 ± 0.003 / 0.945 ± 0.002 | 0.878 ± 0.003 / 0.832 ± 0.002 / 0.579 ± 0.018 |
| B+ | 0.443 ± 0.026 / 0.561 ± 0.010 / 0.342 ± 0.027 | 0.941 ± 0.013 / 0.917 ± 0.000 / 0.941 ± 0.005 | 0.870 ± 0.005 / 0.831 ± 0.005 / 0.554 ± 0.012 |
| C3 | 0.489 ± 0.021 / 0.580 ± 0.015 / 0.348 ± 0.011 | 0.937 ± 0.013 / 0.919 ± 0.003 / 0.935 ± 0.008 | 0.882 ± 0.006 / 0.832 ± 0.004 / 0.571 ± 0.022 |
| D3 | 0.437 ± 0.035 / 0.555 ± 0.021 / 0.335 ± 0.019 | 0.938 ± 0.006 / 0.917 ± 0.001 / 0.939 ± 0.005 | 0.879 ± 0.000 / 0.831 ± 0.001 / 0.557 ± 0.020 |

Per-seed overall values (seed 0 / 1 / 2):

| condition | test_easy | test_hard | test_hidden |
|---|---|---|---|
| A | 0.713 / 0.693 / 0.706 | 0.752 / 0.757 / 0.751 | 0.598 / 0.599 / 0.630 |
| B | 0.778 / 0.753 / 0.771 | 0.780 / 0.771 / 0.774 | 0.616 / 0.618 / 0.646 |
| B+ | 0.753 / 0.756 / 0.746 | 0.774 / 0.766 / 0.770 | 0.612 / 0.602 / 0.623 |
| C3 | 0.765 / 0.764 / 0.779 | 0.776 / 0.783 / 0.771 | 0.610 / 0.623 / 0.622 |
| D3 | 0.756 / 0.758 / 0.740 | 0.772 / 0.771 / 0.760 | 0.616 / 0.608 / 0.608 |

Other metrics, all classes, mean over seeds (test_easy / test_hard / test_hidden):

| condition | mAP50 | precision | recall |
|---|---|---|---|
| A | 0.816 / 0.876 / 0.737 | 0.780 / 0.903 / 0.835 | 0.783 / 0.819 / 0.698 |
| B | 0.886 / 0.896 / 0.749 | 0.852 / 0.929 / 0.873 | 0.845 / 0.840 / 0.701 |
| B+ | 0.873 / 0.891 / 0.736 | 0.842 / 0.924 / 0.876 | 0.834 / 0.835 / 0.697 |
| C3 | 0.887 / 0.896 / 0.746 | 0.861 / 0.921 / 0.860 | 0.850 / 0.842 / 0.711 |
| D3 | 0.864 / 0.886 / 0.736 | 0.838 / 0.922 / 0.879 | 0.832 / 0.833 / 0.687 |

### 7.0.2 Which differences are supported (mAP50-95; 12 cells per pair)

| pair | supported cells | inconclusive |
|---|---|---|
| A vs B | 7: test_easy all (+0.063), knife (+0.183), scissors (+0.020); test_hard all (+0.021), knife (+0.042), wrench (+0.009), scissors (+0.014) | 5, including all of test_hidden |
| A vs B+ | 6: test_easy all (+0.048), knife (+0.136); test_hard all (+0.016), knife (+0.028), wrench (+0.008), scissors (+0.013) | 6 |
| A vs C3 | 7: test_easy all (+0.066), knife (+0.181), scissors (+0.025); test_hard all (+0.023), knife (+0.046), wrench (+0.010), scissors (+0.013) | 5 |
| A vs D3 | 6: test_easy all (+0.047), knife (+0.129), scissors (+0.021); test_hard all (+0.014), wrench (+0.008), scissors (+0.013) | 6 |
| B vs B+ (the calibration) | 2, both with **B higher**: test_easy knife (−0.047), scissors (−0.008) | 10 |
| B+ vs C3 (the network) | 3, all with **C3 higher**: test_easy all (+0.018), knife (+0.046), scissors (+0.012) | 9 |
| C3 vs D3 (the RWSC module) | 3, all with **C3 higher**: test_easy all (+0.018), knife (+0.052); test_hard knife (+0.025) | 9 |
| B vs C3 | 0 | 12 |

No difference is supported on test_hidden for any pair.

**Caution for the rows "B+ vs C3" and "C3 vs D3".** These verdicts use the first RWSC generator instance only. A second instance of the same generator (section 7.0.9) scores 0.757 ± 0.004 on test_easy and is not distinguishable from B+ or D3, so C3's lead in those two rows is within generator-to-generator variation and should not be claimed.

### 7.0.3 Real test knives by predicted class, seed-0 runs (`scripts/knife_confusion.py`)

| split (knives) | A | B | B+ | C v2 | D v2 | C3 | D3 |
|---|---|---|---|---|---|---|---|
| test_easy (928): → knife / → scissors / missed | 440 / 112 / 375 | 652 / 48 / 228 | 596 / 44 / 288 | 508 / 40 / 380 | 548 / 77 / 302 | 608 / 39 / 281 | 570 / 52 / 306 |
| test_hard (829): → knife | 521 | 565 | 551 | 515 | 544 | 544 | 541 |
| test_hidden (502): → knife | 168 | 189 | 190 | 178 | 181 | 196 | 182 |

### 7.0.4 Item calibration (D-021; `configs/calibration.yaml`)

| class | exponent R / G / B | Wasserstein distance to real train items before → after, R / G / B (grey levels) |
|---|---|---|
| knife | 3.5 / 2.5 / 2.0 | 46.9 → 5.9, 38.9 → 11.1, 24.9 → 13.2 |
| wrench | 3.25 / 2.5 / 3.0 | 31.9 → 11.5, 42.5 → 10.5, 39.2 → 18.2 |
| scissors | 1.0 / 1.0 / 1.0 | 13.0, 16.3, 15.3 (unchanged, L-018) |

### 7.0.5 Synthesis quality of all six sets

Item statistics inside the item mask (saturation / value / share V > 200 / high-frequency energy; 120 pairings per class, real = 200 train instances per class; `runs/analysis/synth_quality_v3.md`):

| class | real train | B | B+ | C v2 | D v2 | C3 | D3 |
|---|---|---|---|---|---|---|---|
| knife | 162 / 119 / 0.13 / 12.3 | 121 / 141 / 0.20 / 6.9 | 172 / 108 / 0.06 / 4.8 | 188 / 174 / 0.45 / 19.4 | 173 / 158 / 0.30 / 7.5 | 175 / 110 / 0.05 / 5.1 | 175 / 109 / 0.04 / 4.9 |
| wrench | 119 / 58 / 0.11 / 10.2 | 145 / 96 / 0.08 / 6.0 | 199 / 48 / 0.04 / 4.3 | 205 / 124 / 0.19 / 13.3 | 206 / 115 / 0.14 / 8.0 | 192 / 49 / 0.04 / 4.3 | 199 / 47 / 0.03 / 4.1 |
| scissors | 128 / 163 / 0.43 / 11.8 | 108 / 163 / 0.36 / 9.5 | 108 / 163 / 0.36 / 9.5 | 164 / 191 / 0.61 / 14.8 | 146 / 173 / 0.41 / 7.6 | 111 / 163 / 0.34 / 9.9 | 111 / 164 / 0.35 / 9.7 |

Other measures:

| measure | B | B+ | C v2 | D v2 | C3 | D3 |
|---|---|---|---|---|---|---|
| FID, item crops vs real train crops (real vs real: 13.93) | 22.69 | 23.00 | 23.60 | 24.69 | 22.97 | 23.04 |
| KID × 1000 (real vs real: 0.00 ± 0.16) | 3.84 | 4.46 | 4.72 | 6.35 | 4.46 | 4.52 |
| Q^AB/F, crop around the item | 0.803 | 0.775 | 0.739 | 0.757 | 0.778 | 0.776 |
| edge intensity, crop around the item | 95.1 | 97.8 | 96.7 | 97.9 | 97.6 | 97.2 |
| raw network output vs bag > 8 px outside the item: MAE / PSNR / SSIM | n/a | n/a | 6.11 / 28.5 dB / 0.828 | 12.18 / 21.3 dB / 0.754 | 2.02 / 37.2 dB / 0.988 | 3.01 / 34.3 dB / 0.976 |
| colour check on 48 triplets: outMAE; R / G / B ratio to the reference inside the item | n/a | reference | 6.24; 0.97 / 1.05 / 0.96 | 12.17; 0.97 / 1.05 / 0.98 | 2.17; 1.00 / 1.04 / 1.02 | 3.15; 1.01 / 1.03 / 1.01 |

- B and B+ are scored against different item sources for Q^AB/F (raw and calibrated item), so their values are not a ranking of the two.
- The paper reports MAE 1.938 and PSNR 39.08 dB outside the item for its model, and Q^AB/F 0.647 / edge intensity 81.4 on whole images of its own data.
- C3's images differ from B+'s by 5.0 grey levels (mean absolute) inside the item and 1.1 in a 6-px ring around it; D3's by 4.9 and 1.7 (`runs/analysis/pixelwise_vs_multiplicative_cal.csv`).
- By class, overlap, scale and location (`runs/analysis/fusion_metrics_binned.md`): Q^AB/F falls with overlap density for every method (C3: 0.812 low, 0.742 high); size and location change it by at most 0.014; the v2 RWSC dot pattern is present in every bin (high-frequency energy 14.2–17.0), and v3 stays within 0.5 of B+ in every bin.

### 7.0.6 Gates for the generators (train-split images only; thresholds fixed before any new detector result)

| gate | RWSC v2 | concat v2 | RWSC v3 | concat v3 |
|---|---|---|---|---|
| G1 high-frequency energy ≤ 1.3 × real (knife / wrench / scissors) | fail / fail / pass | pass | pass | pass |
| G2 bright share ≤ reference + 0.05 | fail | fail | pass | pass |
| G3 saturation and value within 15 of the reference | fail | fail | pass | pass |
| G3 no further from real than B (knife / wrench / scissors) | fail | fail | pass / fail / fail | pass / fail / fail |
| G4 outMAE ≤ 3 | 6.24 fail | 12.17 fail | 2.17 pass | 3.15 fail |
| G5 channel ratios 0.93–1.07 | pass | pass | pass | pass |
| G6 visual check | fail (dots) | fail (outlines) | pass | pass |
| G7 FID ≤ reference + 1.5 | n/a | n/a | pass | pass |

The gates that v3 does not meet are explained in L-020: the wrench condition fails for the reference itself, the scissors condition is missed by 0.04 grey levels, and concat v3 misses G4 by 0.15.

### 7.0.7 Fusion-loss tests (6,000 iterations each; `runs/analysis/loss_tests.md`)

| run | added to the v2 losses | outMAE | R / G / B | knife ΔS / ΔV | wrench ΔS / ΔV | scissors ΔS / ΔV |
|---|---|---|---|---|---|---|
| `t3L_base` | nothing | 7.3 | 0.97 / 1.06 / 1.02 | +33 / +15 | +26 / +14 | +47 / +22 |
| `t3L_noamp2` | nothing, fp32 instead of bf16 | 7.7 | 0.99 / 1.05 / 1.01 | +34 / +14 | +26 / +14 | +49 / +21 |
| `t3L_ms` | luminance windows 1, 3, 7 | 5.5 | 0.97 / 1.11 / 1.01 | +24 / +10 | +20 / +17 | +32 / +12 |
| `t3L_ms_grad` | + log-gradient term | 5.8 | 0.93 / 1.08 / 1.01 | +14 / +4 | +13 / +4 | +13 / −2 |
| `t3L_ms_grad_csdmask` | + masked correlation L_CSD, λ_bg 1 | 5.2 | 0.92 / 1.11 / 1.01 | +15 / +5 | +18 / +6 | +12 / −1 |
| `t3L_ms_grad_eps6` | windows + log-gradient, L_LL ε 10⁻⁶ | 5.7 | 0.91 / 1.06 / 0.99 | +15 / +1 | +15 / 0 | +15 / −4 |
| `t3L_ms_grad_csdpoint` | + pointwise saturation term, λ_bg 1 | 4.7 | 0.98 / 1.03 / 1.02 | +3 / +1 | −4 / +1 | +3 / −2 |
| **`t3L_point_bg10`** (chosen, D-024) | pointwise, λ_bg 10 | 3.3 | 0.98 / 1.03 / 1.02 | +2 / +2 | −4 / +1 | +4 / −2 |
| `t3L_point_eps6_bg10` | pointwise, λ_bg 10, ε 10⁻⁶ | 3.2 | 0.96 / 1.02 / 1.00 | +5 / −1 | +5 / −2 | +3 / −5 |
| `t3L_point_eps6_bg30` | pointwise, λ_bg 30, ε 10⁻⁶ | 3.1 | 0.94 / 1.01 / 0.99 | +5 / −1 | +5 / −1 | +4 / −6 |

ΔS / ΔV = item saturation / value minus the calibrated composite, in grey levels.

### 7.0.8 Run times of the final round (RTX 5070)

| job | time |
|---|---|
| Detector, synthetic conditions (14,650 images), 12 runs | 96–105 min each including evaluation |
| Detector, A seeds 1 and 2 (11,650 images) | 77 min each |
| `rwsc_v3` / `concat_v3` training (12,000 iterations, bf16) | 49.6 / 39.6 min |
| One 6,000-iteration loss test | 25 min (49 min in fp32) |
| Rendering 3,000 images with a v3 network | 1.5 min |
| Calibration fit, rendering B+, quality check | about 1 min each (CPU) |

### 7.0.9 Optional conditions and the second generator instance (2026-11-22 and 2026-11-23)

Not part of the main comparison. All use the calibrated items, the same pairings and the same detector settings, with detector seeds 0, 1, 2.

| condition | what differs | test_easy | test_hard | test_hidden | test_easy knife |
|---|---|---|---|---|---|
| C3-g1 | RWSC v3 generator trained again with generator seed 1 (`runs/rwsc/rwsc_v3_g1`) | 0.757 ± 0.004 | 0.774 ± 0.005 | 0.616 ± 0.006 | 0.468 ± 0.027 |
| E | RWSC v3 without the edge-attention module (`rwsc_v3_noea`) | 0.756 ± 0.003 | 0.771 ± 0.003 | 0.611 ± 0.012 | 0.462 ± 0.014 |
| F | B+ plus the bag's fine-scale layer under the item (`multnoise_cal`) | 0.763 ± 0.019 | 0.774 ± 0.004 | 0.614 ± 0.023 | 0.479 ± 0.055 |
| for comparison: C3 | first generator instance | 0.769 ± 0.009 | 0.777 ± 0.006 | 0.618 ± 0.007 | 0.489 ± 0.021 |
| B+ | calibrated composite | 0.752 ± 0.005 | 0.770 ± 0.004 | 0.612 ± 0.011 | 0.443 ± 0.026 |
| D3 | concat ablation | 0.751 ± 0.010 | 0.768 ± 0.007 | 0.611 ± 0.005 | 0.437 ± 0.035 |

Per-seed overall values on test_easy: C3 0.765 / 0.764 / 0.779; C3-g1 0.761 / 0.756 / 0.754; E 0.752 / 0.759 / 0.758; F 0.762 / 0.783 / 0.745; B+ 0.753 / 0.756 / 0.746; D3 0.756 / 0.758 / 0.740.

- **Two instances of the same generator:** same image measures (FID 22.97 and 22.97; item statistics within 2 grey levels; background MAE 2.02 and 2.31), but the rule calls their detectors different on test_easy overall (0.764–0.779 against 0.754–0.761). C3-g1 is inconclusive against B+ in 11 of 12 cells and against D3 in all 12. The first instance's supported lead over B+ and D3 (7.0.2) is therefore within generator-to-generator variation and is not claimed.
- **Edge attention (E):** no measurable effect on the images (background MAE 1.97 against 2.02, PSNR 37.3 against 37.2 dB, FID 22.96 against 22.97) or on the detector (within 0.005 of C3-g1 in the mean on every test set).
- **Noise layer (F):** best FID of all sets (22.02; B+ 23.00, B 22.69) and item texture closer to real (knife high-frequency energy 8.1 against 4.8 for B+; real 12.3), but inconclusive against B+ in 11 of 12 cells, with the widest seed spread of any condition (0.745–0.783 on test_easy, 0.588–0.632 on test_hidden).
- **Adversarial style term:** tried twice on the v3 losses (weights 1.0 and 0.2). FID 22.61 and 22.88 against 22.97, but gates failed (items 9–14% too bright and handles recoloured at 1.0; green ratio 1.075 against the 1.07 limit at 0.2), so no detector was trained (L-022).
- **Real items per split** (reporting only, read after all generator decisions; `runs/analysis/item_stats_by_split.md`): mean value of real knives 119 in the train split, 182 in test_easy, 133 in test_hard, 83 in test_hidden; high-frequency energy 12.3, 12.6, 13.3, 4.7. The test sets are rendered differently from the train split and from each other.

---

The sections below are the first round (midterm), kept unchanged.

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
