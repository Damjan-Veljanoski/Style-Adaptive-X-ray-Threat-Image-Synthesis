"""Build the final report as an IEEE-style two-column Word document (8 pages).

    python scripts/make_final_report.py            # -> docs/report/final_report.docx
    python scripts/make_final_report.py --pdf      # also docs/report/final_report.pdf (needs Microsoft Word)

Same layout and helpers as the midterm report (scripts/make_midterm_report.py). Text is written here.
Numbers come from the measured runs: the detection table is read from docs/figures/09_tables/final_*.csv
(written by scripts/make_report_assets.py from runs/analysis/seeds_summary.csv); the other values are
those logged in docs/progress.md and docs/summaries/07_results.md, section 7.0. Figures are read from
docs/figures/ (scripts/make_report_assets.py and scripts/make_final_presentation_figures.py).
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_midterm_report import (AFFILIATION, ASSETS, AUTHORS, PAGE_W, Report, export_pdf, fmt,  # noqa: E402
                                 font)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "report" / "final_report.docx"
TABLES = ASSETS / "09_tables"
FIGS = ASSETS / "11_final_presentation"


def read_rows(name: str) -> list[dict]:
    with open(TABLES / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def detection_rows() -> list[list[str]]:
    """Rows of the main table: the five conditions, the two first-version runs and the three controls."""
    main = {r["condition"].split(" ")[0]: r for r in read_rows("final_main_results_mAP50-95.csv")}
    opt = {r["condition"].split(" ")[0]: r for r in read_rows("final_optional_conditions_mAP50-95.csv")}
    cols = ["test_easy", "test_hard", "test_hidden", "knife easy", "knife hard", "knife hidden"]
    short = lambda v: v.replace(" (1 seed)", "")  # noqa: E731
    rows = []
    for key, label in [("A", "A real only"), ("B", "B + multiplicative TIP"), ("B+", "B+ + calibrated mult. TIP"),
                       ("C3", "C3 + RWSC-Fusion v3"), ("D3", "D3 + concat ablation v3")]:
        rows.append([label, main[key]["val"]] + [main[key][c] for c in cols])
    rows.append(["*First version (midterm), one seed*"] + [""] * 7)
    for key, label in [("C", "C v2 + RWSC-Fusion v2"), ("D", "D v2 + concat ablation v2")]:
        rows.append([label, short(main[key]["val"])] + [short(main[key][c]) for c in cols])
    rows.append(["*Controls, three seeds each*"] + [""] * 7)
    # validation means of the controls: docs/figures/10_final/seeds_comparison.md
    for key, label, val in [("C3-g1", "C3-g1: second instance of the C3 generator", "0.892 ± 0.000"),
                            ("E", "E: C3 without edge attention", "0.889 ± 0.003"),
                            ("F", "F: B+ with a bag-noise layer", "0.891 ± 0.001")]:
        rows.append([label, val] + [opt[key][c] for c in cols])
    return rows


def per_class_rows() -> list[list[str]]:
    """Mean wrench and scissors mAP@0.5:0.95 per condition as 'easy / hard / hidden' (means only)."""
    rows = read_rows("final_per_class_mAP50-95.csv")
    cell = lambda cond, cls: " / ".join(  # noqa: E731
        next(r[cls] for r in rows if r["split"] == s and r["condition"] == cond).split(" ")[0]
        for s in ("test_easy", "test_hard", "test_hidden"))
    return [[c, cell(c, "wrench"), cell(c, "scissors")] for c in ("A", "B", "B+", "C3", "D3")]


def build() -> Report:
    R = Report()
    d = R.doc

    # ---- title block (one column)
    p = fmt(d.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, after=6)
    font(p.add_run("Style-Adaptive X-ray Threat Image Synthesis"), 22)
    t = d.add_table(rows=1, cols=len(AUTHORS))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, (name, sid) in zip(t.rows[0].cells, AUTHORS):
        cell.width = Inches(PAGE_W / len(AUTHORS))
        p = fmt(cell.paragraphs[0], WD_ALIGN_PARAGRAPH.CENTER, after=1)
        font(p.add_run(name), 11)
        p = fmt(cell.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, after=1)
        font(p.add_run(f"ID {sid}"), 10)
        for line in AFFILIATION:
            p = fmt(cell.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER)
            font(p.add_run(line), 10, italic=line != AFFILIATION[-1])
    p = fmt(d.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=6, after=10)
    font(p.add_run("COSC 635 Deep Learning System Design, Fall 2026, Project 3: Final Report"), 10, italic=True)

    R.columns(2)

    # ---- abstract
    p = fmt(d.add_paragraph(), after=4)
    font(p.add_run("Abstract"), 9, bold=True, italic=True)
    font(p.add_run("—Detectors for prohibited items in X-ray baggage images need many annotated images of "
                   "bags that contain threats, which are rare and costly to collect. We scanned isolated "
                   "knives, wrenches and scissors on a laboratory scanner, hand-annotated 44 items and "
                   "inserted them into PIDray baggage images with physics-based multiplicative threat image "
                   "projection (TIP), with our reimplementation of RWSC-Fusion, and with an ablation that "
                   "replaces its style-control module by concatenation. All methods share one pairing file. "
                   "In our midterm report the learned fusion helped a YOLO26s detector less than the simple "
                   "composite (0.731 against 0.778 mAP@0.5:0.95 on the real test_easy set, one seed). We "
                   "traced this to our training losses, which allowed a dot pattern and over-saturated "
                   "items, replaced them, calibrated the item colours to PIDray's rendering, and repeated "
                   "every condition with three seeds. Synthetic data raises mAP@0.5:0.95 on test_easy from "
                   "0.704 ± 0.010 to 0.767 ± 0.013 with multiplicative TIP and to 0.769 ± 0.009 with the "
                   "corrected RWSC-Fusion, mostly through knives (0.308 to 0.49), and by about 0.02 on "
                   "test_hard; nothing is conclusive on test_hidden. The corrected learned fusion ties the "
                   "simple composite. Colour calibration, the style-control module and edge attention do "
                   "not measurably improve detection, and an apparent lead of the fusion network did not "
                   "repeat when its generator was trained a second time."), 9, bold=True)
    p = fmt(d.add_paragraph(), after=6)
    font(p.add_run("Index Terms"), 9, bold=True, italic=True)
    font(p.add_run("—X-ray security imaging, threat image projection, image fusion, synthetic data, "
                   "prohibited item detection."), 9, bold=True)

    # ---- I. Introduction
    R.h1("Introduction")
    R.para("Automatic prohibited-item detection in X-ray baggage images has an unusual data problem: images "
           "of bags that contain threats are rare in operation, and collecting and annotating them is slow. "
           "Threat Image Projection (TIP) superimposes isolated threat scans onto benign baggage scans, so "
           "that the class and bounding box of every inserted item are known without manual labelling "
           "[1]–[3]. X-ray images are transmissive, so overlapping objects attenuate the beam "
           "multiplicatively, and scanners render dual-energy measurements as pseudo-colour in which hue "
           "encodes material. Different scanners render the same object differently. Style-adaptive fusion "
           "networks such as RWSC-Fusion [4] and Meta-TIP [5] learn to blend the item into the target bag's "
           "appearance.")
    R.para("The project brief asks us to reproduce one of these methods, compare it with a simple "
           "compositing baseline, ablate its main component, evaluate the realism of the synthetic images, "
           "and test whether they improve a detector on independent *real* test images. Our midterm "
           "report answered this with one training run per experiment: every synthetic set helped, but the "
           "simple composite helped most and our RWSC-Fusion least. It left one question open: does a "
           "correctly coloured, better-trained RWSC-Fusion close the gap to multiplicative TIP?")
    R.para("This report answers it. Table I lists what changed. In short: (i) we found the cause of the "
           "weak learned fusion in our own loss functions and replaced them; (ii) we added a colour "
           "calibration of the lab items and a calibrated composite as a control; (iii) every condition was "
           "trained with three seeds and compared with a fixed reading rule; (iv) the analyses the brief "
           "requires were completed. The corrected RWSC-Fusion now ties the simple composite. It does not "
           "beat it, and the controls show that the remaining differences between synthetic sets are "
           "within run-to-run variation.")
    R.table("What changed between the midterm and the final report",
            ["", "midterm", "final"],
            [["lab item colour", "as scanned", "calibrated per class and channel (set B+)"],
             ["fusion losses", "v2: 7×7 luminance, correlation saturation", "v3: pixel-level luminance, pointwise "
              "saturation, log-gradient, background"],
             ["generator choice", "by eye, one colour check", "seven gates on train-split images"],
             ["detector runs", "4, one seed", "24, three seeds per condition"],
             ["RWSC-Fusion, test_easy", "0.731", "0.769 ± 0.009"],
             ["RWSC-Fusion minus B", "−0.047", "+0.002"],
             ["knife, test_easy, RWSC", "0.384", "0.489 ± 0.021"],
             ["bag change (MAE)", "6.11", "2.02"],
             ["bag PSNR / SSIM", "28.5 dB / 0.828", "37.2 dB / 0.988"],
             ["FID (real vs real 13.93)", "23.60", "22.97"],
             ["ablations and controls", "concatenation", "+ no edge attention, second generator, noise layer"],
             ["synthesis measures", "FID, KID, PSNR", "+ SSIM, Q^{AB/F}, edge intensity, by overlap / scale / "
              "location"]],
            [1.3, 0.95, 1.25], size=7.5, left_cols=3,
            note="mAP@0.5:0.95 on real test images. Midterm values are single runs with the first-version "
                 "(v2) generator; final values are means ± standard deviation over seeds 0–2.")

    R.wide_figure(ASSETS / "01_pipeline/pipeline_diagram.png",
                  "Pipeline. Lab items and PIDray training bags are combined according to one shared pairing "
                  "file; the methods differ only in the blending step. In the final version the items are "
                  "first colour-calibrated (sets B+, C3, D3), and the detector is trained with three seeds "
                  "per condition and evaluated on the real PIDray test sets.", width=4.6)

    # ---- II. Related work
    R.h1("Related Work")
    R.para("**Physics-based TIP.** Rogers *et al.* [1] project threats into cargo X-ray images using the "
           "approximately multiplicative nature of transmission; Mery and Katsaggelos [2] use the equivalent "
           "additive form in the logarithmic domain; Bhowmik *et al.* [3] composite threats into baggage "
           "images for detector training. These methods are simple and physically grounded but do not adapt "
           "the item to the style of a different scanner.")
    R.para("**Learned X-ray fusion.** RWSC-Fusion [4] is an unsupervised colour X-ray fusion network. A "
           "shared encoder with edge-attention (EA) blocks extracts features of item and bag; a region-wise "
           "style-controlled (RWSC) module predicts pixel-wise scale and shift parameters, separately for "
           "the overlap region and the rest of the bag, and modulates the normalised bag features. It is "
           "trained without ground truth by a luminance loss in logarithmic form (LL), which encodes the "
           "multiplicative rule, and a correlation loss of saturation differences (CSD). The authors report "
           "an mAP gain of more than 3% with YOLOv4. Meta-TIP [5] additionally extracts clean items from "
           "cluttered scans; our items are already isolated, so we chose RWSC-Fusion. No official code "
           "exists for either. PIDray [6], [7] provides 47,677 annotated images of 12 classes with official "
           "easy, hard and hidden test sets.")

    # ---- III. Data
    R.h1("Data")
    R.para("**Laboratory items.** We acquired 52 scans of isolated items. The scanner exports only "
           "1440×960 JPEG images (about quality 75, 4:2:0). Polygon masks were drawn by hand in "
           "X-AnyLabeling for 37 usable scans, giving 44 items: 19 knives, 17 scissors and 8 wrenches "
           "(Fig. 2), which are views of only a few physical objects. Each JPEG is decoded once and all "
           "derived files are PNG. The items are unchanged since the midterm.")
    R.figure(ASSETS / "02_data/lab_items_all_44.jpg",
             "All 44 hand-annotated laboratory items used for synthesis (white-background cutouts).",
             width=2.7)
    R.para("**PIDray splits.** We use the original release reduced to knife, wrench and scissors (Table "
           "II). Validation is a fixed random 10% of the official training split and is used only for "
           "checkpoint selection; the official test sets are used once, for final evaluation. Synthesis "
           "backgrounds are 3,000 of the 14,861 training-split images that contain none of our classes and "
           "are not used as real negatives. No validation or test image enters synthesis, generator "
           "training or the choice of any generator setting.")
    R.table("PIDray images and instances used (3 classes)",
            ["split", "images", "with targets", "knife", "wrench", "scissors"],
            [["train", "11,650", "9,320", "2,984", "3,893", "3,950"],
             ["val", "2,946", "1,011", "306", "457", "402"],
             ["test_easy", "9,482", "2,625", "928", "714", "983"],
             ["test_hard", "3,733", "1,994", "829", "872", "1,222"],
             ["test_hidden", "5,005", "1,505", "502", "501", "503"]],
            [0.75, 0.55, 0.65, 0.5, 0.5, 0.55])
    R.para("**Scanner-style gap.** Our scanner renders metal much brighter and paler than PIDray's: in "
           "multiplicative composites, knife pixels have mean HSV value 141 and saturation 121, against 119 "
           "and 162 for real PIDray training knives; wrenches 96 against 58 in value.")

    # ---- IV. Method
    R.h1("Method")
    R.h2("Synthesis protocol")
    R.para("Each method produces 3,000 images, 1,000 per class, one inserted item per image, from the same "
           "pairing file (Fig. 1). Items are cycled evenly within each class and every sample uses a distinct "
           "bag. The item receives a random rotation and horizontal flip, and its long side is drawn from "
           "the size distribution of real training boxes of its class (zoom limited to 0.4–1.5×). It is "
           "placed with at least 90% of its area on the bag region, which is found by median filtering, "
           "thresholding and morphology. The YOLO box is computed from the transformed mask, so labels are "
           "identical for all sets. The pairing file is the midterm one; every final set is comparable with "
           "the midterm sets image by image.")
    R.h2("Multiplicative TIP (B) and item calibration (B+)")
    R.para("By the Beer–Lambert law the transmissions of stacked objects multiply, so with intensities in "
           "[0, 1] and a mask α feathered by about 1 px the composite is")
    R.equation("I = (1 − α) · I_b + α · I_f · I_b ,", 1)
    R.para("applied per colour channel. To reduce the scanner-style gap, the final sets first raise each "
           "channel c of the item image to an exponent,", indent=False)
    R.equation("I′_{f,c} = I_{f,c}^{k(c)} ,", 2)
    R.para("which is the item exponent of the paper's attenuation model [4] applied to the item itself: "
           "k > 1 makes the item denser, and white stays white. The exponents k(c) are fitted per class and "
           "channel on a grid from 1 to 4 by minimising the 1-D Wasserstein distance between the item "
           "pixels of 120 composites and of 200 real *training-split* instances (Fig. 3, Table III). "
           "Scissors keep k = 1: real scissors are bimodal (bright handles, dark blades), which one exponent "
           "cannot reproduce. Set B+ is the multiplicative composite of the calibrated items; B against B+ "
           "isolates the calibration.", indent=False)
    R.figure(ASSETS / "10_final/calibration_fit.png",
             "Wasserstein distance between composite and real training item pixels against the item "
             "exponent, per class and channel. Dotted lines mark the chosen exponents.")
    R.table("Item exponents and distance to real training items",
            ["class", "k (R / G / B)", "distance before → after (R / G / B)"],
            [["knife", "3.5 / 2.5 / 2.0", "46.9→5.9 / 38.9→11.1 / 24.9→13.2"],
             ["wrench", "3.25 / 2.5 / 3.0", "31.9→11.5 / 42.5→10.5 / 39.2→18.2"],
             ["scissors", "1 / 1 / 1", "13.0 / 16.3 / 15.3 (unchanged)"]],
            [0.6, 0.95, 1.95], size=7.5, note="Distances in grey levels.")
    R.h2("RWSC-Fusion reimplementation (C) and ablation (D)")
    R.para("We implemented the network from the paper (0.67 M parameters). A shared encoder (Conv → "
           "EA-Dense → Conv) is applied to the item image I_f and the bag I_b; the EA-Dense block weights "
           "its input by w = sigmoid(mean_{c}|AvgPool_{3×3}(F) − F|). The RWSC module combines the two "
           "feature maps, splits them by masked average pooling over the item mask M into mean and "
           "deviation maps, predicts scale and shift maps (γ_fb, β_fb) from them, does the same for the bag "
           "alone outside the mask (γ_b, β_b), and modulates the normalised bag features:")
    R.equation("γ = Mγ_{fb} + (1 − M)γ_{b},   β = Mβ_{fb} + (1 − M)β_{b},", 3)
    R.equation("F_out = γ ⊙ Norm(F_b) + β .", 4)
    R.para("One decoder reconstructs both inputs and a second produces the fused image I_fb. The ablation D "
           "replaces the RWSC module by a 1×1 convolution, LeakyReLU and a 3×3 convolution on the "
           "concatenated features (0.41 M parameters); everything else is identical. Details the paper "
           "leaves open (channel widths, instance instead of batch normalisation, fixed exponents w1 = w2 = "
           "1) are documented in the code. Both networks train on 96,000 random 256×256 (item, bag, mask) "
           "triplets for 12,000 iterations at batch 8 (Adam, 10^{−4}, cosine decay; about 50 and 40 min "
           "on one RTX 5070). At inference the network output is blended back with the dilated, blurred "
           "item mask, so pixels away from the item are the original bag.", indent=False)
    R.h2("Fusion losses: first version (v2) and final version (v3)")
    R.para("The paper's loss is L_LL + L_CSD + L_recon. The luminance term compares local means μ of "
           "item, bag and fused image,")
    R.equation("L_LL = 1 − [log l(I_f, I_fb) + log l(I_b, I_fb)],", 5)
    R.equation("l(x, y) = (2μ_{x}μ_{y} + ε) / (μ_{x}^{4} + μ_{y}^{2} + ε),", 6)
    R.para("and has its optimum at the multiplicative rule μ_{fb} = μ_{f}μ_{b}. L_CSD is one minus a correlation "
           "coefficient between saturation ratios of fused image and inputs, and L_recon is the L1 error "
           "of the reconstructions. With equal weights our network recoloured the images, so the midterm "
           "model (v2) used", indent=False)
    R.equation("L_{v2} = 30·L_LL^{7×7} + L_CSD + L_recon .", 7)
    R.para("The final model (v3) is trained on calibrated items with", indent=False)
    R.equation("L_{v3} = 30·L_LL^{1,3,7} + L_{sat} + L_recon + 10·L_{grad} + 10·L_bg .", 8)
    R.para("L_LL is averaged over local-mean windows of 1, 3 and 7 px, so single pixels are constrained. "
           "L_{sat} = |(1 − S_fb) − (1 − S_f)(1 − S_b)| is a pointwise saturation term on the item mask "
           "dilated by 7 px; it replaces the correlation form. L_{grad} is the L1 distance between the "
           "gradients of log I_fb and of log(I_{f}I_{b}) on the same region, which is exactly zero at the "
           "composite. L_bg is the L1 distance to the bag more than 3 px outside the item. The "
           "architecture is unchanged. Section V-A explains why each term was needed.", indent=False)
    R.h2("Controls and optional variants")
    R.para("Besides D, we trained: **E**, the v3 model without edge attention (the second ablation the "
           "brief lists); **C3-g1**, a second instance of the v3 RWSC generator with another generator seed, "
           "to measure generator-to-generator variation; and **F**, set B+ with the bag's fine-scale layer "
           "(bag minus its Gaussian blur, σ = 1) added under the item, because lab items are smoother than "
           "real ones. An adversarial style term (a patch discriminator on item regions) was tried twice "
           "and dropped (Section V-E).")
    R.h2("Image gates for the generators")
    R.para("To keep test data out of design decisions, generator settings were chosen with seven gates "
           "computed on training-split images only, with thresholds fixed before any new detector result: "
           "G1 high-frequency energy inside the item at most 1.3× the real value; G2 share of item pixels "
           "with V > 200 at most the calibrated composite's plus 0.05; G3 mean saturation and value within "
           "15 grey levels of the calibrated composite and no further from real than set B; G4 raw network "
           "output within 3 grey levels (MAE) of the bag outside the item; G5 per-channel mean ratio to "
           "the composite within 0.93–1.07; G6 a visual check of sample grids; G7 FID at most the "
           "composite's plus 1.5.")
    R.h2("Detector, seeds and reading rule")
    R.para("All conditions train YOLO26s (COCO-pretrained, Ultralytics 8.4.175) at 640 px for 50 epochs, "
           "batch 16, without early stopping; the checkpoint with the best validation mAP@0.5:0.95 is "
           "evaluated once per test set. Hue augmentation is off because hue encodes material, and random "
           "JPEG compression (quality 60–95, p = 0.5) is applied to all training images so that the JPEG "
           "origin of the lab items cannot become a shortcut. A trains on the 11,650 real images; every "
           "other condition adds its 3,000 synthetic images. These settings are those of the midterm.")
    R.para("Each condition is trained with seeds 0, 1 and 2 (24 runs for eight conditions; 77 min for A "
           "and 96–105 min otherwise). We report mean ± sample standard deviation and read differences "
           "with one rule: **a difference between two conditions is called supported only if their "
           "three-seed ranges do not overlap; otherwise it is inconclusive.** Two identical conditions "
           "satisfy this by chance with probability 2·(3!·3!)/6! = 10%, so single supported cells are weak "
           "evidence. After every job an automatic check (logs, image counts, validation mAP within "
           "0.87–0.90, wrench AP at least 0.90, seeds within 0.04 of seed 0) stops the queue on failure.")

    # ---- V. Results
    R.h1("Experiments and Results")
    R.h2("Why the first RWSC-Fusion lost, and the fix")
    R.para("The midterm RWSC-Fusion (C v2) filled items with a dot pattern and made them too bright and "
           "saturated; the ablation (D v2) drew coloured outlines (Figs. 4, 5). On knives, high-frequency "
           "energy inside the item was 19.4 (real 12.3), 45% of pixels had V > 200 (real 13%) and mean "
           "saturation was 188 (real 162). The causes are in (7): L_LL^{7×7} constrains only local means, so "
           "any texture with the right mean is free; the correlation in L_CSD is invariant to scale, so "
           "raising saturation costs nothing; and no term ties the output to the bag. The pattern appears "
           "only after about 2,000 iterations, which is why the 1,500-iteration tests behind the midterm "
           "choice of λ_LL could not show it.")
    R.figure(FIGS / "artifact_zoom.jpg",
             "Close-up of one inserted knife. The first-version networks produce a dot pattern (C v2) and a "
             "coloured outline (D v2); the final networks (C3, D3) do not.")
    R.para("We confirmed this by retraining: ten loss variants, 6,000 iterations each, on calibrated items "
           "(Table IV). Pixel-level luminance windows remove the extra texture, the log-gradient term "
           "restores the brightness, and only the pointwise saturation term removes the saturation excess; "
           "both correlation forms leave it at about +15 grey levels. A fp32 run rules out mixed precision "
           "as a cause. We also found that ε = 10^{−4} in (6) biases dark item pixels bright; with the "
           "other terms on, it no longer shows, and ε was kept. The configuration (8) was selected on the "
           "gates alone; no test image or detector result was used.")
    R.table("Fusion-loss tests (6,000 iterations, calibrated items)",
            ["added to the v2 losses", "out MAE", "ΔS / ΔV knife", "ΔS / ΔV scissors"],
            [["nothing (v2)", "7.3", "+33 / +15", "+47 / +22"],
             ["nothing, fp32", "7.7", "+34 / +14", "+49 / +21"],
             ["windows 1, 3, 7", "5.5", "+24 / +10", "+32 / +12"],
             ["+ log-gradient", "5.8", "+14 / +4", "+13 / −2"],
             ["+ masked correlation L_CSD", "5.2", "+15 / +5", "+12 / −1"],
             ["+ pointwise L_{sat}, λ_bg = 1", "4.7", "+3 / +1", "+3 / −2"],
             ["**pointwise, λ_bg = 10 (v3)**", "**3.3**", "**+2 / +2**", "**+4 / −2**"]],
            [1.45, 0.5, 0.75, 0.8], size=7.5,
            note="out MAE: raw output against the bag more than 3 px outside the item. ΔS / ΔV: item "
                 "saturation / value minus the calibrated composite (grey levels).")
    R.wide_figure(FIGS / "then_vs_now_grid.jpg",
                  "The same item, bag and placement in the midterm sets (B, C v2, D v2) and the final sets "
                  "(B+, C3, D3). The first-version networks dot or outline the item and over-saturate it; "
                  "the final networks reproduce the calibrated composite without artefacts.", width=6.6)

    R.h2("Synthesis quality")
    R.para("Table V gives the measures the brief asks for (Fig. 6, Table VI). FID and KID [8], [9] are computed on 3,000 item "
           "crops per set against 3,000 real training crops; a second, disjoint real set gives the "
           "reference 13.93. The corrected RWSC-Fusion changes the bag by 2.0 grey levels (37.2 dB, SSIM "
           "[11] 0.988) against 6.1 (28.5 dB, 0.828) at the midterm; the paper reports 1.938 and 39.08 dB "
           "for its model [4]. The edge-preservation measure Q^{AB/F} [10], with item and bag as sources, "
           "rises from 0.739 to 0.778. The RWSC module preserves the bag better than concatenation with "
           "both loss versions. C3 differs from its target B+ by 5.0 grey levels inside the item and 1.1 "
           "in a 6-px ring around it. All synthetic sets remain about 9 FID points from real images and "
           "within 0.35 of each other: the remaining distance comes mostly from the objects, not their "
           "rendering. The final items are smoother than real ones (high-frequency energy 5 against 12).")
    R.table("Synthesis quality of the midterm and final sets",
            ["measure", "B", "B+", "C v2", "D v2", "C3", "D3"],
            [["knife S (real 162)", "121", "172", "188", "173", "175", "175"],
             ["knife V (real 119)", "141", "108", "174", "158", "110", "109"],
             ["knife V>200 (real .13)", ".20", ".06", ".45", ".30", ".05", ".04"],
             ["knife HF (real 12.3)", "6.9", "4.8", "19.4", "7.5", "5.1", "4.9"],
             ["wrench V (real 58)", "96", "48", "124", "115", "49", "47"],
             ["FID ↓", "22.69", "23.00", "23.60", "24.69", "22.97", "23.04"],
             ["KID ×10^{3} ↓", "3.84", "4.46", "4.72", "6.35", "4.46", "4.52"],
             ["Q^{AB/F} ↑", ".803", ".775", ".739", ".757", ".778", ".776"],
             ["bag MAE ↓", "0", "0", "6.11", "12.18", "2.02", "3.01"],
             ["bag PSNR (dB) ↑", "∞", "∞", "28.5", "21.3", "37.2", "34.3"],
             ["bag SSIM ↑", "1", "1", ".828", ".754", ".988", ".976"],
             ["gates met (of 7)", "–", "–", "2", "2", "6†", "5†"]],
            [1.2, 0.36, 0.36, 0.4, 0.4, 0.4, 0.4], size=7,
            note="S, V: mean HSV saturation / value of item pixels; HF: high-frequency energy inside the item "
                 "(120 pairings per class, 200 real training instances). Bag measures: raw network output "
                 "against the bag more than 8 px from the item (300 pairings). Real-vs-real FID 13.93. "
                 "B and B+ are scored against different item sources for Q^{AB/F}. †G3's second condition "
                 "fails for wrench and scissors, also for the calibrated composite itself; D3 also misses "
                 "G4 by 0.15.")
    R.wide_figure(FIGS / "quality_then_vs_now.png",
                  "RWSC-Fusion at the midterm (C v2) and in the final version (C3): texture, brightness and "
                  "saturation of inserted knives against real PIDray training knives, and the change to the bag "
                  "outside the item against the value the paper reports for its model.", width=6.4)
    R.table("Image gates per generator (training-split images only)",
            ["gate", "C v2", "D v2", "C3", "D3"],
            [["G1 high-frequency energy", "fail", "pass", "pass", "pass"],
             ["G2 bright share", "fail", "fail", "pass", "pass"],
             ["G3 near the composite", "fail", "fail", "pass", "pass"],
             ["G3 not further from real than B", "fail", "fail", "knife only", "knife only"],
             ["G4 bag MAE ≤ 3", "6.24", "12.17", "2.17", "3.15"],
             ["G5 channel ratios", "pass", "pass", "pass", "pass"],
             ["G6 visual check", "dots", "outlines", "pass", "pass"],
             ["G7 FID ≤ B+ + 1.5", "23.60", "24.69", "22.97", "23.04"]],
            [1.5, 0.45, 0.5, 0.55, 0.55], size=7.5,
            note="Thresholds were fixed before any new detector result and not relaxed. G1 fails for knife and "
                 "wrench in C v2. G4 on 48 random triplets, more than 3 px outside the item; B+ has FID 23.00.")
    R.para("**By class, overlap, scale and location.** We binned the 3,000 samples by class, by terciles "
           "of overlap density under the item and of item size, and by the inner or outer half of the bag. "
           "Q^{AB/F} falls with overlap density for every method (C3: 0.812 in the lowest tercile, 0.742 "
           "in the highest) because dense contents hide the item's edges; size and location change it by "
           "at most 0.014. The v2 dot pattern is present in every bin (high-frequency energy 14.2–17.0), "
           "so it was a property of the model, and v3 stays within 0.5 of B+ in every bin (Fig. 7).")
    R.figure(ASSETS / "10_final/fusion_metrics_by_bin.png",
             "Edge preservation Q^{AB/F} (top) and high-frequency energy inside the item (bottom) per bin: "
             "class, overlap-density tercile, item-size tercile, inner or outer half of the bag. Bars per "
             "bin: B, B+, C v2, D v2, C3, D3.")

    R.h2("Downstream detection")
    R.wide_table("Detection on the real test sets: mAP@0.5:0.95, mean ± standard deviation over seeds 0–2",
                 ["condition", "val", "test_easy", "test_hard", "test_hidden", "knife easy", "knife hard",
                  "knife hidden"],
                 detection_rows(), [2.15] + [0.72] * 7, size=7.5,
                 bold_cells={(4, 2), (4, 3), (2, 4), (2, 5), (4, 6), (2, 7)},
                 note="Bold: best mean among the five main conditions. All sets use the same 3,000 pairings and "
                      "labels. C v2 and D v2 are the midterm runs (seed 0). The controls are not part of the main "
                      "comparison.")
    R.para("Table VII and Fig. 8 give the main result. **Synthetic data helps.** Every synthetic condition "
           "is above A on test_easy (+0.047 to +0.066) and test_hard (+0.014 to +0.023) with "
           "non-overlapping seed ranges, in all classes combined and for knives on test_easy. **Nothing is "
           "conclusive on test_hidden**: the seed spread of A alone (0.598–0.630) covers every condition's "
           "mean. **The corrected learned fusion ties the simple composite.** No cell of B against C3 is "
           "supported (Table VIII), and the overall means differ by 0.002 / 0.002 / 0.009. C3 is 0.038 / "
           "0.018 / 0.019 above the midterm C v2. Part of B's midterm lead was also seed luck: the midterm "
           "run, seed 0, is B's best seed on test_easy (range 0.753–0.778).")
    R.wide_figure(FIGS / "then_vs_now_detection_all.png",
                  "Overall mAP@0.5:0.95 at the midterm (hatched: one seed, first-version generators) and in "
                  "the final comparison (solid: mean of seeds 0–2; whisker: seed range; dots: seeds). B+ "
                  "is new. The midterm runs of A and B are seed 0 of the final comparison.", width=6.9)
    R.table("Reading rule per pair: supported cells out of 12",
            ["pair (what it isolates)", "supported", "direction"],
            [["A vs B", "7", "B higher"], ["A vs B+", "6", "B+ higher"], ["A vs C3", "7", "C3 higher"],
             ["A vs D3", "6", "D3 higher"], ["B vs B+ (calibration)", "2", "B higher"],
             ["B vs C3", "0", "–"], ["B+ vs C3 (network)", "3‡", "C3 higher"],
             ["C3 vs D3 (RWSC module)", "3‡", "C3 higher"], ["B+ vs C3-g1", "1", "C3-g1 higher"],
             ["D3 vs C3-g1", "0", "–"], ["C3 vs C3-g1 (same method)", "1", "C3 higher"]],
            [1.75, 0.65, 1.1], size=7.5,
            note="12 cells = 3 test sets × (all, knife, wrench, scissors). No cell on test_hidden is supported "
                 "for any pair of main conditions. ‡Not claimed: the second generator instance does not "
                 "reproduce it (Section V-E).")
    R.table("Overall mAP@0.5, precision and recall, mean over seeds (easy / hard / hidden)",
            ["cond.", "mAP@0.5", "precision", "recall"],
            [["A", "0.816/0.876/0.737", "0.780/0.903/0.835", "0.783/0.819/0.698"],
             ["B", "0.886/0.896/0.749", "0.852/0.929/0.873", "0.845/0.840/0.701"],
             ["B+", "0.873/0.891/0.736", "0.842/0.924/0.876", "0.834/0.835/0.697"],
             ["C3", "0.887/0.896/0.746", "0.861/0.921/0.860", "0.850/0.842/0.711"],
             ["D3", "0.864/0.886/0.736", "0.838/0.922/0.879", "0.832/0.833/0.687"]],
            [0.4, 1.03, 1.03, 1.04], size=7.5)
    R.para("**Per class.** The gain is carried by knives: on test_easy, knife mAP@0.5:0.95 rises from "
           "0.308 ± 0.029 (A) to 0.490 ± 0.029 (B) and 0.489 ± 0.021 (C3), against 0.384 for C v2. Knife "
           "recall rises from 0.387 to 0.578 (B) and 0.590 (C3); overall precision and recall rise with every "
           "synthetic set on test_easy (Table IX). Wrench stays at 0.91–0.95 in every "
           "condition and scissors gain 0.01–0.02 on test_easy and test_hard (Table X). Counting the best prediction "
           "per real knife (IoU ≥ 0.5, score ≥ 0.25; Table XI), detected knives on test_easy rise from 440 "
           "of 928 (A) to 652 (B) and 608 (C3), and knives called scissors fall from 112 to 48 and 39. As "
           "at the midterm, the reason is a design gap: the test sets contain many long, thin kitchen "
           "blades that the training split mostly lacks, and our lab knives supply them. The midterm drop "
           "of scissors on test_hidden is within seed variation (A 0.564 ± 0.022, B 0.579, C3 0.571).")
    R.table("Wrench and scissors: mean mAP@0.5:0.95 over seeds (easy / hard / hidden)",
            ["cond.", "wrench", "scissors"], per_class_rows(), [0.5, 1.5, 1.5], size=7.5)
    R.table("Real test_easy knives (928): detected / called scissors / missed",
            ["A", "B", "B+", "C v2", "C3", "D3"],
            [["440/112/375", "652/48/228", "596/44/288", "508/40/380", "608/39/281", "570/52/306"]],
            [0.58] * 6, size=7, left_cols=0,
            note="Seed-0 runs. On test_hard (829 knives) the detected counts are 521 / 565 / 551 / 515 / 544 / "
                 "541, on test_hidden (502) 168 / 189 / 190 / 178 / 196 / 182.")

    R.h2("Controls")
    R.para("**Calibration (B vs B+).** B+ is not above B in any cell, and for knives on test_easy it is "
           "lower (0.443 against 0.490, ranges 0.414–0.458 and 0.463–0.521). The calibration does what it "
           "was fitted to do: calibrated knives match real *training* knives in value (108 against 119; B "
           "141). A look at the test images, made only after every generator decision was final, suggests "
           "why the detector does not benefit: PIDray's splits are rendered differently (Fig. 9). Real "
           "knives have mean value 119 in the training split, 182 in test_easy, 133 in test_hard and 83 in "
           "test_hidden. Calibrating to the training split, as the no-leakage rule requires, moved the lab "
           "knives away from test_easy. This fits the numbers but is not a controlled test.")
    R.figure(FIGS / "knife_value_by_split.png",
             "Mean HSV value of real PIDray knife pixels per split (up to 200 instances each), with the lab "
             "knives in the composites before (B) and after (B+) calibration. Reporting only; nothing was "
             "tuned on the test sets.", width=2.9)
    R.para("**Generator instance (C3 vs C3-g1).** With the first generator, C3 was above B+ and above D3 on "
           "test_easy in three cells each, which the rule calls supported. We therefore trained the same "
           "generator again with another seed. The two instances have the same image statistics (FID 22.97 "
           "and 22.97, bag MAE 2.02 and 2.31), yet the second gives 0.757 ± 0.004 on test_easy: below "
           "every seed of the first, and not distinguishable from B+ (11 of 12 cells inconclusive) or D3 "
           "(12 of 12). The first instance's lead is within generator-to-generator variation, which "
           "detector seeds do not capture, and we do not claim it. Neither the network (B+ vs C3) nor the "
           "RWSC module (C3 vs D3) is shown to improve detection (Fig. 10).")
    R.figure(ASSETS / "10_final/seeds_mAP50-95_optional_all.png",
             "B+, C3 and D3 next to the controls: the second instance of the RWSC generator (C3-g1), the "
             "model without edge attention (E) and the composite with a noise layer (F). Mean over seeds "
             "0–2, seed range and single seeds.")
    R.para("**Edge attention, noise, adversarial term.** Removing edge attention (E) changes neither the "
           "images (bag MAE 1.97, FID 22.96) nor the detector. The noise layer (F) gives the best FID of "
           "all sets (22.02) and item texture closer to real (knife high-frequency energy 8.1), but no "
           "supported detector gain and the widest seed spread (0.745–0.783 on test_easy). An adversarial "
           "style term improved FID slightly (22.61 and 22.88) but failed the gates at both weights tried "
           "(items 9–14% too bright with recoloured handles; then a green ratio of 1.075), so it was "
           "dropped without a detector run.")

    # ---- VI. Discussion
    R.h1("Discussion")
    R.para("**Answer to the midterm question.** A correctly trained RWSC-Fusion does close the gap to "
           "multiplicative TIP: the midterm deficit came from a defect of our losses, not from learned "
           "fusion as such. It does not go beyond the composite. This is expected from the method: with "
           "fixed exponents the optimum of the luminance loss *is* the multiplicative rule, so the network "
           "is trained toward the calibrated composite and reproduces it to about 5 grey levels.")
    R.para("**What helps is the shapes.** The gain concentrates in the one class with a train/test design "
           "gap and is the same for every blending method that is free of artefacts. At this scale the "
           "synthetic images help mainly by adding object shapes, not by making familiar shapes more "
           "realistic. Our claims cover these 44 items, views of few physical objects.")
    R.para("**Style adaptation needs the target style.** Matching the item statistics of the training "
           "split did not help and cost knife accuracy on test_easy, because the test sets are rendered "
           "differently from the training split and from each other. “The PIDray style” is not a single "
           "target, and the leakage rule forbids fitting to the test sets.")
    R.para("**Image measures find defects; they do not rank methods.** High-frequency energy, bright share "
           "and saturation exposed the v2 pattern, and fixing it moved detection by 0.02–0.04. But B+, C3 "
           "and D3, and the two instances of the RWSC generator, are indistinguishable by item statistics, "
           "FID and Q^{AB/F}, while their detectors differ by 0.01–0.02; the set with the best FID (F) is "
           "not the best for detection. Validation mAP (0.889–0.892 for all synthetic conditions) does not "
           "show the test-set differences either.")
    R.para("**Variation.** Detector seeds move the overall mAP@0.5:0.95 of one condition by up to 0.025 "
           "on test_easy and 0.032 on test_hidden; two generator instances differ by 0.012 in the mean. "
           "Differences of 0.01–0.02 between synthetic sets are therefore not resolved by this study.")

    # ---- VII. Requirements
    R.h1("Status Against the Project Requirements")
    R.table("Brief requirements: midterm and final status",
            ["requirement (brief)", "midterm", "final"],
            [["RWSC-Fusion, baseline, ablation", "one ablation", "done; three ablations / controls"],
             ["Realism: FID/KID, PSNR, qualitative", "no reference", "done, real-vs-real reference"],
             ["Realism: SSIM, edge-based metrics", "planned", "done (SSIM, Q^{AB/F}, edge intensity)"],
             ["Analysis by class, location, scale, overlap", "class only", "done"],
             ["Detector: real vs real + synthetic; AP, P, R", "one seed", "done, three seeds"],
             ["Split at scan/bag level, no leakage", "kept", "kept; gates on train split only"],
             ["Checkpoints, samples, commands", "partly", "done (Section VIII)"]],
            [1.7, 0.7, 1.1], size=7.5, left_cols=3)

    # ---- VIII. Reproducibility
    R.h1("Reproducibility")
    R.para("Settings are in configs/*.yaml, seeds are fixed, environment.yml pins the software, and the "
           "pairing file and the item exponents are version-controlled. Every result has a script and a "
           "command in one ordered list (docs/summaries/11_reproduce.md), each run keeps its configuration, "
           "versions and logs, and scripts/check_run.py repeats the per-job checks. Fifteen notebooks "
           "explain the code in pipeline order. PIDray, checkpoints and generated images are not in the "
           "repository: github.com/Damjan-Veljanoski/Style-Adaptive-X-ray-Threat-Image-Synthesis.")

    # ---- IX. Limitations
    R.h1("Limitations and Deviations")
    R.bullets([
        "**Data.** Bags and all real images come from PIDray instead of lab baggage scans, as the "
        "instructor approved. Lab scans are JPEG only; we have few physical items (8 wrench items from 5 "
        "scans), and the final items are smoother than real ones.",
        "**Reimplementation.** RWSC-Fusion is rebuilt from the paper without official code. Our losses now "
        "deviate from it in four terms and in λ_LL = 30, and the item exponents are applied to the item "
        "image instead of being estimated inside the loss. This is a test of our reimplementation, not of "
        "the authors' model.",
        "**Statistics.** Three seeds per condition and a rule with a 10% chance rate. Generator variation "
        "was measured for RWSC only (two instances); the concat generator and the rendered sets of B and B+ "
        "exist once.",
        "**Gates.** The v3 generators miss G3's second condition for wrench and scissors (the calibrated "
        "composite misses it too), and D3 misses G4 by 0.15. Scissors could not be calibrated.",
        "**Synthesis.** Each image holds one clean item, never occluded or concealed on purpose, which "
        "does not model test_hidden. The 1.5× zoom limit makes synthetic scissors smaller than real ones.",
    ])

    # ---- X. Conclusion
    R.h1("Conclusion")
    R.para("Inserting 44 lab-scanned items into PIDray bags improves a YOLO26s detector on two of the three "
           "real PIDray test sets in every one of three seeds, mainly for knives, whose test designs the "
           "training split lacks. Compared with the midterm, the learned fusion went from the weakest "
           "synthetic set to a tie with the simple composite once the defect in our losses was removed, "
           "and its images now preserve the bag almost as well as the paper reports. Beyond that, the "
           "controls are negative: colour calibration, the RWSC module, edge attention and a noise layer "
           "do not measurably improve detection, and one apparent gain disappeared when the generator was "
           "trained again. For this task, the simple physics-based composite remains the method to beat, "
           "and more item variety and harder, occluded insertions are the more promising next steps.")

    # ---- references
    R.h1("References")
    refs = [
        "T. W. Rogers, N. Jaccard, E. D. Protonotarios, J. Ollier, E. J. Morton, and L. D. Griffin, “Threat "
        "Image Projection (TIP) into X-ray images of cargo containers for training humans and machines,” in "
        "Proc. IEEE Int. Carnahan Conf. Security Technology (ICCST), 2016.",
        "D. Mery and A. K. Katsaggelos, “A logarithmic X-ray imaging model for baggage inspection: Simulation "
        "and object detection,” in Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition Workshops, 2017.",
        "N. Bhowmik, Q. Wang, Y. F. A. Gaus, M. Szarek, and T. P. Breckon, “The good, the bad and the ugly: "
        "Evaluating convolutional neural networks for prohibited item detection using real and synthetically "
        "composited X-ray imagery,” arXiv:1909.11508, 2019.",
        "L. Duan, M. Wu, L. Mao, J. Yin, J. Xiong, and X. Li, “RWSC-Fusion: Region-wise style-controlled fusion "
        "network for the prohibited X-ray security image synthesis,” in Proc. IEEE/CVF Conf. Computer Vision "
        "and Pattern Recognition (CVPR), 2023, pp. 22398–22407.",
        "B. Ma, T. Jia, H. Wang, and D. Chen, “Meta-TIP: An unsupervised end-to-end fusion network for "
        "multi-dataset style-adaptive threat image projection,” IEEE Trans. Image Process., vol. 34, "
        "pp. 8317–8331, 2025.",
        "B. Wang, L. Zhang, L. Wen, X. Liu, and Y. Wu, “Towards real-world prohibited item detection: A "
        "large-scale X-ray benchmark,” in Proc. IEEE/CVF Int. Conf. Computer Vision (ICCV), 2021.",
        "L. Zhang, L. Jiang, R. Ji, and H. Fan, “PIDray: A large-scale X-ray benchmark for real-world "
        "prohibited item detection,” Int. J. Comput. Vis., 2023.",
        "M. Heusel, H. Ramsauer, T. Unterthiner, B. Nessler, and S. Hochreiter, “GANs trained by a two "
        "time-scale update rule converge to a local Nash equilibrium,” in Proc. NeurIPS, 2017.",
        "M. Bińkowski, D. J. Sutherland, M. Arbel, and A. Gretton, “Demystifying MMD GANs,” in Proc. ICLR, 2018.",
        "C. S. Xydeas and V. Petrović, “Objective image fusion performance measure,” Electron. Lett., vol. 36, "
        "no. 4, pp. 308–309, 2000.",
        "Z. Wang, A. C. Bovik, H. R. Sheikh, and E. P. Simoncelli, “Image quality assessment: From error "
        "visibility to structural similarity,” IEEE Trans. Image Process., vol. 13, no. 4, pp. 600–612, 2004.",
    ]
    for i, r in enumerate(refs, 1):
        p = fmt(d.add_paragraph(), after=1)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        font(p.add_run(f"[{i}]\t{r}"), 8)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))
    return R


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--pdf", action="store_true", help="also export a PDF with Microsoft Word")
    args = ap.parse_args()
    build().save(args.out)
    print(f"wrote {args.out}")
    if args.pdf:
        print(f"wrote {export_pdf(args.out.resolve())}")


if __name__ == "__main__":
    main()
