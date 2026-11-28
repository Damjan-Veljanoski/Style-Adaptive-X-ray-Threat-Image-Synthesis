# 9. Limitations

Short form of `docs/limitations.md`, which is authoritative and gives the evidence and mitigation for each entry.

| ID | Area | Limitation | Impact | Mitigation | Status |
|---|---|---|---|---|---|
| L-001 | data | Lab scans are JPEG only (q ≈ 75, 4:2:0); scanner settings cannot be changed | Block artifacts and colour bleeding; the detector could learn artifacts as a cue | D-008: decode once, PNG derivatives, feathered masks, JPEG augmentation on all training images | mitigated |
| L-002 | data | Few physical specimens per class | No claims about unseen item designs | Real PIDray data supplies diversity; report the item counts | accepted |
| L-003 | data/method | Scanner style mismatch: lab items are much brighter and paler (knife value 214 vs 118, saturation 77 vs 162) | Pasted items look different; the core motivation for style adaptation | Measured; multiplicative TIP moves items part of the way; RWSC intended to adapt | open |
| L-004 | data | Items scanned inside an empty bag (fabric, zipper pulls) | Zipper pulls look like threats; faint fabric inside the masks | Hand-drawn masks exclude zippers; residual fabric accepted | open |
| L-005 | data | Unusable scans (8, 23, 25); pliers (57, 58); overlaps (42, 56) | Fewer sources | D-007; unlabelled scans are not used (D-016) | open |
| L-006 | data/process | Scanner clock unset; gaps in the numbering | File names are unreliable | Manifest with stable IDs | open |
| L-007 | process | Deviation from the brief: PIDray bags instead of lab bags | Must be disclosed | Professor approval (D-001) | accepted |
| L-008 | compute | One shared RTX 5070 | Single seeds; RWSC cannot run alongside a detector | Fixed settings, overnight runs, honest reporting | accepted |
| L-009 | data | Expanded PIDray release (benign images) unavailable | No dedicated benign bags or benign false-positive test | Train-split images without our classes as backgrounds; test sets still contain many images without threats | mitigated |
| L-010 | data | Automatic masks were inaccurate | Bad composites | Replaced by hand-drawn masks (D-012, D-016) | resolved |
| L-011 | evaluation | Validation is a random image split of train | Optimistic validation scores | Only test sets are reported; validation used only for epoch selection | accepted |
| L-012 | data/evaluation | Knives generalise poorly from train to test (val 0.88 vs test 0.29–0.54); test has knife designs that train lacks | Knife is the weakest class and pulls down the overall mAP | Synthetic knives help (B: 0.339 → 0.521 on test_easy) but the gap remains | open (partly mitigated) |
| L-013 | method | RWSC-Fusion reimplemented without official code; less varied items than the paper; bf16 needed for speed | Results describe our reimplementation, not the authors' model | Deviations documented; losses sanity-checked; outputs measured | accepted |
| L-014 | data | No `hole` polygons; only 8 wrench items | White loop interiors in alpha pastes; wrench items repeated about 125× | Multiplicative/RWSC treat white as neutral; alpha only for figures | accepted |
| L-015 | method | Item size of flipped samples wrong in pairing file v1 (0.72–1.35× target) | Noisier sizes; scissors smaller | Fixed; pairing file v2; B–D rerun (actual/target 0.997–0.998) | resolved |
| L-016 | method | The paper's losses let our RWSC recolour images (L_CSD is hue-blind) | v1 generator unusable | λ_LL = 30 (deviation from the paper); v3 losses (D-024) | mitigated |
| L-017 | method | The v2 losses constrain only 7×7 means and a scale-invariant saturation correlation; the network fills items with a dot pattern and over-saturates them (appears after about 2,000 iterations, so 1,500-iteration tests missed it) | C v2 and D v2 helped the detector less than B | v3 losses (D-024): pattern gone in the full-length models | mitigated |
| L-018 | method | The item calibration leaves scissors unchanged (real scissors are bimodal) and moves wrench saturation away from real (199 vs 119) | B+ can differ from B only through knives and wrenches; one gate condition cannot be met for wrenches | Exponents kept as fitted; recorded | accepted |
| L-019 | method | With ε = 10⁻⁴ the luminance loss has its per-pixel optimum several times brighter than the composite for dark item values | Would brighten calibrated metal and reward noise | The log-gradient and pointwise terms remove the effect in v3 (wrench value 49 vs composite 48) | open (documented) |
| L-020 | method / evaluation | Gates not met by v3: one G3 condition for wrench (unattainable) and scissors (missed by 0.04 grey levels); G4 for concat v3 (3.15 vs 3.0) | None on the training images (background pixels are kept by the renderer) | Gates not relaxed; recorded | accepted |
| L-021 | evaluation | Three seeds per condition; the non-overlap rule lets 10% of chance differences through per comparison and does not see generator-to-generator variation (two instances of the RWSC v3 generator differ by 0.012 on test_easy) | Small supported differences (about 0.01–0.02) should not be claimed; C3's lead over B+ and D3 is withdrawn; nothing is conclusive on test_hidden | Rule and rate stated with every comparison; per-seed values published; a second generator instance trained | accepted |
| L-022 | method | The optional adversarial style term fails the image gates in two attempts (items too bright, handles recoloured at weight 1.0; green ratio 1.075 at 0.2) | Whether a style discriminator helps detection is untested | Dropped as planned; code kept, off by default | accepted |

## Further limitations not logged as their own L-entry

- **Single training seed per experiment** (first round only). The final comparison has three seeds per condition (L-021). The generators were each trained once, so generator-to-generator variation is not measured.
- **Scissors are placed smaller than real ones** (median 150 vs 168 px) because of the 1.5× zoom cap. This is listed under Pending decisions.
- **No real-vs-real reference for FID/KID** in the first round. Measured on 2026-11-21: 13.93 against 22.7–23.0 for the synthetic sets.
- **One clean item per synthetic image.** There is no occlusion between inserted threats and no multiple threats per bag, unlike many hidden-set images.
- **The second ablation** (removing edge attention) was planned in D-006; whether it was run in the final round is recorded in `docs/progress.md` (optional item).
