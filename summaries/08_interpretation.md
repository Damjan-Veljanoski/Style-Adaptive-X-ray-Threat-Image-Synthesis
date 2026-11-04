# 8. Interpretation and comparisons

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
