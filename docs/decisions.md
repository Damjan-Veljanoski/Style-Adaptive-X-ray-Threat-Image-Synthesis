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

## D-016: Lab library from hand-drawn labels only
- **Date:** 2026-10-24
- **Decision:** The lab source library is built only from the hand-drawn labels in `data/lab/manual/`. Scans without a label are not used: their image copies (manual 37, 40, 43, 44, 46) were deleted and `manual_filename_map.csv` was trimmed to the 37 labelled scans. The automatic-mask fallback was removed from `scripts/build_lab_library.py`. The labels are used exactly as drawn by the team.
- **Why:** The team checked the labels and wants only verified, hand-drawn items in the synthetic data.
- **Consequences:** 37 scans, 44 items: 19 knives, 17 scissors, 8 wrenches. Unlabelled scans include the three edge-on knives (raw scans 10–12) and six wrench scans (47, 50, 52, 53, 54, 57). Raw scans in `Data Aug Project/` are unchanged. Supersedes the automatic fallback described in D-012.

## D-017: Synthesis protocol and experiment B method
- **Date:** 2026-10-24
- **Decision:** 3,000 synthetic images, 1,000 per class, one lab item per image (`configs/synthesis.yaml`, seed 0). Items: the 44 hand-labelled items, cycled evenly within each class. Backgrounds: 3,000 distinct PIDray train-split images with none of our classes, excluding the 2,330 negatives already used as real training images (pool of 14,861; D-005). Random rotation (0–360°) and horizontal flip. Item size: long side drawn from the real PIDray training boxes of the same class (medians: knife 177 px, wrench 188 px, scissors 168 px), zoom limited to 0.4–1.5×. Position: at least 90% of the item on the bag region. Box label from the transformed mask. Every choice is stored in `data/synth/pairings.csv`, reused unchanged for B, C and D. Experiment B uses **multiplicative TIP** (bag × item / 255 inside a ~1 px feathered mask); alpha pasting is rendered only for figures.
- **Why:** Multiplication follows X-ray transmission for stacked objects (RWSC-Fusion Eq. 1–4) and treats white (full transmission) as neutral, so the unlabelled finger holes and rings in the masks (L-014) have no effect. A fixed pairing file makes B, C and D differ only in the blending method (D-006). Class balance keeps the per-class comparison clean.
- **Alternatives considered:** alpha pasting as B (pastes white loop interiors and ignores transmission); more synthetic knives to target L-012 (would mix class balance with method).

## D-018: RWSC-Fusion implementation and training settings
- **Date:** 2026-10-24
- **Decision:** Implemented from the paper in `src/xray_tip/rwsc.py` (no official code, L-013). Training (`configs/rwsc.yaml`): 12,000 iterations × batch 8 of random 256×256 (item, bag, mask) crops, Adam lr 1e-4 with cosine decay, seed 0, loss L_LL + L_CSD + L_recon with w1 = w2 = 1. Inference runs at native resolution on a crop around the item and pastes the result back; pixels more than a few pixels outside the item keep the original bag. The ablation for experiment D replaces the RWSC module with feature concatenation (`--fusion concat`), everything else identical.
- **Why:** Matches the paper's resolution and losses within the compute budget (one RTX 5070, L-008). w1 = w2 = 1 makes the luminance loss target the multiplicative X-ray rule (μ_fb → μ_f·μ_b). Verified before training: the losses score the multiplicative composite better than alpha pasting or the plain bag (L_LL 0.960 vs 0.971 / 0.964; L_CSD 0.315 vs 0.548 / 0.553).

## D-019: Final deadline extended to 2026-12-01
- **Date:** 2026-11-21
- **Decision:** The professor extended the deadline for all final deliverables from 2026-11-25 to 2026-12-01. GPU work for the final experiments is to finish by 2026-11-29 12:00, leaving two days for the report, slides and video (`docs/final_push_agent_brief.md`).
- **Why:** Extension granted by the professor (reported by the user on 2026-11-21).
- **Consequences:** About eight days of GPU time instead of three, so the full queue in the brief (B+, retrained C and D, seeds 0–2, the remaining analyses) and its optional items fit. The midterm dates in D-010 and D-014 are unchanged.

## D-020: Fusion-loss changes for the final generators (v3)
- **Date:** 2026-11-21
- **Decision:** Approved by the user with `docs/final_push_agent_brief.md` (section 2). The v3 fusion losses may add: a pixel-level (multi-scale) luminance loss, a log-gradient term inside the dilated item region, a masked-correlation or pointwise saturation term, and the background term. Which of these are switched on is chosen from 1,500-iteration tests on train-split image gates only (brief section 5), never on a test mAP; the chosen configuration gets its own D-entry. The network architecture stays as in D-018.
- **Why:** The v2 losses constrain only 7×7 local means and a scale-invariant saturation correlation, so the network dithers and over-saturates the item (L-017), and Experiments C and D help less than B.
- **Alternatives considered:** keeping the v2 losses (known artifacts); an architecture change (needs the user).
- **Consequences:** Deviates further from the paper's loss (L-013, L-016). v2 settings stay reproducible from `configs/rwsc.yaml` (new options default to off). At most two test-informed design changes are allowed, each logged as an L-entry.

## D-021: Per-class, per-channel item exponents (calibration)
- **Date:** 2026-11-21
- **Decision:** Approved by the user with `docs/final_push_agent_brief.md`. Each lab item image is raised to a per-class, per-R/G/B-channel exponent before blending or fusion (white stays white). The exponents are fitted on PIDray train-split item statistics (`scripts/fit_item_calibration.py` → `configs/calibration.yaml`) and applied identically for B+, C3 and D3. The fusion loss keeps w1 = w2 = 1 on the calibrated item.
- **Why:** Real PIDray metal is near-black and lab metal is mid-blue (L-003). With w1 = w2 = 1 on the raw item the loss target is the plain composite, so C could at best tie B (L-017).
- **Alternatives considered:** the paper's estimate of w1, w2 inside the loss with w1 + w2 = 2 (not reproducible from the paper, L-013; class-specific exponents inside the loss would make the target ambiguous for a network without a class input).
- **Consequences:** Deviation from the paper (Eq. 12). Calibration uses train-split data only (D-005).

## D-022: Calibrated multiplicative control run "B+"
- **Date:** 2026-11-21
- **Decision:** Approved by the user with `docs/final_push_agent_brief.md`. Add condition B+ = real + 3,000 multiplicative composites of the calibrated items (same pairing file v2, same detector settings; `data/synth/multiplicative_cal`, run `expBp_multcal`).
- **Why:** B against B+ isolates the calibration; B+ against C3 isolates the network; C3 against D3 isolates the RWSC module.
- **Consequences:** Extends the A–D design of D-006 by one condition; D-006's fairness rules apply to it.

## D-023: Seeds 0, 1, 2 for the final comparison
- **Date:** 2026-11-21
- **Decision:** Approved by the user with `docs/final_push_agent_brief.md`. A, B, B+, C3 and D3 are each trained with detector seeds 0, 1 and 2 (`scripts/run_detector.py --seed`); everything else in `configs/detector.yaml` is unchanged (D-013). Results are reported as mean ± standard deviation over seeds. Reading rule: a difference between two conditions is called supported only if the three-seed ranges do not overlap, otherwise inconclusive. C v2 and D v2 stay single-seed historical results.
- **Why:** The C-versus-D gaps so far are within single-run variation (v1 → v2 moved single numbers by up to 0.03).
- **Consequences:** 10 more detector runs (about 16 GPU hours). The synthetic sets are not re-rendered per seed; only the detector seed changes.

## D-024: v3 fusion-loss configuration
- **Date:** 2026-11-21
- **Decision:** The final generators (`rwsc_v3`, `concat_v3`) are trained with `configs/rwsc.yaml` as of this date: calibrated items (D-021), L = 30·L_LL + L_sat + L_recon + 10·L_grad + 10·L_bg with w1 = w2 = 1, where L_LL is averaged over windows 1, 3 and 7 (ε 10⁻⁴ as before), L_sat is the pointwise saturation term |(1 − S_fb) − (1 − S_f')(1 − S_b)| on the item mask dilated by 7 px, L_grad is the log-gradient term on the same region (ε 0.02), and L_bg is the L1 distance to the bag more than 3 px outside the item. 12,000 iterations, bf16, everything else as D-018. Chosen under the authority of D-020 (user-approved with the brief).
- **Why:** Selected on the train-split image gates only (brief section 5), from nine 6,000-iteration tests (`runs/analysis/loss_tests.md`, `docs/progress.md` 2026-11-21); no detector or test result was used. Among the variants, only those with the pointwise term pass G5 together with G1, G2 and the first condition of G3; `t3L_point_bg10` has the item statistics closest to the calibrated composite (saturation / value differences knife +2 / +2, wrench −4 / +1, scissors +4 / −2 grey levels; R/G/B 0.98 / 1.03 / 1.02) and the fewest changes among them.
- **Alternatives considered:** the paper's correlation form of L_CSD, global or masked, which is closer to the paper but leaves saturation about 15 grey levels too high and shifts the channels (G 1.06–1.11, R 0.91–0.93; fails G5); ε 10⁻⁶ in L_LL (fixes the dark-pixel bias of L-019 when the correlation form is used, but changes nothing once the pointwise and log-gradient terms are on); λ_bg 30 (background error 3.06 against 3.23 for λ_bg 10 in the ε 10⁻⁶ pair, with the red ratio falling to 0.94); λ_bg 1 (background error 4.7).
- **Consequences:** No variant met G4 (raw output within 3 grey levels of the bag outside the item) at 6,000 iterations (best 3.06–3.27); it is checked again on the full-length models. G3's second condition cannot be met for wrench and scissors (L-018). The saturation term is no longer the paper's Eq. 15–16, a further deviation (L-013, L-017). The v2 settings stay in `configs/rwsc_v2.yaml`.

## D-025: Final presentation and final report: scope, format and framing
- **Date:** 2026-11-28
- **Decision:** Decided by the user. (1) The final presentation is one talk deck of about 15–18 slides in the format of the midterm decks, without code snippets; it explains the project again and shows the midterm state next to the final state on every topic. (2) The written deliverable is the complete final report: 8 pages, IEEE two-column, Word and PDF, in the format of the midterm report. (3) Both state the result as it is: the corrected RWSC-Fusion ties the multiplicative composite and does not beat it; the calibration does not help; the lead of C3 over B+ and D3 is not claimed (L-021). (4) The work is done on its own branch (`worktree-final-deliverables`, a separate git worktree), because `main` is in use.
- **Why:** The final deliverables are due 2026-12-01, and the midterm documents were the agreed format. The framing follows the measured results (`summaries/08_interpretation.md`, section 8.0).
- **Alternatives considered:** a second, longer backup deck as at the midterm; a short report of the changes only; collecting the negative findings on one slide at the end. The user chose against each.
- **Consequences:** Supersedes the note in `docs/final_push_agent_brief.md` that the report and slides are written by the team only: the team reviews and edits these versions. Both are generated by scripts (`scripts/make_final_presentation.js`, `scripts/make_final_report.py`), so text changes go into the scripts. The demo video is not covered.

## D-026: Code release layout: library plus notebooks, no scripts
- **Date:** 2026-11-28
- **Decision:** Decided by the user. On `main`, `src/xray_tip/` stays as the importable library, `scripts/` is deleted, and the logic of every pipeline script moves into ten new numbered notebooks (00 to 09). The last one is an interactive demo: choose an item, a background, rotation, size, position and the blending technique, and see the output. All current notebooks (`notebooks/team/`, `notebooks/demo/`, `exp_A_real_only.ipynb`) are removed from `main`. The environment is defined by `pyproject.toml` and `uv.lock` for Windows, macOS and Linux.
- **Why:** The software package is graded as a GitHub repository that others can run. One place for the code, one set of notebooks and one lock file are easier to follow than 28 scripts, 23 generated notebooks and a Windows-only conda file.
- **Alternatives considered:** notebooks only, with `src/` deleted too (long notebooks, repeated code); keeping `src/`, a trimmed `scripts/` and explanatory notebooks (least change, but not "everything in notebooks").
- **Consequences:** Functions used by more than one notebook, or inside a data-loader worker, must live in the library. The notebook generators and the report generators are not ported; they stay on `team-docs` (D-028). The work is specified in `docs/repo_cleanup_agent_prompt.md`. Portability fixes were made first, on 2026-11-28, so the cleanup does not have to change behaviour (L-023, L-024).

## D-027: Data and trained models are shared through one Google Drive folder
- **Date:** 2026-11-28
- **Decision:** Decided by the user. Two archives in the Drive folder "rwsc" (`https://drive.google.com/drive/folders/1e0Y8jLstm2m9PeiZoF5zKk0l12A0lyI8?usp=sharing`): `pidray.zip` (the team's copy of the original PIDray release, 11.65 GB) and `xray_tip_artifacts.zip` (1.35 GB: the 26 detector runs of `configs/final_runs.yaml` with `best.pt`, six generator runs, `runs/analysis/`, 100 sample images of each of six synthetic sets, `yolo26s.pt`). Both extract at the repository root. The README tells users to download and extract them.
- **Why:** These files are git-ignored and too large for git; the brief asks for trained checkpoints, synthetic-image samples and quantitative results.
- **Alternatives considered:** artifacts only, with PIDray from its official link (two downloads for the user); everything, about 28 GB with all 17 synthetic sets and every run.
- **Consequences:** `data/pidray_yolo/` and the full synthetic sets are not shared; a notebook rebuilds them. Re-hosting PIDray is the team's responsibility under the dataset's academic-use terms; the README also names the official source. Run snapshots inside the archive keep the absolute paths of the original machine (they are run records).

## D-028: Branch `team-docs` keeps the full history; `main` becomes a minimal release
- **Date:** 2026-11-28
- **Decision:** Decided by the user. Everything is first organized (nothing deleted) and committed on a new branch `team-docs`. `main` is then reduced to README, library code, configs, notebooks, lab data and the final report.
- **Why:** The grader needs a small repository that runs; the team keeps its decision, limitation and progress logs, summaries, figures, slides, original scripts and notebooks.
- **Alternatives considered:** keeping everything on `main`, reorganized; trimming only the weekly plans, agent files and paper PDFs.
- **Consequences:** After the cleanup these logs exist only on `team-docs`. The README on `main` points to that branch. D- and L- numbers in code comments refer to it.

## D-029: Raw lab scans move to `data/lab/raw/`
- **Date:** 2026-11-28
- **Decision:** Decided by the user. `Data Aug Project/` is renamed to `data/lab/raw/` with `git mv` during the cleanup. File contents are not touched.
- **Why:** A folder name with spaces at the repository root, apart from the rest of the lab data, is awkward in a release.
- **Alternatives considered:** leaving the folder where it is and describing it in the README.
- **Consequences:** Lifts the "never rename" rule of `AGENTS.md` for this one move. References in `scripts/make_report_assets.py`, `scripts/make_team_notebooks.py`, `AGENTS.md` and the documents are updated with the move. Done on 2026-11-28 on branch `team-docs` (first step of the cleanup; `docs/progress.md`, 2026-11-28, "Repository organized on branch `team-docs`").

---

## Pending decisions

- **RWSC-Fusion loss weight (L-016):** Experiment C was run with L_LL weighted 30× because the paper's equal weights recolour the images. Confirm, or choose another fix (e.g. per-channel w1/w2 estimation as in the paper) for the final report. *(2026-11-21: the v3 losses keep λ_LL = 30 and add the terms of D-024; the per-channel exponents are now applied to the item image, D-021.)*
- **Development OS:** WSL2 (dataset kept on the Linux file system) vs native Linux vs Windows. Measure GPU utilization during training first.
- **PIDray images containing other classes:** used in Experiment A as proposed and implemented in `src/xray_tip/pidray.py`: keep the images and drop the other-class labels, so those objects count as bag contents. Training uses all train images with a target class plus negatives equal to 25% of that number (11,650 images); validation is a fixed 10% of the train split (2,946 images); test sets are used in full.
- **Rescans:** whether to rescan the wrenches from scans 57 and 58 without the pliers, and overlapping items separately.
- **Scan 7:** keep or drop, pending a check of the bottom-edge artifact.
- **PIDray source (L-009):** original release from Google Drive (`pidray.zip`, 11 GB, no benign images) vs. the expanded release via Baidu or course staff. If original: which images serve as synthesis backgrounds (e.g., train images with none of our three classes) and how false positives are measured.
- **Item zoom limit (L-015 follow-up):** the 0.4–1.5× zoom limit (`configs/synthesis.yaml`) clips 605 of 3,000 pairings, so synthetic scissors are smaller than real ones (median long side 150 vs 168 px). Recommendation: raise the upper limit (e.g. to 2.0×) for the final-report runs, accepting more JPEG blur on small lab items, and check whether test_hidden scissors still drop below A.
- *(Moved 2026-11-21: fusion-model fixes → D-020, item exponents → D-021, calibrated control B+ → D-022, repeated seeds → D-023.)*
- **More item variety (recommended):** label the three edge-on knives (raw scans 10–12) and the six unlabelled wrench scans (D-016) before regenerating pairings; test knives that fail are mostly long thin blades (L-012).
