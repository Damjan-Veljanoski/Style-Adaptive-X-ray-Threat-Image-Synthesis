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
- **Status:** open

