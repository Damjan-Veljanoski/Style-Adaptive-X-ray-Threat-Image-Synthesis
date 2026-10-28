# Project overview: Style-Adaptive X-ray Threat Image Synthesis

ECCE 735 (Advanced Computer Vision Paradigms), Fall 2026, Project 3. Three-person team.
Midterm report and presentation: **2026-10-28**. Final deliverables: **2026-11-25**.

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
| **Isolated threat scans** | 52 scans from the lab scanner (`Data Aug Project/`), items inside an empty bag; 37 hand-labelled scans, **44 items: 19 knives, 8 wrenches, 17 scissors** (several physical items per class; D-016) | The items we paste. Each becomes a cutout + mask (`data/lab/`). Masks are hand-drawn polygons (D-012). |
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

The same detector (YOLO26s, identical settings in `configs/detector.yaml`, D-013) is trained four times. Only the training images change, so any difference in the results comes from the synthetic data.

| Exp | Detector training data | Question it answers | Status |
|---|---|---|---|
| **A** | Real PIDray images only | How good is a detector without synthetic data? (the baseline) | **Done** (2026-10-11) |
| **B** | Real + **simple composites** (alpha blending and multiplicative TIP, no learning) | Does basic pasting already help? | **Done** (2026-10-24; multiplicative TIP, D-017) |
| **C** | Real + **RWSC-Fusion** synthetic images | Does learned, style-adaptive fusion help more than simple pasting? (main result) | **Done once** (2026-10-24; RWSC-Fusion v2, L-016); improved version by Nov 25 |
| **D** | Real + images from an **RWSC ablation** (region-wise style control replaced by simpler fusion; optionally no edge attention) | Is the style-control component what makes the difference? | **Done once** (2026-10-24; concatenation instead of RWSC) |

Fairness rules: B, C and D use the same number of synthetic images, the same item/background pairings, positions and class balance. Only the blending method differs.

### Results so far (single seed, pairing file v2 from 2026-10-25; `runs/analysis/comparison.md`)

mAP50-95 on the real test sets, all classes (knife in brackets):

| exp | test_easy | test_hard | test_hidden |
|---|---|---|---|
| A real only | 0.713 (0.339) | 0.752 (0.535) | 0.598 (0.288) |
| B + multiplicative TIP | **0.778 (0.521)** | **0.780 (0.588)** | **0.616 (0.341)** |
| C + RWSC-Fusion | 0.731 (0.384) | 0.760 (0.538) | 0.599 (0.319) |
| D + concat ablation | 0.752 (0.421) | 0.776 (0.580) | 0.611 (0.335) |

Synthetic data helps, mostly for knives; simple multiplicative TIP helps most. Our RWSC-Fusion reimplementation produces over-saturated, speckled items (`runs/analysis/synthesis_side_by_side.jpg`) and helps less. Details in `docs/progress.md` (2026-10-24).

**Knives are by far the weakest class** (L-012). The test sets contain knife designs, especially long thin kitchen blades, that the PIDray training set mostly lacks; these are often mistaken for scissors. Our lab knives include such blades, so knives are where synthetic data has the most room to help. This must be shown by experiments B–D.

## 7. How results are measured

- **Detection (main):** mAP@0.5, mAP@0.5:0.95, precision, recall, overall and per class, on the three real PIDray test sets. Test images without our classes are included, so false alarms count.
- **Synthesis quality:** visual comparison with real PIDray threats; FID/KID (distribution realism); edge-preservation measures; analysis by class, position, size and amount of overlap with bag contents. PSNR/SSIM only where a meaningful reference exists (e.g., background regions that should stay unchanged).
- **Failure cases:** error galleries saved by every detector run (`eval/errors_<split>.jpg`).

## 8. Plan and schedule

| Period | Focus | Plan file |
|---|---|---|
| Week 1: Oct 11–17 | Data ready, Experiment A, start the simple compositor | `docs/week1.md` |
| Week 2: Oct 18–24 | Experiment B, RWSC-Fusion implemented and training, first synthesis figures | `docs/week2.md` |
| Week 3: Oct 25–27 | Oct 25–26: finish experiments, figures and analysis. Oct 27: report, slides, rehearsal (D-014) | `docs/week3.md` |
| Oct 28 | **Midterm report and presentation** | |
| Oct 29 – Nov 25 | RWSC-Fusion fully trained, Experiments C and D, synthesis metrics, analysis by class/position/scale/overlap, 8-page IEEE report, final presentation, demo video, clean code release | (to be planned after the midterm) |

## 9. Team roles

- **Member 1:** data (lab scans, masks, PIDray preparation, splits, style analysis).
- **Member 2:** synthesis (simple compositor, RWSC-Fusion, ablation).
- **Member 3:** detector training, evaluation, experiment tracking, reproducibility.

## 10. Where things are

| What | Where |
|---|---|
| Decisions (D-xxx), limitations (L-xxx), progress log | `docs/decisions.md`, `docs/limitations.md`, `docs/progress.md` |
| Weekly plans | `docs/week1.md`, `docs/week2.md`, `docs/week3.md` |
| Detector settings | `configs/detector.yaml` |
| Code | `src/xray_tip/` (masks, PIDray conversion, detector), `scripts/` |
| Experiment A | `notebooks/exp_A_real_only.ipynb`, results in `runs/detect/expA_real_only/summary.md` (not in git) |
| Environment | `environment.yml` (conda env `xray-tip`, Jupyter kernel "Python (xray-tip)") |
| Agent instructions | `AGENTS.md`, `CLAUDE.md` |
| Figures and tables for the report and slides | `report_assets/` (captions in its `README.md`) |
| Full written summary of the project so far | `summaries/` |
