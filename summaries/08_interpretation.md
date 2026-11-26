# 8. Interpretation and comparisons

**Section 8.0 is the final interpretation (three seeds, 2026-11-22).** Sections 8.1 to 8.6 are the first round (one seed, midterm) and are kept as written then; where they disagree with 8.0, 8.0 holds.

## 8.0 Final interpretation (A, B, B+, C3, D3 over seeds 0–2)

Numbers are in `07_results.md`, section 7.0. **Reading rule:** a difference is called supported only if the three-seed ranges of the two conditions do not overlap; otherwise it is inconclusive. Identical conditions would give non-overlapping ranges by chance in 10% of comparisons (L-021), so we lean on differences that are supported in several cells pointing the same way.

**1. Synthetic data helps on test_easy and test_hard; nothing is conclusive on test_hidden.**
- Every synthetic condition is above A overall on test_easy (+0.047 to +0.066) and test_hard (+0.014 to +0.023), with non-overlapping seed ranges.
- The gain is carried by knives: test_easy knife mAP50-95 goes from 0.308 to 0.437–0.490. Wrench and scissors move by about 0.01–0.02.
- On test_hidden the seed spread of A alone (0.598–0.630) covers every condition's mean.
- The first round's reading still holds: the synthetic images help mainly by adding knife shapes the real training split lacks (L-012).

**2. The fixed learned fusion (C3) ties the simple composite (B). It no longer loses to it.**
- No cell of B vs C3 is supported; the overall means differ by 0.002 / 0.002 / 0.009.
- The first-round gap (C v2 0.731 against B 0.778 on test_easy) came from a defect of our generator, not from learned fusion as such: the v2 losses constrained only 7×7 means and a scale-invariant saturation correlation, so the network filled items with a dot pattern and over-saturated them (L-017). With pixel-level luminance, a log-gradient term, a pointwise saturation term and a background term (D-024) the pattern is gone, and C3 is 0.038 / 0.018 / 0.019 above the C v2 run.
- Part of B's first-round lead was also seed luck: B's seed 0 (0.778) is its best seed on test_easy; its three seeds span 0.753–0.778.

**3. Matching the item's colour statistics to PIDray (the calibration, B vs B+) does not help.**
- B+ is not above B in any cell. For knives on test_easy it is lower (0.443 against 0.490; ranges 0.414–0.458 and 0.463–0.521), which the rule calls supported.
- The calibration does what it was fitted to do on images: calibrated knives and wrenches match the value and dark-pixel share of real **train** items (L-003). The detector does not benefit.
- A reporting-only look at the test images, made after every generator decision was final (`runs/analysis/item_stats_by_split.md`), offers an explanation: **the test sets do not look like the train split.** Real knives have mean value 119 in train, 182 in test_easy, 133 in test_hard and 83 in test_hidden. The calibration moved the lab knives from 142 to 108: toward train, away from test_easy, where B+ then lost knife accuracy; on test_hidden, where real knives are dark, B and B+ do not differ. This fits the numbers but is not a controlled test.
- Consequence: "the PIDray style" is not a single target, and a style adaptation fitted on the train split (as the leakage rule D-005 requires) is fitted to something the test sets do not share. The test knives also differ from the training knives in design (L-012).

**4. The network does not demonstrably add to its own target (B+ vs C3).**
- C3 is trained toward the B+ composite and reproduces it to about 5 grey levels inside the item. With the first generator instance, C3 was above B+ on test_easy overall (+0.018), for knives (+0.046) and for scissors (+0.012), all three supported under the rule.
- A **second instance of the same generator** (generator seed 1, same settings; C3-g1), with the same image statistics, gives 0.757 ± 0.004 on test_easy: below every seed of the first instance (the rule calls *that* difference supported too) and not distinguishable from B+ (0.752 ± 0.005) in 11 of 12 cells. The first instance's lead is therefore within generator-to-generator variation, which detector seeds do not capture.
- We found no image-level cause for the first instance's lead either: no brightness offset against B+ and no halo (ring difference 1.1 grey levels).

**5. The RWSC module is not shown to help detection against plain concatenation (C3 vs D3).**
- With the first instance, C3 was above D3 on test_easy overall (+0.018) and for knives on test_easy (+0.052) and test_hard (+0.025), all supported. The second instance is inconclusive against D3 in all 12 cells (means +0.006 overall on test_easy and test_hard). D3's own generator was trained once, so its instance variation is unknown.
- In the first round the ablation (D v2) was ahead of C v2; that ordering came from the v2 artifacts, which hit the RWSC model harder (dots) than the concat model (outlines).
- Where the two differ measurably is the image, not the detector: the RWSC module preserves the background better with both loss versions (v3: MAE 2.0–2.3 against 3.0, PSNR 36.3–37.2 against 34.3 dB). Item statistics, FID and Q^AB/F are the same for both. Removing edge attention (condition E) changes no image measure.

**6. Image-quality measures do not predict the detection ranking.**
- FID: B 22.69, C3 22.97, B+ 23.00, D3 23.04; real against real 13.93. All synthetic sets are about 9 points from the real-vs-real value and within 0.35 of each other, while their detection results differ.
- C3, D3 and B+ are indistinguishable by item statistics, FID and Q^AB/F; so are the two instances of the RWSC generator, whose detectors still differ by 0.012 on test_easy. Below about 0.02, detector differences between synthetic sets are not explained by any image measure we have.
- The noise-matched composite (condition F) has the best FID of all sets (22.02); its detector result is in section 7.0.9 of `07_results.md`.
- The measures did their job as **defect detectors**: high-frequency energy, bright share and saturation exposed the v2 pattern, and fixing it moved detection by 0.02–0.04.

**7. What we can and cannot claim.**
- Can: synthetic lab-item insertion improves a detector on two of three real PIDray test sets, mainly for knives (true for every synthetic condition and for both generator instances); a correctly trained RWSC-Fusion is as good as multiplicative TIP for this purpose; item-colour calibration to the training split does not help and costs knife accuracy on test_easy.
- Cannot: that learned fusion beats the simple composite (it ties); that the RWSC module or the network improves detection over the concatenation ablation or over the calibrated composite (the first instance's lead did not repeat with a second instance); anything about test_hidden; generalisation to unseen item specimens (L-002); that differences of about 0.01–0.02 are real (L-021).
- Variation we measured: detector seeds move the overall mAP50-95 of one condition by up to 0.025 on test_easy and 0.032 on test_hidden; two instances of the same generator differ by 0.012 in the mean on test_easy. The concat generator and the rendered sets of B and B+ exist once each.
- Earlier worry resolved: the drop of scissors on test_hidden seen with one seed is within seed variation (A 0.564 ± 0.022; B 0.579; C3 0.571; B+ 0.554; D3 0.557).

**One-paragraph summary for the final report.** Adding 3,000 synthetic images with inserted lab-scanned threats improves a YOLO26s detector on the real PIDray test sets test_easy and test_hard in every one of three seeds (mAP50-95 0.704 → 0.767 with multiplicative TIP and 0.769 with our RWSC-Fusion on test_easy; knives 0.308 → 0.49), while nothing is conclusive on test_hidden. Our first RWSC-Fusion reimplementation lost to the simple composite because its losses allowed a dot pattern and over-saturated items; after fixing the losses the learned fusion ties the simple composite. Its apparent lead over the concatenation ablation and over the calibrated composite on test_easy did not repeat when the generator was trained a second time, so neither the RWSC module nor the network is shown to improve detection. Darkening the lab items to the rendering of PIDray's training split makes them statistically closer to real training items but does not improve detection; the test sets turn out to be rendered differently from the training split. Differences are called supported only when three-seed ranges do not overlap, a rule that still lets one in ten chance differences through and does not see generator-to-generator variation.

---

*First round (one seed per experiment), as written for the midterm:*

All results come from one training seed per experiment. The v1→v2 rerun moved individual numbers by up to about ±0.03, so treat differences of about 0.01–0.02 as unresolved. Larger effects that agree across all three test sets are more trustworthy.

## 8.1 Does synthetic data help? (B, C, D vs A)

**Yes, modestly overall and strongly for knives.** All three synthetic sets improve overall mAP50-95 on test_easy and test_hard. On test_hidden the gains are small (C +0.001, D +0.013, B +0.018).

Almost all of the gain comes from **knives**, the class where the real training data generalises worst:

- **The real-data problem (L-012).** Training knives are mostly cleavers, folding knives and utility knives. The test sets contain many long, thin kitchen blades (`report_assets/08_qualitative_detections/knife_crops_train_vs_test.jpg`). A real-only detector scores 0.88 knife mAP50-95 on validation but only 0.29–0.54 on test, and often calls knives "scissors".
- **What our lab knives add.** They include long kitchen blades. With B, correctly detected test_easy knives rise from 440 to 652 of 928, and knives called scissors fall from 112 to 48.
- **Other classes.** Wrench was already near its ceiling (about 0.94) and barely changes. Scissors gain a little on test_easy and test_hard, and drop slightly on test_hidden for all three methods (see 8.4).

**Reading:** the synthetic images help mainly by **adding object shapes the real training set lacks**, not by improving the realism of shapes it already has. This is consistent with the gain concentrating in the one class with a train/test design gap.

## 8.2 Which blending method is best? (B vs C vs D)

The ranking **B > D > C** holds on all three test sets in v2.

- **B (multiplicative TIP)** is the simplest method and has no learned parameters. It gives the largest gains: +0.065 / +0.028 / +0.018, and knife +0.183 on test_easy. It also has the best FID/KID (22.7 / 3.8) and item brightness closest to real items in all three classes.
- **C (our RWSC-Fusion)** gives the smallest gains: +0.018 / +0.007 / +0.001.
- **D (RWSC with the style module replaced by concatenation)** sits in between: +0.040 / +0.023 / +0.013.

**Why B wins, most likely:**

1. **Physics.** Multiplying transmissions is how X-ray images of stacked objects form, so the composite's item and overlap regions follow the right rule. Neither fusion network matches it exactly. Both push items to over-saturated colours: knife saturation is 187 for RWSC and 171 for concat, against 162 for real and 117 for multiplicative.
2. **Texture fidelity.** The networks add speckle and texture inside the item (`report_assets/03_synthesis_before_after/before_after_overview_zoom.jpg`). The detector may learn these as cues that don't exist in real images, or the item's true outline gets blurred.
3. **Less varied training items.** Our reimplementation was trained on 96,000 random triplets for about 50 minutes. That is not fewer samples than the paper's 12,000 groups, but its 44 items are views of few objects in three classes (the paper has 60 items of 15 categories), items and bags come from different scanners, and the paper gives no training length to compare (L-013). It also needed a loss-weight change to stop recolouring (L-016). This is a test of *our reimplementation*, not of the authors' model.

## 8.3 Does the RWSC module matter? (C vs D: the ablation)

- **For image quality, yes.**
  - Background preservation: MAE 6.1 vs 12.2 grey levels, PSNR 28.5 vs 21.3 dB.
  - FID: 23.6 vs 24.7. KID×1000: 4.7 vs 6.4.

  The region-wise style control does what it is designed to do: it keeps the bag style and confines changes to the item.
- **For detection, no.** D beats C on every test set by 0.012–0.022. Better image measures did **not** translate into a better detector.
- **A plausible explanation:** C's items are more saturated and brighter than D's (knife saturation 187 vs 171, value 176 vs 160), so they sit further from real items. The style module makes the *bag* better but the *item* slightly worse, and the detector only learns from the item.
- **Caveat:** the C–D gaps are close to single-seed noise. Repeated seeds are needed before claiming that D is better than C. The safe claim is that "the RWSC module does not improve detection here".

## 8.4 Things to be careful about

- **Scissors on test_hidden** drop slightly below A for B, C and D (−0.006, −0.031, −0.016). Two possible causes, neither tested yet:
  - synthetic scissors are smaller than real ones (median 150 vs 168 px), because of the 1.5× zoom cap;
  - the hidden set's scissors are often occluded or hidden, which our clean single-item insertions don't model.

  C also loses recall on test_hidden (0.693 → 0.662).
- **Wrench on test_easy** drops for C (−0.023). The noise caveat applies here too.
- **FID/KID are close** between the methods (22.7–24.7), and there is no real-vs-real reference value, so their absolute size is hard to interpret. They agree with the detection ranking only partly: D has the worst FID but beats C at detection.
- **Validation is optimistic** (random split, L-011). It ranks the methods almost identically (0.891–0.894) and does not predict the test-set differences. Only the test sets were used for conclusions, and none was used for tuning.
- **Diversity is limited.** All synthetic knives come from 19 views of a few physical knives (L-002). Claims should be about these items, not about unseen specimens.

## 8.5 What the item-size fix (v1 → v2) showed

- The conclusions did not change.
- The ranking became cleaner: in v1, D was slightly below C on test_hidden.
- B's knife gain on test_easy grew from +0.151 to +0.183.
- The run-to-run spread from this rerun (−0.011 to +0.032 for overall and knife numbers; −0.030 to +0.032 over all per-class numbers) is the best estimate of noise we currently have. It is **not** a proper seed study, because the data also changed.

## 8.6 One-paragraph summary for the report

Adding 3,000 synthetic images with inserted lab-scanned threats improves a YOLO26s detector on the real PIDray test sets, mainly for knives, whose real test designs are under-represented in training. Physics-based multiplicative TIP is the most effective: test_easy mAP50-95 rises from 0.713 to 0.778, and knife from 0.339 to 0.521. Our reimplementation of RWSC-Fusion preserves the bag well but over-saturates and textures the inserted items, and it improves detection least (0.731). Replacing its region-wise style-control module with plain concatenation worsens the image-quality measures but not detection (0.752). With a single seed per condition, differences below about 0.02 are not conclusive.
