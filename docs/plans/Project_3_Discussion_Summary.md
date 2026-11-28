# Project 3 Discussion Summary

Updated 11 October 2026

## Current direction

Develop a style-adaptive X-ray Threat Image Projection (TIP) pipeline that inserts isolated threat-item scans into benign baggage scans and automatically produces detection annotations. Evaluate whether the resulting synthetic training images improve detection on independent real X-ray images.

Three routes are available: collect everything in the lab, use public datasets with Meta-TIP, or scan only isolated threats and use public baggage data. **Option 3 has been selected: scan only the threat items and use RWSC-Fusion with public baggage images (PIDray).** The classes are knife, wrench, and scissors. An initial set of 52 isolated-item scans has been collected.

Under Option 3, a public dataset supplies benign backgrounds and real annotated detector training, validation, and test images. No laboratory baggage scans are needed for the main experiment. The professor has approved using PIDray in place of the brief's laboratory baggage collection.

## Confirmed resources and open details

- The team has three members.
- Laboratory X-ray scanner access is available.
- Several physical specimens per class were scanned (at least three knives, three pairs of scissors, and several wrenches); some scans contain multiple items.
- GPU availability and specifications have not been confirmed.
- The class list is confirmed: knife, wrench, and scissors. All three are PIDray categories.
- The course brief gives 25 November as the final submission deadline.

All collection counts below assume three classes. They are planning suggestions, not minimum requirements stated by the instructor or guarantees of good performance.

## Reference papers and method choice

The discussion was based on the Project 3 description in `ECCE735_Course_Projects_Fall-2026.docx` and the two accompanying research papers.

### RWSC-Fusion

RWSC-Fusion combines an isolated threat scan with a baggage scan using mask-guided, region-wise style control. Edge attention helps preserve detail. Its training combines reconstruction loss, logarithmic luminance loss, and saturation-difference correlation loss.

This is the recommended starting point because the laboratory can provide isolated scans directly. Start near the paper's 256 x 256 synthesis resolution and document changes to the architecture, losses, or training protocol. Preserve original-resolution scans for later use.

### Meta-TIP

Meta-TIP additionally addresses extracting threat features from cluttered source scans and adapting their appearance across datasets or scanner styles. Its main components include foreground-background contrastive learning, material-aware style-adaptive projection, and an unsupervised TIP loss.

Meta-TIP is the recommended starting framework for Option 2, where source threats come from cluttered public baggage scans. It already includes extraction and fusion; adding RWSC-Fusion afterward is not necessary. For Options 1 and 3, it can instead inform an optional material-guided style extension. The brief permits implementing either paper; reproducing both complete systems is not required.

## Labels

The recommended task is **multi-class object detection**, rather than only whole-image threat/no-threat classification.

For the confirmed three-class setup:

| Class ID | Object |
|---|---|
| 0 | Knife |
| 1 | Wrench |
| 2 | Scissors |

Each threat gets a class label and bounding box. An image may contain multiple annotated objects. A benign image has no threat-object annotations; it does not need a separate no-threat object class.

Two annotation types serve different purposes:

- **Synthesis masks:** binary masks locating the item's pixels for insertion and fusion.
- **Detection annotations:** class labels and bounding boxes used to train and evaluate the detector.

For synthetic images, transform the item and mask together and derive the bounding box from the transformed mask. The class comes from the known source item. Real threat-containing baggage images need their own verified annotations.

## Comparison of the three options

| Option | New laboratory scans | Main method | Main tradeoff |
|---|---:|---|---|
| 1. Collect everything in the laboratory | About 270 for the reduced study | RWSC-Fusion | Most collection and annotation work; limited specimen diversity |
| 2. Use public datasets entirely | 0 | Meta-TIP for extraction and fusion | No scanning, but more complicated source-item extraction |
| 3. Scan only isolated threats | 30 initially | RWSC-Fusion with public backgrounds | Small scanning workload; scanner styles may differ |

Counts assume three classes and one physical specimen per class. The 30 scans in Option 3 are a starting source library, not the entire training dataset. Public images provide the remaining data in Options 2 and 3.

### Option 1 Collect everything in the laboratory

Collect isolated threats, benign baggage, and real baggage containing threats. The reduced plan discussed was **270 total scans**, if collection time allows:

| Collection | Count |
|---|---:|
| Isolated-item scans | 30 |
| Benign baggage arrangements | 60 |
| Real threat-containing baggage scans, three per arrangement | 180 |
| **Total** | **270** |

For each arrangement, collect one benign scan, then one scan with each threat added separately and removed before the next. This is four scans per arrangement. A baggage arrangement means a configuration of a bag and its contents, not a separate physical bag for every scan.

One suggested grouped split was:

| Partition | Baggage arrangements | Benign scans | Threat-containing scans |
|---|---:|---:|---:|
| Training | 30 | 30 | 90 |
| Validation | 10 | 10 | 30 |
| Testing | 20 | 20 | 60 |
| **Total** | **60** | **60** | **180** |

Methodology: **isolated lab item + mask + benign lab baggage -> RWSC-Fusion -> synthetic image and automatic annotation**. Use real threat-containing lab scans to train, validate, and test the detector. Real images require verified object annotations.

This option provides control over acquisition and avoids laboratory-to-public scanner differences. With one threat per positive scan, the proposed split gives 20 real test instances per class across 20 test arrangements. It supports a small exploratory evaluation with limited statistical precision. Since there is only one specimen per class, it primarily tests known threat specimens in unseen baggage arrangements.

For initial development, start with **40 scans**: 30 isolated-item scans and ten benign baggage scans. No real threat-containing bags are included in that pilot. The earlier **70-scan pilot** added 30 real threat-containing scans, one per class for each of the ten arrangements. These additional scans can be postponed until the pipeline works.

The earlier proposals of approximately 1,260-1,500 scans were judged too demanding and are not current targets. The 270-scan plan is specific to Option 1, not an extra requirement for Options 2 or 3.

### Option 2 Use public datasets and Meta-TIP

**New laboratory scans: zero.** Use a suitable public dataset for threat-containing source images with instance masks, benign target backgrounds, and real annotated detector training, validation, and test images.

Methodology: **public threat-containing image + item mask -> Meta-TIP foreground feature extraction -> material-aware style-adaptive fusion with a public background -> synthetic image and annotation**.

Meta-TIP contains both extraction and fusion. It does not require RWSC-Fusion as a second model. Combining them would be an additional architecture experiment with extra implementation work.

Extraction matters because a masked X-ray crop can still contain the contribution of objects overlapping the threat. For example, a knife overlapping a book retains some of the book's appearance inside the knife mask. Meta-TIP attempts to separate these features before projection; the mask alone does not remove them, and perfect disentanglement is not guaranteed.

This route removes scanning work and uses varied existing images, but introduces the most complicated source-item extraction problem. Start with one dataset and a manageable fixed subset. Verify source masks and extraction quality before scaling up. The final dataset size depends on available annotations, class balance, and computing resources; no fixed public-data image count has been agreed.

### Option 3 Scan only isolated threat items

**Initial laboratory collection: three items x ten physical orientations = 30 scans.** Create a mask for each isolated scan. Public data supply all baggage backgrounds and real detector training, validation, and test images.

| Required data | Source |
|---|---|
| Isolated threat scans and masks | Laboratory |
| Benign backgrounds for synthetic training images | Public training partition |
| Real annotated detector training images | Public training partition |
| Real validation and test images | Separate public partitions |

Methodology: **isolated lab item + mask + public benign baggage -> RWSC-Fusion -> synthetic image and annotation**.

This avoids the clutter-removal step needed by Option 2. No laboratory benign-bag or threat-containing-bag collection is required for the main experiment; the professor has approved the substitution.

Physically change each item's orientation, including different sides where practical. Use the initial source library to verify loading, masks, placement, fusion, and automatic label export with a small set of public training backgrounds. Different orientations are views of the same specimen, not additional specimens.

The main technical challenge is scanner-style mismatch: laboratory scans can differ from public images in color, contrast, resolution, and material rendering. Addressing this is relevant to style-adaptive synthesis, but improved detection must be demonstrated experimentally.

Synthetic foreground diversity remains limited to the available laboratory specimens. However, real public training and test data provide additional appearances, allowing broader detection evaluation than the lab-only plan.

**This is the recommended balance for the current team: limited scanning, clean source items, and existing real evaluation data.**

### Dataset choice and professor approval

The expanded **PIDray** release is a promising candidate for Options 2 and 3. It contains 124,486 images across 12 prohibited-item categories, including 76,809 benign images, and supports detection and instance segmentation. Verify the actual download, available annotations, and benign-image coverage before committing; not every version or subset includes all of these data.

- [Official PIDray repository](https://github.com/lutao2021/PIDray)
- [Expanded PIDray paper](https://isrc.iscas.ac.cn/zhanglibo/pdfs/2023/International_Journal_of_Computer_Vision_2023.pdf)

Select classes that match the available source items and public annotations. Start with one dataset; cross-dataset experiments can be an extension.

The brief describes laboratory acquisition and public data as supplementary. For **Options 2 and 3**, obtain the professor's agreement to replace laboratory baggage collection with public data while retaining synthesis, automatic annotations, ablation, and real-image detector evaluation. For Option 3 with PIDray, this approval has been obtained.

## Separation and limitations

- For laboratory baggage collection, assign baggage/configuration IDs before synthesis or model training.
- Keep benign scans, threat-containing scans, repeat scans, and alternate views of the same arrangement in the same partition.
- Where possible, reserve different physical bags for testing as well.
- Generate synthetic training images using only training backgrounds and training-designated source items. For Option 2, source threat images and their masks must also come only from the training partition. Keep validation and test images out of generator training.
- For public datasets, preserve official test partitions, derive validation data from the training partition where necessary, and use available grouping information to avoid related scans crossing partitions.
- Keep pilot images in development/training. For Option 1, collect separate arrangements for final testing; for Options 2 and 3, use untouched public test images.
- Use validation data for settings and checkpoint selection; reserve the test set for final evaluation.

For **Option 1**, the same physical threat specimens will appear across partitions. Disclose that the experiment primarily evaluates known specimens in unseen baggage arrangements and cannot establish generalization to new designs. For **Option 3**, this limitation applies to the synthetic source library; public real data can support evaluation across additional appearances. Do not claim unseen physical specimen identities unless the dataset metadata actually establish that separation.

Additional synthetic combinations do not replace physical specimen diversity or independent real test data. Document class mappings, dataset versions, scanner differences, and all evaluation partitions.

## Implementation and experiments

1. Build a complete simple compositing pipeline with masks, placement, and automatic annotations.
2. Implement alpha blending and, if practical, multiplicative TIP as image-level baselines. Direct multiplication of pseudo-colored RGB values is an approximation to X-ray transmission behavior.
3. Implement and train the selected method: RWSC-Fusion for Options 1 and 3, or Meta-TIP/adaptation for Option 2. First check reconstruction and fusion on a small batch; also check foreground extraction for Option 2.
4. Train one consistent detector, such as a pretrained small YOLO model, under the following conditions:

| Experiment | Detector training data |
|---|---|
| A | Real data only |
| B | Real data plus simple composites |
| C | Real data plus learned synthetic images from the selected method |
| D | Real data plus images from a fusion/style-control ablation |

For RWSC-Fusion, the main ablation can replace region-wise style control with simpler feature fusion while keeping the rest of the setup comparable. Removing edge attention can be a further ablation. For Meta-TIP, test the contribution of material-aware style-adaptive projection; the foreground-background contrastive loss can be an additional ablation.

Match synthetic image counts, source/background pairings, placements, and class distributions across synthesis methods. Keep detector initialization, preprocessing, ordinary augmentation, and training budgets consistent. Repeat main comparisons with multiple random seeds if resources permit.

Real threat-containing baggage images are necessary for the real-only training condition and real validation/test evaluation. These are laboratory scans in Option 1 and public images in Options 2 and 3. Neither the 40-scan lab-only development pilot nor the 30 isolated-item scans alone can demonstrate downstream detection improvement.

## Evaluation

For detection, report mAP@0.5, mAP@0.5:0.95, per-class AP, precision, and recall on real test images. Include benign images to assess false positives and examine different levels of overlap.

For synthesis, combine qualitative examples with appropriate structural and distributional measures such as edge preservation and FID/KID. Use PSNR/SSIM only with meaningful references, such as sufficiently aligned real comparison scans or clearly defined background-preservation regions. Comparing a synthetic image with an unrelated real image does not measure pixel-level reconstruction quality.

Show failure cases and report whether augmentation helps, has no clear effect, or hurts. A reproducible, well-controlled result is the objective; matching the papers' reported gains is not guaranteed.

## Team responsibilities and deliverables

Suggested ownership:

- **Member 1:** laboratory collection where required, public-data preparation, masks, annotation checks, and data splits.
- **Member 2:** synthesis baselines, the selected fusion framework, and ablations.
- **Member 3:** detector training, metrics, experiment tracking, and reproducibility.

All members should help with collection and review. Start the real-only detector as soon as real annotated training data are available, rather than waiting for synthesis to be finished.

The brief requires the report, source code, environment/configuration files, preprocessing and training scripts, checkpoints, synthetic samples, quantitative synthesis results, ablations, downstream detection results, and reproducible generation/inference instructions.

Assessment weights are 30% for the eight-page IEEE-format report, 30% for software, 20% for the final presentation, 10% for the demonstration video, and 10% for the midterm report/presentation. Final deliverables are due 25 November. Leave time for a clean reproduction run, documentation, and presentation preparation.

## Next step

**Option 3 with PIDray is confirmed**, with knife, wrench, and scissors as the classes. Remaining open items: establish GPU access and confirm the midterm report date.

Initial review of the 52 collected scans found these issues to resolve before building the source library:

- Scans 57 and 58 (possibly 56) contain pliers, a separate PIDray class; exclude them from masks or rescan.
- Scans 8 (empty bag), 23 (scan artifact), and 25 (blank) are unusable as threat sources; check scan 7 for a bottom-edge artifact.
- The bag's metal zipper pulls look like threats in color; masks must exclude them.
- Overlapping items (e.g., scans 42 and 56) should be dropped as sources or rescanned separately.
- The scans are JPEG (about quality 75, 4:2:0 chroma subsampling), and scanner settings cannot be changed. Decode each scan once and keep all derived files as PNG, slightly erode or feather masks, and apply random JPEG-compression augmentation to all detector training images (real and synthetic) so compression artifacts do not become a threat cue. Report this as a limitation.

Then: build a scan manifest and per-instance masks, download and filter PIDray to the three classes, start the real-only detector baseline, and build the simple compositing baseline before implementing RWSC-Fusion.
