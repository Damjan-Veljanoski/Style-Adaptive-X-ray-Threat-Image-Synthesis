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
| L-016 | method | The paper's losses let our RWSC recolour images (L_CSD is hue-blind) | v1 generator unusable | λ_LL = 30 (deviation from the paper) | mitigated, pending team confirmation |

## Further limitations not logged as their own L-entry

- **Single training seed per experiment.** There is no variance estimate; the v1→v2 rerun gives a rough idea of about ±0.03.
- **Scissors are placed smaller than real ones** (median 150 vs 168 px) because of the 1.5× zoom cap. This is listed under Pending decisions.
- **No real-vs-real reference for FID/KID**, so the absolute FID values are hard to interpret.
- **One clean item per synthetic image.** There is no occlusion between inserted threats and no multiple threats per bag, unlike many hidden-set images.
- **The second ablation** (removing edge attention) was planned in D-006 but not run.
