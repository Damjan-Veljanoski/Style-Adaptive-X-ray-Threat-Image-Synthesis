# 5. Implementation

## 5.1 Synthesis protocol and pairing file (D-017; `src/xray_tip/synthesis.py`)

Every random choice is made once and stored in `data/synth/pairings.csv`. B, C and D render from the same file, so they differ **only** in how the item is blended (D-006).

For each of 3,000 samples (class order shuffled, 1,000 per class):

1. **Item.** The next item of that class in a shuffled, cycled list, so every item is used about equally often.
2. **Background.** The next unused image from the shuffled background pool.
3. **Rotation and flip.** A rotation angle uniform in 0–360° and a horizontal flip with p = 0.5.
4. **Size.** A target long side drawn from the real PIDray training boxes of the same class (medians: knife 177 px, wrench 188 px, scissors 168 px). The scale is target / `rotated_long_side(item, angle, flip)`, clipped to 0.4–1.5×.
5. **Position.** Up to 60 random positions, accepting the first one where at least 90% of the item lies on the bag region. If none works, the next background is tried.
6. **Label.** The YOLO box is computed from the transformed mask (alpha ≥ 0.5), not from the pairing values.

**Bag region (`bag_mask`).** The steps are:

1. 5×5 median filter. PIDray has fine speckle noise; without the filter the "bag" covered the whole image, which was a bug found on 2026-10-24.
2. Grey < 225.
3. Morphological open and close.
4. Largest component, with holes filled.
5. Dilate by 31 px to include the bag's faint outer layers.

**Item transform (`transform_item`).** The order is flip → resize (area interpolation when shrinking) → rotate on an enlarged canvas (white border) → crop with 3 px padding. Then comes a feathered alpha: a Gaussian with σ 0.7 on the binary mask, giving about a 1 px edge (D-008).

**The L-015 bug and fix.** `rotated_long_side` originally ignored the flip. Flipped items were therefore scaled using the long side of the *unflipped* rotation, and came out 0.72–1.35× the target. It was fixed by mirroring x before rotating. The pairing file was regenerated (v2), and B, C and D were re-rendered and retrained.

## 5.2 Multiplicative TIP (experiment B)

X-ray transmission follows Beer–Lambert, I = I0·exp(−μh). For stacked objects the transmitted intensities multiply, so per colour channel:

```
out = bag · (1 − α) + (bag · item / 255) · α
```

White item pixels (full transmission) leave the bag unchanged. This makes the unlabelled loop interiors (L-014) harmless. Alpha pasting (`out = item` inside the mask) is implemented only for figures.

## 5.3 RWSC-Fusion reimplementation (experiment C; D-018, L-013, L-016; `src/xray_tip/rwsc.py`)

No official code or weights exist, so the network was implemented from the paper's text and figures.

**Network (`FusionNet`, 0.67M parameters).** There is no downsampling: the network trains on 256×256 crops and runs on any size.

- **Shared encoder**, applied to the item image I_f (white outside the item) and to the bag I_b:
  - Conv 3→32;
  - EA-Dense block: an edge-attention map `w = sigmoid(mean_c |AvgPool3x3(F) − F|)` followed by 4 densely connected 3×3 convs with growth 16;
  - Conv → 64 channels, LeakyReLU 0.2.
- **RWSC module**, region-wise style control:
  1. F_fb = 1×1 conv of [F_f, F_b].
  2. Mean maps by **mask average pooling** inside the item mask, and deviation maps F_fb − mean.
  3. Separate 3×3 convs predict γ_fb and β_fb.
  4. The same is done on F_b, pooled *outside* the mask, to give γ_b and β_b.
  5. γ = M·γ_fb + (1−M)·γ_b, and the same for β.
  6. Output = γ · InstanceNorm(F_b) + β.
- **Decoders**, each Conv → EA-Dense → Conv → sigmoid:
  - one shared decoder reconstructs I_f and I_b;
  - one decodes the fused image I_fb.

**Choices the paper leaves open** (L-013):

- channel widths;
- LeakyReLU activations;
- instance norm instead of batch norm;
- separate γ and β convs;
- background pooling outside the mask;
- a shared reconstruction decoder;
- fixed exponents w1 = w2 = 1 instead of the paper's per-channel estimates.

**Losses** (paper Eq. 14–18; 7×7 local means):

```
L_LL    = 1 − mean[ log l(I_f, I_fb, w1) + log l(I_b, I_fb, w2) ],
          l(x, y, w) = (2 μx μy + ε) / (μx^(4w) + μy² + ε)
          → optimum μ_fb = μ_f^w1 · μ_b^w2 = μ_f · μ_b  (the multiplicative X-ray rule for w1 = w2 = 1)
L_CSD   = 1 − [CC(D_f, 1 − S_f) + CC(D_b, 1 − S_b)] / 2,
          D_b = (1 − S_fb) / (1 − S_f),  D_f = (1 − S_fb) / (1 − S_b),  S = HSV saturation, CC = correlation
L_recon = |I_f − Ĩ_f|₁ + |I_b − Ĩ_b|₁
total   = λ_LL · L_LL + L_CSD + L_recon (+ λ_bg · L1 to the bag > 3 px outside the item; off)
```

**Sanity check before training.** The losses score the multiplicative composite better than alpha pasting or the plain bag:

| | multiplicative | alpha paste | plain bag |
|---|---|---|---|
| L_LL | 0.960 | 0.971 | 0.964 |
| L_CSD | 0.315 | 0.548 | 0.553 |

**The λ_LL = 30 deviation (L-016).** With the paper's equal weights the network recoloured both item and bag: blue metal turned red/orange and blades turned green/cyan.

- **Cause:** L_CSD is built from HSV saturation and correlations, so it is blind to hue. It strongly preferred the network's output (0.14) over the physically correct composite (0.43).
- **Why L_LL didn't stop it:** with fixed exponents L_LL barely separated correct from swapped colours (1.089 vs 1.178).
- **Choice:** four 1,500-iteration variants were tested (see 07). λ_LL = 30 was chosen because it was closest to the multiplicative rule and had no hue swaps.
- **Status:** this is a deviation from the paper, still pending team confirmation.

**Training (`scripts/train_rwsc.py`, `configs/rwsc.yaml`).**

- Unsupervised: no ground-truth fused images exist.
- 12,000 iterations × batch 8 = 96,000 random triplets from `TripletDataset`. Each triplet is a lab item with a random rotation, a flip and a 0.5–1.3× scale (capped to fit), placed on the bag region of a random background, then cropped 256×256 around the item with ±20 px jitter.
- Adam, lr 1e-4, cosine decay, gradient clipping at 1.0, seed 0.
- bf16 autocast for the network, losses in fp32. This brought the time from 0.47 to 0.26 s per iteration. Peak memory is 10.7 GB, so RWSC training cannot share the GPU with a detector run.
- About 50 min per run on the RTX 5070.

**Inference (`Fuser`).**

1. Crop around the item: the box plus 32 px, at least 256×256, at native resolution.
2. Run the network.
3. Blend the output back with a weight from the item mask dilated by 7 px and blurred with σ 1.5.

Pixels away from the item keep the original bag exactly. The labels are the same as B's.

## 5.4 Ablation (experiment D)

`ConcatFusion` replaces the RWSC module: a 1×1 conv of [F_f, F_b], then LeakyReLU, then a 3×3 conv. There is no mask pooling and no region-wise modulation. Everything else is identical: encoder, decoders, losses, λ_LL = 30, iterations and seed. It has 0.41M parameters and trained in 40.4 min. The run is `runs/rwsc/concat`.

The planned second ablation (removing edge attention) was not run.

## 5.5 Detector (D-006, D-011, D-013; `src/xray_tip/detector.py`, `configs/detector.yaml`)

The detector settings are identical for A–D:

| Setting | Value |
|---|---|
| Model | YOLO26s, COCO-pretrained (Ultralytics 8.4.175) |
| Image size | 640 px |
| Training | 50 epochs, batch 16, seed 0, deterministic |
| Early stopping | none (patience 100), so every condition gets the same budget |
| Checkpoint | `best.pt` selected on validation mAP50-95 |
| Colour augmentation (D-011) | no hue shift (`hsv_h 0`); saturation jitter 0.3 instead of 0.7; brightness 0.4. In X-ray pseudo-colour, hue encodes material. |
| JPEG augmentation (D-008) | quality 60–95, p 0.5, on all training images, real and synthetic, so JPEG artifacts from the lab scans can't become a "threat" cue |
| Evaluation | val, test_easy, test_hard, test_hidden; per class: mAP50-95, mAP50, precision, recall |

Training took 76.5 min for A (11,650 images) and 92–95 min for B, C and D (14,650 images). Evaluation takes about 2.5 min.

## 5.6 Analysis measures (`scripts/analyze_synthesis.py`, `compare_runs.py`, `knife_confusion.py`, `eval_rwsc_colour.py`)

- **Detection.**
  - Per-split, per-class metrics against A (`compare_runs.py`).
  - Knife confusion (`knife_confusion.py`): for each real test knife, the class of the highest-scoring prediction with IoU ≥ 0.5 and score ≥ 0.25, or "missed". Prediction category ids in `predictions.json` are 1-based.
- **FID / KID.** Inception v3 features of square item crops with 25% context. The 3,000 synthetic crops are compared with 3,000 real PIDray **train** crops (1,000 per class). KID uses 50 subsets of 500. There is no real-vs-real reference value yet.
- **Background preservation.** The raw network output against the bag, on pixels more than 8 px from the item, over 300 pairings: MAE in grey levels and PSNR. In the rendered images these pixels are the original bag anyway, so this measures the network itself.
- **Style.** Mean HSV hue, saturation and value on item pixels: lab items, real PIDray items (300 per class), and the synthetic sets.
- **Colour fidelity** (`eval_rwsc_colour.py`). 48 random triplets (seed 999; new combinations from the same item and background pools as training), with three measures: outMAE (more than 3 px outside the item, against the bag), inMAE against the multiplicative composite, and the per-channel ratio to multiplicative inside the item.

## 5.7 Final experiments (2026-11-21 onward; D-020 to D-024)

Sections 5.1 to 5.6 describe the first round (B, C v2, D v2). The final round keeps the pairing file, the labels and the detector settings and changes three things.

**Item calibration (D-021; `synthesis.calibrate_item`, `scripts/fit_item_calibration.py`).**

- Real PIDray metal is near-black; our lab scanner renders the same metal mid-blue (L-003). Each item image is raised to a per-class, per-channel exponent, `255·(item/255)^k`, before blending or fusion. This is the paper's item exponent w1 (Eq. 12) applied to the image; white stays white.
- Fit: for each class and channel, k on the grid 1.0, 1.25, …, 4.0 that minimises the 1-D Wasserstein distance between the channel values of `bag × (item/255)^k` on 300 pairings and of 300 real train-split instances.
- Result (`configs/calibration.yaml`): knife R/G/B 3.5 / 2.5 / 2.0, wrench 3.25 / 2.5 / 3.0, scissors 1 / 1 / 1. Scissors stay unchanged because real scissors are bimodal and no single exponent fits them (L-018).
- **B+** (D-022) is the multiplicative composite of the calibrated items (`data/synth/multiplicative_cal`). It separates the effect of the calibration (B vs B+) from the effect of the network (B+ vs C3).

**v3 fusion losses (D-020, D-024; `rwsc.losses`, `configs/rwsc.yaml`).**

- Why: the v2 losses compare only 7×7 means, and L_CSD is a scale-invariant correlation, so the network could dither the item and raise its saturation without penalty (L-017). The pattern appears only after about 2,000 iterations, so the 1,500-iteration tests of the first round did not show it.
- The network receives the calibrated item, so with w1 = w2 = 1 the luminance target is the B+ composite.
- Loss: `30·L_LL + L_sat + L_recon + 10·L_grad + 10·L_bg`.
  - `L_LL` is averaged over windows 1, 3 and 7 (window 1 is per pixel).
  - `L_sat = |(1 − S_fb) − (1 − S_f')(1 − S_b)|` on the item mask dilated by 7 px. It replaces the paper's correlation form, which leaves saturation about 15 grey levels too high even when restricted to the item region.
  - `L_grad` = L1 between the spatial gradients of `log(I_fb + ε)` and `log(I_f'·I_b + ε)` on the same region (from the paper's Eq. 3–4; ε 0.02). It is exactly zero for the composite.
  - `L_bg` = L1 to the bag more than 3 px outside the item.
- Chosen from nine 6,000-iteration tests on train-split image gates only (`runs/analysis/loss_tests.md`); no detector or test result was used. bf16 was ruled out as a cause with an fp32 control.
- Architecture, optimiser, iterations and seed are unchanged (D-018). `rwsc_v3` trained in 49.6 min, `concat_v3` in 39.6 min.

**Seeds (D-023).** A, B, B+, C3 and D3 are each trained with detector seeds 0, 1 and 2 (`run_detector.py --seed`). The synthetic sets are the same for every seed. A difference between two conditions is called supported only if their three-seed ranges do not overlap.

**Checks.** `scripts/check_run.py` runs after every job: for a detector run the canaries (validation mAP50-95 in 0.87–0.90, wrench ≥ 0.90 on test_easy and test_hard, a repeated seed within 0.04 of seed 0), for a generator the loss log, for a rendered set the counts, the labels (byte-identical to B's) and the untouched background.

**Further measures.** Q^AB/F and edge intensity on the crop around the item with the item and the bag as sources (`analyze_fusion_metrics.py`); SSIM next to MAE and PSNR for the background; a real-vs-real FID/KID reference; item-region statistics and high-frequency energy (`check_synth_quality.py`).
