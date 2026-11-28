# Project overview: Style-Adaptive X-ray Threat Image Synthesis

COSC 635 (Deep Learning System Design), Fall 2026, Project 3. Three-person team.
Midterm report and presentation: **2026-10-28**. Final deliverables: **2026-12-01** (extended from 2026-11-25, D-019).

**In one sentence:** we scanned threat items on their own, paste them into thousands of real baggage X-rays with a learned, style-adaptive fusion network, and test whether those generated images make a detector better at finding real threats in real bags.

---

## 1. The problem

Airport and transit X-ray scanners increasingly use AI detectors to flag prohibited items. Training a detector needs thousands of X-ray images of bags **with threats inside**, each with a box drawn around the threat. Such images are rare (real bags almost never contain threats), slow to stage and scan, and expensive to label by hand.

## 2. The idea: Threat Image Projection (TIP)

Scan a threat (e.g., a knife) **by itself**, then digitally insert it into an X-ray of an ordinary bag. That gives a new training image of a bag with a knife in it, and the label comes for free because we know exactly where we put the knife. One scan can be reused thousands of times: different bags, positions, rotations and sizes.

## 3. Why it is not just copy-paste

- **X-ray images are transmissive.** Objects are see-through: where a knife overlaps a laptop, both show through and the overlap gets darker and changes color. A plain paste looks like a sticker.
- **Color means material.** Scanners render materials in pseudo-color: orange = organic, blue = metal, green = mixed. The pasted item must take on the right colors where it overlaps bag contents.
- **Scanners differ.** Our lab scanner renders items differently from the three scanners PIDray was collected with, so pasted items can stand out.

So we use a **learned fusion network, RWSC-Fusion** (Duan et al., CVPR 2023; D-003). It blends the item into the bag region by region and adapts its appearance (style) to the target bag. That is the "style-adaptive synthesis" in the title. Its training losses follow the physics of X-ray attenuation (a logarithmic luminance loss and a saturation-correlation loss).

## 4. Data

| Data | Source | Use |
|---|---|---|
| **Isolated threat scans** | 52 scans from the lab scanner (`data/lab/raw/`), items inside an empty bag; 37 hand-labelled scans, **44 items: 19 knives, 8 wrenches, 17 scissors** (several physical items per class; D-016) | The items we paste. Each becomes a cutout + mask (`data/lab/`). Masks are hand-drawn polygons (D-012). |
| **Bags and real detector data** | **PIDray**, original release (`pidray/`, 47,677 images, 12 classes). Converted to our 3 classes in `data/pidray_yolo/` | Backgrounds to paste into (17,191 train images with none of our classes); real training data (11,650 images); validation (2,946); official test sets: easy 9,482, hard 3,733, hidden 5,005 images |

- **Classes (D-002):** `0 knife`, `1 wrench`, `2 scissors`. Other PIDray classes stay in the images as ordinary bag contents (their labels are dropped).
- **Route (D-001):** the professor approved using PIDray instead of scanning packed bags in the lab.
- **No leakage (D-005):** synthesis uses only PIDray training images; the official test sets are used only for final evaluation.
- **Known data limitations:** lab scans are JPEG only (L-001, handled by D-008); few physical items per class (L-002); scanner style differences (L-003); no benign-only PIDray images in the original release (L-009).

## 5. Pipeline

```
lab scan ──► hand-drawn mask ──► item cutout ─┐
                                              ├──► synthesis ──► synthetic image + automatic YOLO label
PIDray bag (train split, none of our classes) ┘     (simple paste, or RWSC-Fusion)
                                                                   │
real PIDray training images ─────────────────────────────────────┤
                                                                   ▼
                                                          YOLO26s detector (same settings for A–D)
                                                                   │
                                                                   ▼
                                     evaluation on the real PIDray test sets (easy / hard / hidden)
```

## 6. The experiments (D-006)

The same detector (YOLO26s, identical settings in `configs/detector.yaml`, D-013) is trained once per condition and seed. Only the training images (and, for repeated runs, the seed) change, so any difference in the results comes from the synthetic data.

| Exp | Detector training data | Question it answers | Status |
|---|---|---|---|
| **A** | Real PIDray images only | How good is a detector without synthetic data? (the baseline) | **Done** (2026-10-11) |
| **B** | Real + **simple composites** (alpha blending and multiplicative TIP, no learning) | Does basic pasting already help? | **Done** (2026-10-24; multiplicative TIP, D-017) |
| **B+** | Real + multiplicative composites of **calibrated** items (item darkened per class and channel to PIDray's rendering, D-021, D-022) | Does matching the scanner style of the item help? (separates calibration from network) | **Done**, seeds 0–2 (2026-11-22) |
| **C** | Real + **RWSC-Fusion** synthetic images | Does learned, style-adaptive fusion help more than simple pasting? (main result) | First version C v2 (2026-10-25, one seed; dotted, over-saturated items, L-017). **Final version C3** (v3 losses on calibrated items, D-024): **done**, seeds 0–2 (2026-11-22) |
| **D** | Real + images from an **RWSC ablation** (region-wise style control replaced by simpler fusion; optionally no edge attention) | Is the style-control component what makes the difference? | First version D v2 (2026-10-25, one seed). **Final version D3** (concatenation instead of RWSC, same v3 losses): **done**, seeds 0–2 (2026-11-22) |

Fairness rules: B, B+, C and D use the same number of synthetic images, the same item/background pairings, positions and class balance. Only the blending method differs. A, B, B+, C3 and D3 are each trained with detector seeds 0, 1 and 2 (D-023).

### Final results (three seeds; `runs/analysis/seeds_comparison.md`, `docs/progress.md` 2026-11-22)

mAP50-95 on the real test sets, mean ± standard deviation over seeds, all classes (knife in brackets):

| condition | test_easy | test_hard | test_hidden |
|---|---|---|---|
| A real only | 0.704 ± 0.010 (0.308 ± 0.029) | 0.753 ± 0.003 (0.534 ± 0.005) | 0.609 ± 0.018 (0.322 ± 0.036) |
| B + multiplicative TIP | 0.767 ± 0.013 (0.490 ± 0.029) | 0.775 ± 0.005 (0.575 ± 0.014) | 0.627 ± 0.017 (0.356 ± 0.031) |
| B+ + calibrated multiplicative | 0.752 ± 0.005 (0.443 ± 0.026) | 0.770 ± 0.004 (0.561 ± 0.010) | 0.612 ± 0.011 (0.342 ± 0.027) |
| C3 + RWSC-Fusion v3 | 0.769 ± 0.009 (0.489 ± 0.021) | 0.777 ± 0.006 (0.580 ± 0.015) | 0.618 ± 0.007 (0.348 ± 0.011) |
| D3 + concat ablation v3 | 0.751 ± 0.010 (0.437 ± 0.035) | 0.768 ± 0.007 (0.555 ± 0.021) | 0.611 ± 0.005 (0.335 ± 0.019) |
| C3-g1: RWSC-Fusion v3, second generator instance | 0.757 ± 0.004 (0.468 ± 0.027) | 0.774 ± 0.005 (0.573 ± 0.021) | 0.616 ± 0.006 (0.332 ± 0.008) |
| C v2, first version (one seed) | 0.731 (0.384) | 0.760 (0.538) | 0.599 (0.319) |
| D v2, first version (one seed) | 0.752 (0.421) | 0.776 (0.580) | 0.611 (0.335) |

**Reading rule:** a difference between two conditions is called supported only if their three-seed ranges do not overlap; otherwise it is inconclusive. With three seeds, identical conditions give non-overlapping ranges by chance in 10% of comparisons (L-021).

- **Synthetic data helps on test_easy and test_hard** (supported for every synthetic condition against A, overall and for knives on test_easy); on test_hidden nothing is conclusive.
- **The fixed RWSC-Fusion (C3) ties the simple composite (B)**: no cell is supported either way. The first version (C v2) was clearly below B; its dotted, over-saturated items came from losses that constrained only local averages (L-017) and are gone in v3 (`runs/analysis/synthesis_side_by_side_v3.jpg`).
- **Calibrating the item to PIDray's style (B+) does not help**, and costs knife accuracy on test_easy (supported). The calibration was fitted on the train split; the real knives of test_easy turn out to be much paler than the train knives (reporting-only analysis, `docs/progress.md` 2026-11-22).
- **Neither the network nor the RWSC module is shown to improve detection.** With the first generator instance C3 was above B+ and above D3 on test_easy without overlap, but a second instance of the same generator (C3-g1: 0.757 ± 0.004 on test_easy) is not distinguishable from B+ or D3. The lead was within generator-to-generator variation (`docs/progress.md` 2026-11-23).
- **What the RWSC module does improve is the image:** it keeps the bag unchanged outside the item better than concatenation (MAE 2.0 against 3.0 grey levels).

**Knives are by far the weakest class** (L-012). The test sets contain knife designs, especially long thin kitchen blades, that the PIDray training set mostly lacks; these are often mistaken for scissors. Our lab knives include such blades, so knives are where synthetic data helps: knife mAP50-95 on test_easy rises from 0.31 to 0.49 with B or C3.

## 7. How results are measured

- **Detection (main):** mAP@0.5, mAP@0.5:0.95, precision, recall, overall and per class, on the three real PIDray test sets. Test images without our classes are included, so false alarms count.
- **Synthesis quality:** visual comparison with real PIDray threats; FID/KID with a real-vs-real reference; the edge-preservation measure Q^AB/F and edge intensity; item-region colour statistics and high-frequency energy; analysis by class, position, size and amount of overlap with bag contents; PSNR/SSIM/MAE of the network output against the bag outside the item (`runs/analysis/`, `docs/progress.md` 2026-11-21). RWSC v3 keeps the background at MAE 2.0 / PSNR 37.2 dB / SSIM 0.988 (the paper reports 1.94 / 39.1 dB).
- **Failure cases:** error galleries saved by every detector run (`eval/errors_<split>.jpg`).

## 8. Plan and schedule

| Period | Focus | Plan file |
|---|---|---|
| Week 1: Oct 11–17 | Data ready, Experiment A, start the simple compositor | `docs/plans/week1.md` |
| Week 2: Oct 18–24 | Experiment B, RWSC-Fusion implemented and training, first synthesis figures | `docs/plans/week2.md` |
| Week 3: Oct 25–27 | Oct 25–26: finish experiments, figures and analysis. Oct 27: report, slides, rehearsal (D-014) | `docs/plans/week3.md` |
| Oct 28 | **Midterm report and presentation** | |
| Oct 29 – Dec 1 | RWSC-Fusion fully trained, Experiments C and D, synthesis metrics, analysis by class/position/scale/overlap, 8-page IEEE report, final presentation, demo video, clean code release | `docs/plans/final_push_agent_brief.md` (experiments and analysis) |

## 9. Team roles

- **Member 1:** data (lab scans, masks, PIDray preparation, splits, style analysis).
- **Member 2:** synthesis (simple compositor, RWSC-Fusion, ablation).
- **Member 3:** detector training, evaluation, experiment tracking, reproducibility.

## 10. Where things are

| What | Where |
|---|---|
| Decisions (D-xxx), limitations (L-xxx), progress log | `docs/decisions.md`, `docs/limitations.md`, `docs/progress.md` |
| Weekly plans | `docs/plans/week1.md`, `docs/plans/week2.md`, `docs/plans/week3.md` |
| Detector settings | `configs/detector.yaml` |
| Generator settings, item calibration, final run lists | `configs/rwsc.yaml` (v3), `configs/rwsc_v2.yaml`, `configs/calibration.yaml`, `configs/final_runs.yaml` |
| Final results and analyses | `runs/analysis/seeds_comparison.md` (not in git), `docs/figures/10_final/`, `docs/summaries/07_results.md` |
| Task list and run ledger of the final experiments | `docs/plans/final_push_agent_brief.md` |
| Code | `src/xray_tip/` (masks, PIDray conversion, synthesis, fusion network, detector), `scripts/` |
| Experiment A | `notebooks/exp_A_real_only.ipynb`, results in `runs/detect/expA_real_only/summary.md` (not in git) |
| Environment | `environment.yml` (conda env `xray-tip`, Jupyter kernel "Python (xray-tip)") |
| Agent instructions | `AGENTS.md`, `CLAUDE.md` |
| Figures and tables for the report and slides | `docs/figures/` (captions in its `README.md`) |
| Full written summary of the project so far | `docs/summaries/` |
