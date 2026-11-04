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
- **Status:** open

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
- **Status:** mitigated (pending team confirmation)
