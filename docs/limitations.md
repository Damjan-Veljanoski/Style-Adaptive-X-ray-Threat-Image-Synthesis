# Limitations

Known limitations of the data, method, compute and evaluation, with how each is handled. These feed the report's limitations and discussion sections. Refer to entries by ID (e.g., L-003).

Add an entry whenever a constraint, data problem or method weakness is found. When a limitation is resolved or its mitigation changes, update its **Status** line instead of deleting it.

Entry format:

```
## L-xxx: <short title>
- **Date found:** YYYY-MM-DD
- **Area:** data | method | compute | evaluation | process
- **Description:** what the limitation is, with evidence (files, numbers)
- **Impact:** what it could affect in results or claims
- **Mitigation:** what we do about it (link decisions, e.g., D-008)
- **Status:** open | mitigated | resolved | accepted
```

---

## L-001: Lab scans are JPEG only; scanner settings cannot be changed
- **Date found:** 2026-10-11
- **Area:** data
- **Description:** The lab scanner exports 1440×960 JPEGs at about quality 75 with 4:2:0 chroma subsampling (color stored at half resolution). The team is not allowed to change scanner settings, so lossless or raw dual-energy export is unavailable. PIDray images are PNG.
- **Impact:** Block artifacts and slight color bleeding at the edges of thin items. Could affect mask edges, RWSC's saturation loss, and multiplicative TIP. Biggest risk: the detector learning compression artifacts as a threat cue.
- **Mitigation:** D-008 (decode once, PNG-only derivatives, eroded/feathered masks, JPEG augmentation on all training images, matched formats for FID/KID).
- **Status:** mitigated

## L-002: Limited physical specimen diversity in the synthetic source library
- **Date found:** 2026-10-11
- **Area:** data
- **Description:** Synthetic threats come from a small set of physical items: about 3–4 knives, about 3 pairs of scissors and several wrenches. Different orientations are views of the same item, not new items.
- **Impact:** Synthetic data cannot teach the detector about item designs we did not scan. We cannot claim generalization to unseen physical specimens from synthetic data alone.
- **Mitigation:** Real PIDray training and test data provide many additional appearances. Report the specimen count and avoid unseen-specimen claims.
- **Status:** accepted

## L-003: Scanner-style mismatch between the lab scanner and PIDray
- **Date found:** 2026-09-26
- **Area:** data / method
- **Description:** Our scanner renders organics as pale green/beige and metal as deep blue. PIDray was collected on three different machines with their own color, contrast and resolution characteristics.
- **Impact:** Naively pasted items may look out of place, and the detector may learn scanner-specific cues. This is also the core motivation for style-adaptive synthesis.
- **Mitigation:** RWSC-Fusion's region-wise style control. Quantify the gap with a color-distribution comparison (planned midterm figure). Whether detection improves must be shown experimentally.
- **Update 2026-10-24:** measured on item pixels (`runs/analysis/style_comparison.png/.csv`): lab items are much brighter and paler than real PIDray threats (mean HSV value 214 vs 118 and saturation 77 vs 162 for knives; scissors 224 vs 165 and 45 vs 126). Multiplicative TIP moves them part of the way (knives: value 140, saturation 119); real items have many near-black pixels that the lab items lack.
- **Update 2026-11-21:** the gap is mostly item density. Raising the lab item to a power k before multiplying (the paper's w1, Eq. 12) brings knives to the real statistics at k ≈ 2–3 and wrenches at k ≈ 2.5; scissors match at k = 1 (`docs/progress.md`, 2026-11-21). Not applied to any experiment yet (Pending decisions).
- **Update 2026-11-22:** applied as per-class, per-channel exponents (D-021) in B+, C3 and D3. Closing the gap to the real **train** statistics did not help detection: over three seeds B+ is not above B anywhere, and for knives on test_easy it is lower (0.443 ± 0.026 against 0.490 ± 0.029, seed ranges do not overlap). The colour statistics of the training split are therefore not what limits the detector on the test knives; the test knives differ from the training knives in design (L-012). Wrench saturation remains mismatched (L-018).
- **Update 2026-11-22 (reporting only, after all generator decisions):** the real items of the three test sets differ from the train split in rendering: knife mean value 119 in train, 182 in test_easy, 133 in test_hard, 83 in test_hidden (`runs/analysis/item_stats_by_split.md`). A calibration fitted on train statistics moves the lab knives away from the test_easy knives. PIDray's style is not one target, and the train-split-only rule (D-005) cannot see this. Nothing was changed because of it.
- **Status:** open (calibration tested; it reduces the measured style gap to the train split but not the detection gap)

## L-004: Items were scanned inside an empty bag
- **Date found:** 2026-10-11
- **Area:** data
- **Description:** Source items were scanned inside a thin empty bag, not on a bare belt. The bag fabric is faintly visible, and its metal zipper pulls appear dense and blue, like threats.
- **Impact:** Color thresholding picks up zipper pulls as threat pixels. The faint fabric contribution remains inside item masks.
- **Mitigation:** Per-instance masks checked by hand (or SAM-assisted) that exclude zipper pulls and straps. Fabric contribution inside masks is small and accepted.
- **Status:** open

## L-005: Some scans are unusable or contain out-of-scope items
- **Date found:** 2026-10-11
- **Area:** data
- **Description:** Scan 8 is the empty bag, scan 23 is a scan artifact (vertical stripe), and scan 25 is blank. Scan 7 has a possible artifact or cut-off at the bottom edge. Scans 57 and 58 (possibly 56) contain pliers. Scans 42 and 56 contain overlapping items.
- **Impact:** Fewer usable source instances. About 49 usable scans out of 52.
- **Mitigation:** D-007. Record usability per scan in the manifest. Optional rescans (see Pending decisions in decisions.md).
- **Status:** open

## L-006: Scanner clock unset; non-contiguous file numbering
- **Date found:** 2026-10-11
- **Area:** data / process
- **Description:** All scan file names carry the date 2011-01-01 (scanner clock not set). Numbers 1–5 and 22 are missing from the sequence.
- **Impact:** File names cannot be trusted for acquisition date or completeness.
- **Mitigation:** A manifest with stable scan IDs, class, specimen and usability per file. Raw files are kept unchanged.
- **Status:** open

## L-007: Deviation from the brief's data plan
- **Date found:** 2026-10-11
- **Area:** process
- **Description:** The brief describes lab-scanned benign baggage as the primary background data. We use PIDray instead.
- **Impact:** Must be disclosed in the report.
- **Mitigation:** Professor approval obtained (D-001). Synthesis, automatic annotation, ablation and real-image detector evaluation are all retained.
- **Status:** accepted

## L-008: Single shared consumer GPU
- **Date found:** 2026-10-11
- **Area:** compute
- **Description:** One RTX 5070 (12 GB) is shared by three people.
- **Impact:** Detector runs use a PIDray subset. There may be too few random seeds for proper variance estimates. The RWSC-Fusion training budget will be far smaller than the paper's (12,000 training groups from private data).
- **Mitigation:** D-009. Fix the subset and settings early and run overnight. Report seeds and training budget honestly.
- **Update 2026-11-22:** the final comparison has three detector seeds per condition (D-023; 15 runs for A, B, B+, C3, D3). Three seeds are still few (L-021). The generators and the synthetic sets were each produced once (generator seed 0), so the variation of the generator itself is not measured.
- **Update 2026-11-23:** measured for the RWSC generator with a second instance (generator seed 1): the image measures repeat, but the detector mean on test_easy is 0.012 lower (0.757 ± 0.004 against 0.769 ± 0.009), as much as the differences between the calibrated conditions (L-021). The concat generator still exists once.
- **Status:** accepted

## L-009: Expanded PIDray release (with benign images) not downloadable
- **Date found:** 2026-10-11
- **Area:** data
- **Description:** The current PIDray repo (github.com/lutao2021/PIDray) hosts the images only on Baidu Netdisk, which failed for us. Its Google Drive folder has only `annotation.tar.gz` (~16 MB) and `model_weights.zip` (~1 GB). The original release (github.com/bywang2018/security-dataset) is on Google Drive as `pidray.zip` (11 GB): 47,677 images (29,457 train; 18,220 test as easy/hard/hidden) with boxes and masks, but **without** the 76,809 benign images added in the IJCV version.
- **Impact:** No dedicated benign bags for synthesis backgrounds and no benign test images for measuring false positives, unless another source is found.
- **Mitigation:** See Pending decisions in decisions.md. Options: ask the course staff for a local copy of the expanded release; retry Baidu via its desktop client; otherwise use the original release with training images that contain none of our three classes as backgrounds.
- **Update 2026-10-11:** the original release is downloaded and converted. 17,191 train-split images contain none of our classes and form the synthesis background pool (`data/pidray_yolo/splits/backgrounds_train.txt`). Test sets contain many images without our classes, so false alarms still lower precision.
- **Status:** mitigated (pending a possible copy of the expanded release)

## L-010: Automatic masks; labelme polygons have no holes
- **Date found:** 2026-10-11
- **Area:** data
- **Description:** Instance masks were generated automatically (`scripts/build_lab_library.py`): color thresholds plus per-scan seed points chosen by visual review. Scissor finger holes and wrench ring holes are represented in the PNG masks, but the labelme JSON polygons in `data/lab/review/` store only outer outlines.
- **Impact:** Mask edges are approximate (a few pixels), and the review polygons fill the holes if they are converted back to masks.
- **Mitigation:** The PNG masks in `data/lab/masks/` are the authoritative masks. Visually checked overlays are in `data/lab/overlays/`. Masks are eroded or feathered at compositing time (D-008).
- **Update 2026-10-11:** A closer check at full resolution showed the automatic masks are not good enough for compositing: jagged outlines, a 1–2 px halo of background, scissor finger holes broken or filled, wrench openings partly filled. Replaced by hand-drawn polygons (D-012); `hole` polygons represent the holes.
- **Update 2026-10-24:** automatic masks are no longer used at all; the library is built only from hand-drawn labels (D-016).
- **Status:** resolved

## L-011: Validation split is random by image
- **Date found:** 2026-10-11
- **Area:** evaluation
- **Description:** PIDray provides no bag or session IDs, so the validation set is a random 10% of the official train split (`data/pidray_yolo/`, seed 0). Similar-looking bags or repeated items may appear in both train and validation.
- **Impact:** Validation scores may be optimistic. Validation is used only to choose the best epoch, not for reported results. Confirmed in Experiment A: knife mAP50-95 is 0.88 on validation but 0.29–0.54 on the test sets (L-012).
- **Mitigation:** All reported detection results come from the untouched official test sets (easy, hard, hidden), which were collected separately from the train split.
- **Status:** accepted

## L-012: Knives generalize poorly from PIDray train to test
- **Date found:** 2026-10-11
- **Area:** data / evaluation
- **Description:** In Experiment A (`runs/detect/expA_real_only`), knife mAP50-95 is 0.88 on validation but 0.34 (easy), 0.54 (hard) and 0.29 (hidden) on the official test sets. Wrenches score about 0.93 everywhere. On test_easy, of 928 real knives, 599 are detected as knife, 237 are predicted as scissors and 81 are missed (confusion matrix). Knife box sizes and aspect ratios are similar in train and test (median box area 6.9% vs 5.4–5.9% of the image). Crops show different knife designs: training knives are mostly cleaver-like, folding and utility knives, while the test sets include many long, thin kitchen blades.
- **Impact:** Knife is the weakest class by far. Validation (a random sample of train, L-011) does not reveal this gap. The overall mAP is pulled down mainly by knives.
- **Mitigation:** None needed for Experiment A; it is a real property of the data, not a bug. The test sets must not be used to tune anything (leakage). It is a natural target for the synthetic data: the lab knives include long kitchen blades. Report per-class results so B–D effects on knives are visible. Whether synthetic knives help must be shown experimentally.
- **Update 2026-10-24:** Experiment B (lab knives inserted with multiplicative TIP, D-017) raises knife mAP50-95 to 0.489 / 0.587 / 0.352 (+0.151 / +0.052 / +0.064) and cuts knife-as-scissors confusions on test_easy from 112 to 70 (`docs/progress.md`). The gap to validation (0.894) remains.
- **Update 2026-10-25:** with the corrected pairing file (L-015) B reaches knife 0.521 / 0.588 / 0.341; test_easy knives predicted as scissors fall from 112 (A) to 48. C and D help knives less (0.384 and 0.421 on test_easy).
- **Update 2026-11-22 (three seeds):** knife mAP50-95 on test_easy / test_hard / test_hidden: A 0.308 ± 0.029 / 0.534 ± 0.005 / 0.322 ± 0.036; B 0.490 ± 0.029 / 0.575 ± 0.014 / 0.356 ± 0.031; C3 0.489 ± 0.021 / 0.580 ± 0.015 / 0.348 ± 0.011. The gain is supported on test_easy and test_hard and inconclusive on test_hidden, where A's own seeds span 0.288–0.361. The gap to validation (0.88–0.90) remains. The scissors drop on test_hidden seen with one seed was within seed variation (`docs/progress.md`, 2026-11-22).
- **Status:** open (partly mitigated by synthetic knives)

## L-013: RWSC-Fusion reimplemented without official code
- **Date found:** 2026-10-24
- **Area:** method
- **Description:** No official code or weights exist (checked the paper page, CVPR materials and GitHub). The implementation follows the paper's text and figures; details the paper leaves open were filled in: channel widths (64 features, 32 into the EA-Dense block, growth 16), LeakyReLU activations, instance normalization instead of batch normalization in the RWSC module (stable for single-image inference), gamma/beta predicted by separate 3×3 convs from the concatenated mean and deviation maps, the bag branch pooling outside the mask, one decoder shared for the two reconstructions, fixed loss exponents w1 = w2 = 1 instead of the paper's per-channel estimates.
- **Impact:** Results are for our reimplementation, not the authors' model. Training data and budget are far smaller than the paper's (44 lab items, 96,000 random crops; the paper used millions of private images and 60 items of 15 categories).
- **Mitigation:** Deviations documented here and in `src/xray_tip/rwsc.py`; the losses were sanity-checked (D-018); outputs are inspected visually and with background-preservation and FID/KID measures.
- **Correction 2026-11-04:** the Impact line above overstates the difference. The paper's fusion training set is 12,000 groups composed from 12,000 bags and 60 items of 15 categories (Sec. 4.2); its "millions" of private images is the wider collection, not that set. The paper states no optimiser or training length, so the budgets cannot be compared. Our 96,000 random triplets are not fewer samples; the real shortfall is item variety (44 views of few objects in 3 classes) and that items and bags come from different scanners. The same applies to the budget remark in L-008.
- **Update 2026-10-24 (compute):** the full-resolution EA-Dense encoder needs 10.7 GB at batch 8 × 256² and 0.47 s/iteration in fp32, so RWSC training cannot share the GPU with a detector run. The network runs under bf16 autocast (`amp: true` in `configs/rwsc.yaml`, losses kept in fp32): 0.26 s/iteration, loss curve over the first 100 iterations matches fp32 (total 1.646 vs 1.649).
- **Status:** accepted

## L-014: Masks have no holes; few wrench items
- **Date found:** 2026-10-24
- **Area:** data
- **Description:** No `hole` polygons were drawn, so scissor finger loops and wrench rings are filled with the white scan background. Automatic hole removal was tried and rejected: the very pale plastic of the large scissors is nearly colourless and was cut away too. Only 8 wrench items were labelled (vs 19 knives, 17 scissors), from 5 scans.
- **Impact:** Alpha pasting shows white blobs inside loops; multiplicative TIP and RWSC are unaffected (white = full transmission). Synthetic wrenches repeat the same 8 items more often (each about 125 times in 3,000 images).
- **Mitigation:** Multiplicative TIP for B (D-017); alpha only for figures. Wrench is already the strongest class in Experiment A (L-012), so the low item count matters least there.
- **Status:** accepted

## L-015: Item size of flipped samples in the pairing file is approximate
- **Date found:** 2026-10-24
- **Area:** method (synthesis)
- **Description:** `rotated_long_side` in `src/xray_tip/synthesis.py` ignored the horizontal flip when `make_pairings` chose each item's scale. For the 1,186 flipped, unclipped samples in `data/synth/pairings.csv` the actual long side is 0.72–1.35× the target (mean 1.00, std 0.11); unflipped samples are within ±1.5%. Per-class median long side (target vs actual): knife 167 vs 168 px, wrench 182 vs 175 px, scissors 167 vs 147 px. Labels are unaffected (they come from the transformed mask). Found when RWSC training crashed on an item larger than its crop (2026-10-24).
- **Impact:** Synthetic item sizes are a slightly noisier version of the real PIDray size distribution; scissors are somewhat smaller. Same for B, C and D, so the comparison stays fair (D-006).
- **Mitigation:** Pairing file kept unchanged (Experiment B is trained on it; C and D must reuse it). The function now takes `flip`; the RWSC training dataset uses it, `make_pairings` keeps the old call so the pairing file stays reproducible. Fix it properly if the pairings are regenerated after the midterm.
- **Update 2026-10-24:** fixed at the user's request. `make_pairings` now passes `flip`; pairings regenerated (v2, `data/synth/pairings.csv`): actual / target long side 0.998 ± 0.004 unflipped and 0.997 ± 0.004 flipped (unclipped samples). B, C and D re-rendered and retrained on v2. The v1 file is kept as `data/synth/pairings_v1_flipbug.csv`, v1 runs as `runs/detect/exp*_v1`, v1 analysis as `runs/analysis_v1/`.
- **Status:** resolved

## L-016: Paper losses alone let our RWSC-Fusion recolour the image
- **Date found:** 2026-10-24
- **Area:** method
- **Description:** Trained with only the paper's losses (L_LL + L_CSD + L_recon, w1 = w2 = 1; D-018), the network changes the hue of both bag and item (numbers in `docs/progress.md`, 2026-10-24). L_CSD uses HSV saturation and correlation coefficients, both blind to hue; with fixed per-pixel exponents L_LL is a weak colour constraint. The paper estimates w1, w2 per R/G/B channel from the images, which we did not reproduce (L-013), and may have trained differently in ways the paper does not describe.
- **Impact:** v1 weights (`runs/rwsc/rwsc`) are not usable for Experiment C: far from the item the Fuser keeps the original bag, but the item itself gets the wrong material colour.
- **Mitigation:** L_LL weighted 30× (`lambda_ll: 30` in `configs/rwsc.yaml`), chosen from five short tests (`docs/progress.md`, 2026-10-24); this is a deviation from the paper's equal weights. Remaining colour shift inside the item: green channel 1.11× the multiplicative composite.
- **Correction 2026-11-04:** "five short tests" above is four 1,500-iteration tests plus the 12,000-iteration run with the paper's weights. No value of `lambda_ll` above 30 was tested, and there is no 1,500-iteration run with the paper's weights.
- **Update 2026-11-21:** λ_LL = 30 removed the hue swaps but not the over-saturation and the dot pattern, which the 1,500-iteration tests could not show (L-017). The v3 losses (D-024) keep λ_LL = 30 and add pixel-level luminance, a log-gradient term, a pointwise saturation term and a background term; with them the channel ratios inside the item are 0.98 / 1.03 / 1.02 after 6,000 iterations (`t3L_point_bg10`), against 0.97 / 1.05 / 0.96 for the full-length v2.
- **Status:** mitigated (v3 losses, D-024; the deviation from the paper's equal weights remains)

## L-017: Fusion losses constrain only local averages; the network dithers and over-saturates the item
- **Date found:** 2026-11-21
- **Area:** method
- **Description:** In `src/xray_tip/rwsc.py` the luminance loss compares 7×7 local means only, so pixel-level texture inside the window is unconstrained. L_CSD is a correlation over the whole crop, which is scale-invariant: a stronger saturation contrast inside the item raises it, and it scores the network output better than the physically correct composite (0.14 vs 0.43, 2026-10-24). No term ties the fused image's edges or texture to the item. Evidence on the v2 sets (`runs/analysis/review_2026-11-21/`): RWSC-Fusion knife pixels are 45% bright (V > 200; multiplicative 20%, real 13%), high-frequency energy 19.4 (multiplicative 6.9, real 12.8), saturation 188 (real 161); the item interior becomes a dot/stripe pattern and the concat model draws coloured outlines. The mechanism is inferred from the code and these numbers, not yet confirmed by a retraining test.
- **Impact:** The inserted item's shape and contrast are degraded, which is the likely reason Experiments C and D help the detector less than B. With w1 = w2 = 1 the loss optimum is the multiplicative composite itself, so C cannot be expected to beat B without a better target (L-003, L-016).
- **Mitigation:** None applied yet. Options under Pending decisions in `docs/decisions.md`: pixel-level and log-gradient luminance terms, a masked or pointwise saturation term, background term on, per-channel item exponents.
- **Update 2026-11-21 (evening):** the pattern develops during training, not from the start: the v2 samples are smooth at iteration 1,000 and dotted from 2,000, and the 1,500-iteration test with the v2 settings (`t_ll30`) shows none (high-frequency energy 6.3 against 7.9 for the composite; full-length v2: 15.6). The λ_LL = 30 choice of 2026-10-24 was made on such 1,500-iteration tests, which could not reveal it (L-016). Loss variants are now tested at 6,000 iterations and the final choice is checked on the full-length model (`docs/progress.md`, 2026-11-21).
- **Update 2026-11-21 (mechanism confirmed by retraining):** on calibrated items the v2 losses again give over-saturated (+26 to +47 grey levels), brighter (+14 to +22) items with 1.3× the composite's high-frequency energy after 6,000 iterations (`t3L_base`). Pixel-level luminance windows remove the extra high-frequency energy, the log-gradient term restores the value, and replacing the correlation form of L_CSD by the pointwise form removes the saturation excess; both correlation forms (global and masked) leave it at about +15 (`runs/analysis/loss_tests.md`).
- **Mitigation (2026-11-21):** v3 losses, D-024. Whether the full-length models pass the gates is recorded in `docs/progress.md`.
- **Update 2026-11-21 (full length):** `rwsc_v3` and `concat_v3` (12,000 iterations) show no pattern: knife high-frequency energy 5.1 and 4.9 (composite 4.8, v2 19.4), bright share 0.05 and 0.04 (v2 0.45), saturation 175 (composite 172, v2 188). Remaining gate failures are in L-020.
- **Status:** mitigated (v3 losses, D-024)

## L-018: Item calibration cannot match scissors or wrench saturation
- **Date found:** 2026-11-21
- **Area:** method (synthesis)
- **Description:** The per-class, per-channel exponents (D-021, `configs/calibration.yaml`, fit in `runs/analysis/calibration_fit.csv/.png`) are knife R/G/B 3.5 / 2.5 / 2.0, wrench 3.25 / 2.5 / 3.0, scissors 1.0 / 1.0 / 1.0.
  - Scissors sit on the lower grid boundary. Checked with exponents below 1 (`python scripts/fit_item_calibration.py --grid 0.5 0.75 0.9 1.0 1.1 1.25 --tag below1` → `runs/analysis/calibration_fit_below1.csv`): the Wasserstein distance keeps falling slightly for G and B (G 16.3 at k = 1, 14.9 at 0.75; B 15.3 → 12.7) and has its minimum at 1.0 for R (13.0). Cause: real PIDray scissors are bimodal (bright plastic handles and dark blades); per channel 20–33% of real pixels are below 60 and 23–39% at 200 or above, against 16–28% and 14–28% for the composite, whose mid band is over-full (44–63% vs 32–50%). One exponent cannot make a distribution bimodal; k < 1 would only make the lab scissors fainter than scanned. Scissors are therefore left unchanged (k = 1), so B+ and B contain identical scissors images.
  - Wrenches: the calibrated composite matches real value and dark share (V 48 vs 58, share V < 40 0.65 vs 0.63; B: 96 and 0.16), but its mean HSV saturation moves away from real (199 vs 119; B: 145). A power k > 1 always raises saturation, and real near-black metal is grey-black while ours is blue-black. In the class panel both look black (`runs/analysis/synth_quality_panel_wrench_phase1.jpg`).
- **Impact:** B+ can differ from B only through knives and wrenches. Gate G3's second condition (saturation no further from real than set B) cannot be met for wrenches even by the calibrated composite itself, so no v3 generator trained toward it can pass G3 for wrenches.
- **Mitigation:** Exponents kept as fitted on the brief's grid (1.0–4.0). The wrench G3 failure of the reference is recorded with the gates (`runs/analysis/synth_quality_phase1.md`); gates are not relaxed.
- **Status:** accepted

## L-019: The luminance loss does not have its optimum at the composite for dark items
- **Date found:** 2026-11-21
- **Area:** method
- **Description:** Found by the CPU loss check (`scripts/check_rwsc_losses.py`). The paper's metric ℓ(x, y, w) = (2μ_xμ_y + ε) / (μ_x^(4w) + μ_y² + ε) contains an ε whose value the paper does not give (another open choice, L-013). With ε = 10⁻⁴ inside L_LL (our value for v1 and v2), the per-pixel optimum of the fused value is several times brighter than the multiplicative composite when the item value is dark: 2.6–3.6× at f = 0.03 and 4.5–9.7× at f = 0.01 (bag value 0.1–0.9); at f ≥ 0.3 it is at the composite. With ε = 10⁻⁶ the ratios are 1.2 and 2.6–3.1; with ε = 10⁻⁸, 1.0 and 1.2. On 16 calibrated triplets the loss is lower for the composite plus Gaussian noise (σ 0.03) than for the composite itself (7×7: 1.031 vs 1.055; per pixel: 1.266 vs 1.338).
- **Impact:** For raw lab items (metal around 0.3–0.6) the bias is small, but calibrated metal (D-021) is mostly below 0.05, so the luminance loss alone would pull calibrated items brighter than the B+ composite and rewards noise there. It also adds to the explanation of the bright, dotted items of v2 (L-017).
- **Mitigation:** `ll_eps` is now a setting (`configs/rwsc.yaml`, default 10⁻⁴ = v2). The log-gradient term is exactly zero at the composite and does not share the bias. The value used for v3 is chosen in the Phase 2 short tests on the image gates.
- **Update 2026-11-21 (v3):** the final losses keep ε = 10⁻⁴ (D-024): with the log-gradient and pointwise saturation terms on, the calibrated wrenches of the full-length model have value 49 and 64% dark pixels (composite 48 and 65%), so the bias no longer shows.
- **Update 2026-11-21:** confirmed by training. Two 6,000-iteration runs that differ only in ε: with 10⁻⁴ (`t3L_ms_grad`) calibrated wrenches come out at value 52 with 61% dark pixels, with 10⁻⁶ (`t3L_ms_grad_eps6`) at 48 and 64%; the calibrated composite has 48 and 65% (`runs/analysis/loss_tests.md`).
- **Status:** open

## L-020: Gates the v3 generators do not meet
- **Date found:** 2026-11-21
- **Area:** method / evaluation
- **Description:** The image gates of `docs/final_push_agent_brief.md` (section 5) were fixed before any new detector result. The full-length v3 generators pass G1, G2, G5, G6, G7 and the first condition of G3 for every class, and RWSC v3 passes G4 (`docs/progress.md`, 2026-11-21). Not met:
  - G3, second condition (saturation and value no further from real than set B), for wrench: the calibrated composite itself fails it (L-018), so a network trained toward it cannot pass.
  - The same condition for scissors: set B's mean value is 0.01 grey levels from the real value, which leaves no room; C3 is 0.05 away and D3 0.41. Scissors saturation is closer to real than B's for both (111 against 108; real 128).
  - G4 (raw output within 3 grey levels of the bag more than 3 px outside the item) for concat v3: 3.15. RWSC v3 reaches 2.17; the paper reports 1.938 for its model.
- **Impact:** None on the detector training sets for G4: outside the item the renderer keeps the original bag pixels. The G3 failures mean the wrench saturation of B+, C3 and D3 is further from real PIDray wrenches than B's (199 against 145; real 119), which may matter for the detector; wrench is the strongest class everywhere, so an effect would be visible in the wrench rows of the results.
- **Mitigation:** Gates not relaxed; both models used as trained (one full-length attempt each). No retraining for the 0.15 of G4, because the two generators must share every setting except the fusion module (D-006) and the RWSC model already passes.
- **Status:** accepted

## L-021: Three seeds per condition; the reading rule is coarse
- **Date found:** 2026-11-22
- **Area:** evaluation
- **Description:** The final comparison has three detector seeds per condition, and a difference is called supported only if the two seed ranges do not overlap (D-023). For two conditions with the same distribution, three values against three give non-overlapping ranges by chance with probability 2 · (3! · 3!) / 6! = 10%. Each pair of conditions is read in 12 cells (3 test sets × all / knife / wrench / scissors), which are correlated, so about one "supported" cell per pair can be expected by chance. Evidence in our own results: B and B+ contain byte-identical scissors images (L-018), yet the rule calls their scissors difference on test_easy supported (0.875–0.881 against 0.864–0.875). The standard deviations are estimated from three values and are themselves uncertain. Seed-to-seed spread is not the same for every cell: overall mAP50-95 moves by up to 0.025 on test_easy and 0.032 on test_hidden between seeds of one condition, knife by up to 0.073.
- **Impact:** Differences supported in several cells that point the same way (every synthetic condition against A on test_easy and test_hard; C3 against B+ and against D3 on test_easy) are more trustworthy than single cells. Small supported differences (about 0.01) should not be claimed. Nothing can be concluded on test_hidden.
- **Mitigation:** The rule and its 10% chance rate are stated wherever the comparison is reported; per-seed values are published next to the means (`runs/analysis/seeds_comparison.md`). More seeds would be the fix; they did not fit the schedule.
- **Update 2026-11-23:** the rule also does not see generator-to-generator variation. A second instance of the RWSC v3 generator (generator seed 1, same settings and image statistics; `runs/rwsc/rwsc_v3_g1`, runs `expC_rwsc_v3_g1*`) gives 0.754–0.761 on test_easy against 0.764–0.779 for the first: the rule calls two instances of the same method different. The two differences it had called supported in favour of C3 (against B+ and against D3 on test_easy) are within this variation and are withdrawn as claims (`docs/progress.md`, 2026-11-23). The concat generator was trained once.
- **Status:** accepted

## L-022: Adversarial style term does not pass the gates in two attempts
- **Date found:** 2026-11-22
- **Area:** method
- **Description:** The optional adversarial style term (a 38-px patch discriminator on item regions, real PIDray train item crops against fused crops, added to the v3 losses from iteration 2,000) was tried with weights 1.0 and 0.2 (`runs/rwsc/rwsc_v3_adv1`, `rwsc_v3_adv2`; `docs/progress.md`, 2026-11-22). At 1.0 the items become 9–14% brighter than the calibrated composite, the orange handles turn green and gates G2, G3, G5 and G6 fail, with FID 22.61 against 22.97 for v3. At 0.2 only G5 fails (green ratio 1.075 against the limit 1.07) and FID is 22.88.
- **Impact:** The only option in the plan that could have taken the learned fusion beyond the calibrated composite did not qualify for a detector run, so whether a style discriminator helps detection is untested. The FID gains are small beside the 9-point gap between every synthetic set and the real-vs-real value (13.93), most of which comes from the items being other objects than PIDray's, not from their rendering.
- **Mitigation:** Dropped after two attempts, as the plan prescribes; gates not relaxed. The code is kept, off by default (`--lambda-adv`).
- **Status:** accepted
## L-023: The pairing files stored absolute paths of one machine
- **Date found:** 2026-11-28
- **Area:** process
- **Description:** `data/synth/pairings.csv` and `pairings_v1_flipbug.csv` (both in git) stored the background of every row as an absolute Windows path of the machine they were made on. So did the generated `data/pidray_yolo/splits/backgrounds_train.txt` and the `meta.csv` of every rendered set. On any other computer, rendering a set, training a generator or running a notebook failed at the first background image. Found while preparing the code release (`docs/repo_cleanup_agent_prompt.md`).
- **Impact:** The pipeline could not be reproduced outside the original machine, which the course brief grades. No result is affected: the paths pointed to the right files where the experiments ran.
- **Mitigation:** Fixed 2026-11-28. Stored paths are now relative to the repository root with forward slashes (`pidray/train/xray_20928.png`) and are made absolute when read (`src/xray_tip/paths.py`: `to_repo_path`, `from_repo_path`; used by `synthesis.load_pairings`, `save_pairings`, `background_pool`, `pidray.build_yolo_dataset` and `make_synthetic.py render`). Only the background column of the two pairing files changed (3,000 rows each). Absolute paths in files written earlier are still read. Checked by re-rendering the first 50 pairings with four methods: byte-identical to the existing sets (`docs/progress.md`, 2026-11-28).
- **Status:** resolved. Run snapshots under `runs/` and the `data.yaml` files (which Ultralytics needs as absolute paths, and which are generated locally) still hold absolute paths.

## L-024: The code has run on one machine only (Windows 11, one RTX 5070)
- **Date found:** 2026-11-28
- **Area:** process
- **Description:** Every training run, render and analysis was done on one Windows 11 computer with an NVIDIA RTX 5070. The detector functions passed `device=0`, generator training set `"cuda"`, and the FID feature extractor moved tensors to CUDA, so nothing ran without an NVIDIA GPU. `environment.yml` pins the Windows CUDA 12.8 build of PyTorch.
- **Impact:** A grader on macOS, or on a computer without an NVIDIA GPU, could not run the demo or the analyses. Results on another GPU, driver or operating system can differ slightly from ours.
- **Mitigation:** 2026-11-28: one device choice for all code (`xray_tip.paths.pick_device`: CUDA, else Apple MPS, else CPU; `yolo_device` for Ultralytics), used by the fusion inference, generator training, the analyses and the detector functions. Mixed-precision (bf16) training is used on CUDA only. The RWSC v3 network was run on the CPU of the same machine: 0.24 s per image, within 1 grey level of the GPU output on 5 samples. Not tested: Apple MPS, Linux, detector training without a GPU. The lock file for three operating systems is part of the cleanup (D-026).
- **Update 2026-11-28 (code release):** `uv.lock` resolves PyTorch for Windows and Linux (CUDA 12.8 build, x86_64 and aarch64) and macOS (PyPI build, Apple Silicon). Tested on the same machine: a fresh clone of `main` on Windows 11 and on Ubuntu 26.04 under WSL2 (`uv sync`, both print `2.11.0+cu128 True`; archives extracted; notebooks 00, 02 and 09 run without error, the demo giving the same placement and detection on both). Notebook 09 also completes with the device forced to the CPU. Still not tested: Apple MPS / macOS, native Linux, another GPU, detector training without a GPU.
- **Status:** mitigated (Windows and Linux under WSL2 checked on one machine; macOS not run)
