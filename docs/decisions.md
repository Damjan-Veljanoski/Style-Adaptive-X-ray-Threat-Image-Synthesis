# Decisions

Decisions the team has made, with the reason for each. Newest at the bottom. Refer to entries by ID (e.g., D-003) in the report and slides.

Only decisions the team has actually made go in the log. Options still under discussion go in **Pending decisions** at the end. If a decision is reversed, add a new entry that supersedes the old one and mark the old one `Superseded by D-xxx`. Do not delete entries.

Entry format:

```
## D-xxx: <short title>
- **Date:** YYYY-MM-DD
- **Decision:** what was decided
- **Why:** reasoning and evidence
- **Alternatives considered:** what was rejected and why (optional)
- **Consequences:** what this commits us to or rules out (optional)
```

---

## D-001: Route: lab-scanned isolated threats + PIDray (Option 3)
- **Date:** 2026-10-11 (recommended 2026-09-26; professor approved 2026-10-11)
- **Decision:** The lab scanner is used only for isolated threat items. PIDray supplies the benign baggage backgrounds for synthesis and all real detector training, validation and test images. No lab baggage collection.
- **Why:** The smallest scanning workload, clean source items without clutter removal, and an existing real annotated test set. The brief treats lab baggage as the primary data, so this needed explicit approval, which the professor gave.
- **Alternatives considered:** Option 1 (everything in the lab, about 270 scans plus manual annotation of real threat bags) was too much collection work. Option 2 (public data only, with Meta-TIP) would require extracting threat items from cluttered scans.
- **Consequences:** The scanner-style gap between the lab scanner and PIDray becomes a central issue (see L-003). Synthetic foreground diversity is limited to our physical items (see L-002).

## D-002: Classes: knife, wrench, scissors
- **Date:** 2026-10-11
- **Decision:** Three classes with fixed IDs: `0 = knife`, `1 = wrench`, `2 = scissors`.
- **Why:** These are the items physically available for scanning, and all three are PIDray categories (approx. 5.5k / 6.4k / 7.1k instances in the PIDray paper).
- **Consequences:** Pliers are a separate PIDray class and are out of scope (see D-007).

## D-003: Synthesis method: RWSC-Fusion
- **Date:** 2026-10-11
- **Decision:** Implement RWSC-Fusion (Duan et al., CVPR 2023) as the learned synthesis method, starting at the paper's 256×256 resolution. Original-resolution scans are preserved.
- **Why:** Our source items are clean isolated scans, which matches RWSC's input. Meta-TIP's main extra contribution (extracting threats from cluttered scans) is not needed under D-001.
- **Alternatives considered:** Meta-TIP. Material-aware ideas from Meta-TIP remain a possible optional extension.

## D-004: Task: multi-class object detection
- **Date:** 2026-09-26
- **Decision:** The downstream task is 3-class object detection (class label + bounding box per instance), not whole-image threat/no-threat classification. Benign images have no annotations; there is no "background" or "no threat" class.
- **Why:** Matches the brief's AP/mAP evaluation and PIDray's annotations.

## D-005: Data splits and leakage rules
- **Date:** 2026-10-11
- **Decision:** Keep PIDray's official test sets (easy, hard, hidden) untouched and use them only for final evaluation. Carve the validation set from the PIDray training set. Synthetic images use only PIDray training-split backgrounds. Validation is used for settings and checkpoint selection; the test set is used once per final model.
- **Why:** Prevents leakage and keeps the real-image evaluation independent, as the brief requires.

## D-006: Experiment design (A–D)
- **Date:** 2026-10-11
- **Decision:** Train one detector configuration under four conditions: A = real only; B = real + simple composites (alpha blending and multiplicative TIP); C = real + RWSC-Fusion images; D = real + an RWSC ablation (region-wise style control replaced by simpler fusion; removing edge attention as a further ablation). Detector, initialization, preprocessing, augmentation and training budget are identical across conditions. Synthetic counts, source/background pairings, placements and class balance are matched across B, C and D.
- **Why:** Isolates the effect of the synthesis method on real-image detection.

## D-007: Pliers and overlapping instances excluded from the source library
- **Date:** 2026-10-11
- **Decision:** Pliers visible in scans 57 and 58 (possibly 56) are not masked or used. Instances that overlap another item in the same scan (e.g., scans 42 and 56) are not used as synthesis sources.
- **Why:** Pliers are not one of our classes. An overlapping instance's mask also contains the other item's attenuation, so it is not a clean isolated source.

## D-008: JPEG handling
- **Date:** 2026-10-11
- **Decision:** Decode each lab JPEG once and save all derived files (cutouts, masks, composites, synthetic images) as PNG. Erode masks by 1–2 px or feather their edges. Apply random JPEG-compression augmentation (quality ~60–95) to **all** detector training images, real and synthetic, identically in A–D. Compute FID/KID on images stored in the same format. Do not apply deblocking or denoising filters to lab scans.
- **Why:** The scanner exports JPEG only and settings cannot be changed (L-001). Without augmentation the detector could learn compression artifacts as a threat cue, because PIDray images are PNG.

## D-009: Compute: one RTX 5070
- **Date:** 2026-10-11
- **Decision:** All training runs on a single shared RTX 5070 (12 GB). Use a PyTorch build for CUDA 12.8 or newer. Detector experiments use a fixed PIDray subset rather than the full dataset, and long runs go overnight.
- **Why:** It is the available hardware. 12 GB fits RWSC-Fusion at 256×256 and small YOLO models at 640 px.

## D-010: Midterm target (timeline superseded by D-014)
- **Date:** 2026-10-11
- **Decision:** Midterm report and presentation are due 2026-10-28. Team target: finished by 2026-10-26, experiments frozen 2026-10-24. Must-haves: masked source library, filtered PIDray splits, Experiment A results, simple-compositor samples, scanner-style comparison figure. Nice-to-haves: Experiment B results, first RWSC-Fusion samples.
- **Why:** Leaves two days of buffer before the deadline.

## D-011: Color augmentation reduced for X-ray images
- **Date:** 2026-10-11
- **Decision:** In detector training, no hue shift (`hsv_h: 0.0`, Ultralytics default 0.015) and reduced saturation jitter (`hsv_s: 0.3`, default 0.7). Brightness jitter stays at the default (`hsv_v: 0.4`). Set in `configs/detector.yaml` and applied identically in experiments A–D.
- **Why:** In pseudo-colored X-ray images, color encodes material: orange = organic, blue = metal/inorganic, green = mixed. Hue shifts and large saturation changes would distort this cue, so standard photo augmentation is inappropriate. Brightness changes are kept because they resemble thickness and density variation.
- **Alternatives considered:** Ultralytics defaults (fair across A–D but not X-ray-appropriate); disabling all color augmentation (less robustness to scanner differences).

## D-012: Hand-drawn polygon masks for the lab items
- **Date:** 2026-10-11
- **Decision:** The masks of the lab source library are drawn by hand as polygons in X-AnyLabeling (no SAM), saved as labelme JSON in `data/lab/manual/`. `scripts/build_lab_library.py` turns them into masks and cutouts; the automatic masks are only a fallback for scans not yet annotated (`mask_source` column in `instances.csv`). Conventions: one polygon per item labelled `knife`/`wrench`/`scissors`; holes (scissor finger loops, wrench ring and jaw openings) as separate polygons labelled `hole`; pliers and touching or overlapping items are not labelled (D-007).
- **Why:** The automatic masks have jagged, slightly too large outlines and broken or filled-in holes (L-010). On scan 6 the hand-drawn polygon follows the knife edge closely, while the automatic mask adds a 1–2 px halo (558 px extra, IoU 0.913 between the two). SAM with a box prompt was also less accurate than hand-drawn polygons.
- **Consequences:** About 53 items to draw (roughly 2–4 min each); scans can be split between team members.

## D-013: Detector settings fixed for experiments A–D
- **Date:** 2026-10-11
- **Decision:** Experiment A was trained with `configs/detector.yaml` as proposed: YOLO26s (COCO-pretrained), 640 px, 50 epochs, batch 16, seed 0, deterministic, no early stopping (patience 100), color augmentation per D-011, JPEG augmentation quality 60–95 with p = 0.5 (D-008). Experiments B–D reuse these settings unchanged (D-006).
- **Why:** The settings fit the schedule (76.5 min training on the RTX 5070). Training curves show no need to change the budget: validation mAP50-95 leveled off between epochs 40 and 50 (0.876 → 0.879, best epoch 48) and validation loss did not rise (no overfitting). Early stopping was not used because `best.pt` is already selected on validation, and stopping early would cut off YOLO's low-learning-rate and no-mosaic final epochs and give A–D different training budgets.

## D-014: Midterm schedule
- **Date:** 2026-10-11
- **Decision:** All midterm experiments, figures and analysis are finished by Monday 2026-10-26. Tuesday 2026-10-27 is only for finishing the report, making the slides and rehearsing. Submission and presentation on Wednesday 2026-10-28. Weekly plans: `docs/week1.md` (Oct 11–17), `docs/week2.md` (Oct 18–24), `docs/week3.md` (Oct 25–27). Supersedes the timeline in D-010.
- **Why:** Keeps a full day for writing and rehearsal; Experiment A finished on day 1, so B and a start on RWSC-Fusion fit before the midterm.

## D-015: Sequential filenames for manual scans
- **Date:** 2026-10-13
- **Decision:** At the user's request, name the 46 scan copies in `data/lab/manual/` consecutively `1.jpg`–`46.jpg` in original scan-number order; corresponding annotations use the same numeric stem and matching `imagePath`.
- **Why:** Simplify filenames for manual annotation.
- **Consequences:** Preserve raw scan identities in `data/lab/manual_filename_map.csv`; the library builder resolves annotation and initialization paths through this mapping. Raw scans retain their original names (D-012).

---

## Pending decisions

- **Development OS:** WSL2 (dataset kept on the Linux file system) vs native Linux vs Windows. Measure GPU utilization during training first.
- **PIDray images containing other classes:** used in Experiment A as proposed and implemented in `src/xray_tip/pidray.py`: keep the images and drop the other-class labels, so those objects count as bag contents. Training uses all train images with a target class plus negatives equal to 25% of that number (11,650 images); validation is a fixed 10% of the train split (2,946 images); test sets are used in full.
- **Rescans:** whether to rescan the wrenches from scans 57 and 58 without the pliers, and overlapping items separately.
- **Scan 7:** keep or drop, pending a check of the bottom-edge artifact.
- **PIDray source (L-009):** original release from Google Drive (`pidray.zip`, 11 GB, no benign images) vs. the expanded release via Baidu or course staff. If original: which images serve as synthesis backgrounds (e.g., train images with none of our three classes) and how false positives are measured.
- **RWSC-Fusion code:** check whether official code exists; otherwise implement from the paper.
