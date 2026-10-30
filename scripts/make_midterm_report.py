"""Build the midterm progress report as an IEEE-style two-column Word document.

    python scripts/make_midterm_report.py            # -> docs/report/midterm_report.docx

Text is written here; every number comes from the measured runs as logged in docs/progress.md and
report_assets/09_tables/ (pairing file v2, seed 0). Figures are read from report_assets/ (regenerate
with scripts/make_report_assets.py). Layout follows the IEEE conference template: US Letter, Times
New Roman 10 pt, two columns of 3.5 in. Authors and affiliation are set in AUTHORS / AFFILIATION.
To export a PDF on Windows, open the .docx in Word and save as PDF (or see the --pdf option).
"""
from __future__ import annotations

import argparse
import io
import re
from pathlib import Path

import cv2
import numpy as np
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "report_assets"
OUT = ROOT / "docs" / "report" / "midterm_report.docx"

FONT = "Times New Roman"
COL_W = 3.5    # inches, one IEEE column
PAGE_W = 7.25  # inches, text width

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

AUTHORS = [("Mohammad Mohammad", "100069919"),
           ("Osama Hussein", "100069874"),
           ("Damjan Veljanoski", "100070132")]
AFFILIATION = ["College of Computing and Mathematical Sciences", "Khalifa University", "Abu Dhabi, UAE"]


# ----------------------------------------------------------------------------- low-level helpers

def set_cols(section, n: int, space_in: float = 0.25) -> None:
    sect_pr = section._sectPr
    for old in sect_pr.findall(qn("w:cols")):
        sect_pr.remove(old)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), str(int(space_in * 1440)))
    sect_pr.append(cols)


def set_geometry(section) -> None:
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin, section.bottom_margin = Inches(0.75), Inches(1.0)
    section.left_margin = section.right_margin = Inches(0.625)


def font(run, size=None, bold=None, italic=None, smallcaps=None) -> None:
    run.font.name = FONT
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if smallcaps is not None:
        run.font.small_caps = smallcaps


def fmt(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, indent=None, keep=False):
    pf = p.paragraph_format
    p.alignment = align
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing = 1.0
    if indent is not None:
        pf.first_line_indent = Inches(indent)
    if keep:
        pf.keep_with_next = True
    return p


# Symbols written as X_sub in the text are typeset with a subscript.
SUBSCRIPTED = re.compile(r"(?<![\w/])(I|L|λ|μ|F)_(fb|f|b|LL|CSD|recon|bg|x|y)(?![a-z])|(?<![\w/{])w([12])\b")


def rich(p, text: str, size: float = 10, bold: bool | None = None, italic: bool | None = None) -> None:
    """Add text with **bold**, *italic*, _{subscript} and ^{superscript} spans."""
    text = SUBSCRIPTED.sub(lambda m: f"{m[1]}_{{{m[2]}}}" if m[1] else f"w_{{{m[3]}}}", text)
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]+\}|\^\{[^}]+\})", text):
        if not tok:
            continue
        if tok.startswith("**"):
            font(p.add_run(tok[2:-2]), size, bold=True, italic=italic)
        elif tok.startswith("*"):
            font(p.add_run(tok[1:-1]), size, bold=bold, italic=True)
        elif tok[0] in "_^":
            r = p.add_run(tok[2:-1])
            font(r, size, bold=bold, italic=italic)
            r.font.subscript, r.font.superscript = tok[0] == "_", tok[0] == "^"
        else:
            font(p.add_run(tok), size, bold=bold, italic=italic)


def cell_borders(cell, **edges) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge, sz in edges.items():
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single" if sz else "nil")
        if sz:
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:color"), "000000")
        borders.append(el)


def cell_margins(table, lr_twips: int = 50) -> None:
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for edge, v in (("left", lr_twips), ("right", lr_twips), ("top", 0), ("bottom", 0)):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(v))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tbl_pr.append(mar)


# ----------------------------------------------------------------------------- report builder

class Report:
    def __init__(self) -> None:
        self.doc = Document()
        st = self.doc.styles["Normal"]
        st.font.name, st.font.size = FONT, Pt(10)
        st.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
        set_geometry(self.doc.sections[0])
        set_cols(self.doc.sections[0], 1)
        self.sec = 0
        self.sub = 0
        self.fig = 0
        self.tab = 0

    # layout
    def columns(self, n: int) -> None:
        s = self.doc.add_section(WD_SECTION.CONTINUOUS)
        set_geometry(s)
        set_cols(s, n)

    # text
    def para(self, text: str, indent: bool = True, size: float = 10, after: float = 0) -> None:
        p = fmt(self.doc.add_paragraph(), indent=0.2 if indent else 0, after=after)
        rich(p, text, size)

    def bullets(self, items: list[str], size: float = 10) -> None:
        for i, t in enumerate(items, 1):
            p = fmt(self.doc.add_paragraph())
            p.paragraph_format.left_indent = Inches(0.2)
            p.paragraph_format.first_line_indent = Inches(-0.15)
            rich(p, f"{i}) {t}", size)

    def h1(self, title: str) -> None:
        p = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4, keep=True)
        font(p.add_run(f"{ROMAN[self.sec]}. {title}"), 10, smallcaps=True)
        self.sec += 1
        self.sub = 0

    def h2(self, title: str) -> None:
        p = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.LEFT, before=4, after=2, keep=True)
        font(p.add_run(f"{chr(65 + self.sub)}. {title}"), 10, italic=True)
        self.sub += 1

    def equation(self, text: str, number: int) -> None:
        p = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.LEFT, before=3, after=3)
        width = Inches(COL_W)
        p.paragraph_format.tab_stops.add_tab_stop(int(width / 2), WD_TAB_ALIGNMENT.CENTER)
        p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
        font(p.add_run("\t"), 10)
        rich(p, text, 10, italic=True)
        font(p.add_run(f"\t({number})"), 10)

    # floats
    def figure(self, image, caption: str, width: float = COL_W) -> int:
        self.fig += 1
        p = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=4, keep=True)
        p.add_run().add_picture(str(image) if isinstance(image, Path) else image, width=Inches(width))
        c = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.JUSTIFY, before=2, after=6)
        font(c.add_run(f"Fig. {self.fig}. "), 8)
        rich(c, caption, 8)
        return self.fig

    def wide_figure(self, image, caption: str) -> int:
        self.columns(1)
        n = self.figure(image, caption, PAGE_W)
        self.columns(2)
        return n

    def table(self, caption: str, header: list[str], rows: list[list[str]], widths: list[float],
              bold_cells: set[tuple[int, int]] = frozenset(), note: str | None = None, size: float = 8,
              left_cols: int = 1) -> int:
        self.tab += 1
        cap = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, before=6, after=0, keep=True)
        font(cap.add_run(f"TABLE {ROMAN[self.tab - 1]}"), 8)
        cap2 = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, after=3, keep=True)
        font(cap2.add_run(caption), 8, smallcaps=True)
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        cell_margins(t)
        for r, values in enumerate([header] + rows):
            # keep the table in one piece: rows never split, each row stays with the next
            tr_pr = t.rows[r]._tr.get_or_add_trPr()
            tr_pr.append(OxmlElement("w:cantSplit"))
            for c, v in enumerate(values):
                cell = t.cell(r, c)
                cell.width = Inches(widths[c])
                p = fmt(cell.paragraphs[0],
                        WD_ALIGN_PARAGRAPH.LEFT if c < left_cols else WD_ALIGN_PARAGRAPH.CENTER,
                        keep=r < len(rows))
                rich(p, v, size, bold=(r, c) in bold_cells or None)
                edges = {}
                if r == 0:
                    edges.update(top=8, bottom=4)
                if r == len(rows):
                    edges.update(bottom=8)
                if edges:
                    cell_borders(cell, **edges)
        if note:
            n = fmt(self.doc.add_paragraph(), WD_ALIGN_PARAGRAPH.JUSTIFY, before=2, after=6)
            rich(n, note, 7)
        else:
            fmt(self.doc.add_paragraph(), after=4)
        return self.tab

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(path)


# ----------------------------------------------------------------------------- figures built here

def rwsc_samples_figure() -> io.BytesIO:
    """Rows: bag, multiplicative TIP, RWSC output with the paper's loss weights, output with lambda_LL = 30.

    The two training-sample grids (report_assets/05_rwsc_training/samples/) show the same six held-out
    triplets in rows item / bag / multiplicative / network output, 256 px per row.
    """
    v1 = cv2.imread(str(ASSETS / "05_rwsc_training/samples/rwsc_v1_paper_weights_iter012000.jpg"))
    c = cv2.imread(str(ASSETS / "05_rwsc_training/samples/C_rwsc_lambda30_iter012000.jpg"))
    row = lambda img, i: img[256 * i:256 * (i + 1)]
    grid = np.vstack([row(c, 1), row(c, 2), row(v1, 3), row(c, 3)])
    ok, buf = cv2.imencode(".jpg", grid, [cv2.IMWRITE_JPEG_QUALITY, 92])
    assert ok
    return io.BytesIO(buf.tobytes())


# ----------------------------------------------------------------------------- content

def build() -> Report:
    R = Report()
    d = R.doc

    # ---- title block (one column)
    p = fmt(d.add_paragraph(), WD_ALIGN_PARAGRAPH.CENTER, after=6)
    font(p.add_run("Style-Adaptive X-ray Threat Image Synthesis:\nMidterm Progress Report"), 22)
    # IEEE author block: one borderless column per author (name, ID, affiliation).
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
    font(p.add_run("COSC 635 Deep Learning System Design, Fall 2026, Project 3"), 10, italic=True)

    R.columns(2)

    # ---- abstract
    p = fmt(d.add_paragraph(), after=4)
    font(p.add_run("Abstract"), 9, bold=True, italic=True)
    font(p.add_run("—Detectors for prohibited items in X-ray baggage images need many annotated images of "
                   "bags that contain threats, which are rare and costly to collect. Threat Image Projection "
                   "(TIP) inserts separately scanned threat items into ordinary baggage scans and yields "
                   "labels by construction. We scanned isolated knives, wrenches and scissors on a laboratory "
                   "scanner, hand-annotated 44 items, and insert them into PIDray baggage images with (i) "
                   "physics-based multiplicative TIP and (ii) our reimplementation of RWSC-Fusion, a learned "
                   "fusion network with region-wise style control, plus (iii) an ablation that replaces the "
                   "style-control module by feature concatenation. All three methods share one pairing file, "
                   "so they differ only in how the item is blended. A YOLO26s detector trained on real PIDray "
                   "images reaches 0.713 / 0.752 / 0.598 mAP@0.5:0.95 on the real easy / hard / hidden test "
                   "sets, with knives by far the weakest class. Adding 3,000 multiplicative composites raises "
                   "this to 0.778 / 0.780 / 0.616, mostly through knives (+0.183 on test_easy). Our RWSC-Fusion "
                   "composites help less (0.731 / 0.760 / 0.599), and the concatenation ablation lies in "
                   "between (0.752 / 0.776 / 0.611), although the style-control module does improve the "
                   "image-quality measures. All results are from a single training seed; repeated seeds, "
                   "RWSC-Fusion improvements and a per-condition synthesis analysis are planned for the "
                   "final report."), 9, bold=True)
    p = fmt(d.add_paragraph(), after=6)
    font(p.add_run("Index Terms"), 9, bold=True, italic=True)
    font(p.add_run("—X-ray security imaging, threat image projection, image fusion, synthetic data, "
                   "prohibited item detection."), 9, bold=True)

    # ---- I. Introduction
    R.h1("Introduction")
    R.para("Automatic prohibited-item detection in X-ray baggage images is a standard object-detection task "
           "with an unusual data problem: images of bags that contain threats are rare in operation, and "
           "collecting and annotating them is slow. Threat Image Projection (TIP) addresses this by "
           "superimposing isolated threat scans onto benign baggage scans, so that the class and bounding box "
           "of every inserted item are known without manual labelling [1]–[3].")
    R.para("Doing this realistically is harder than for natural images. X-ray images are transmissive: "
           "overlapping objects attenuate the beam multiplicatively instead of occluding each other. Scanners "
           "render dual-energy measurements as pseudo-colour, in which hue encodes material (orange organic, "
           "blue metal, green mixed) and brightness and saturation encode thickness and density. Different "
           "scanners render the same object differently. A naively pasted item therefore looks wrong, and a "
           "detector trained on such images may learn shortcuts that do not transfer to real bags. "
           "Style-adaptive fusion networks such as RWSC-Fusion [4] and Meta-TIP [5] learn to blend the item "
           "into the target bag's appearance.")
    R.para("The project brief asks us to reproduce one of these methods, compare it with a simple compositing "
           "baseline, ablate its main fusion component, evaluate the realism of the synthetic images, and, "
           "most importantly, test whether they improve a prohibited-item detector on independent *real* test "
           "images. This report describes the work up to the midterm. At this point the full pipeline runs end "
           "to end and all four planned detector experiments have been trained and evaluated once:")
    R.bullets([
        "A laboratory source library of 44 hand-annotated threat items (19 knives, 17 scissors, 8 wrenches).",
        "A reproducible synthesis pipeline with a single pairing file shared by all methods, so that the "
        "methods differ only in the blending step, and labels are generated automatically.",
        "A reimplementation of RWSC-Fusion from the paper (no official code exists), including a fix for a "
        "colour failure we found with the paper's loss weights, and a concatenation ablation.",
        "A controlled detector study (A: real only; B: + multiplicative TIP; C: + RWSC-Fusion; D: + ablation) "
        "with identical detector settings, evaluated on the three official PIDray test sets.",
    ])

    R.wide_figure(ASSETS / "01_pipeline/pipeline_diagram.png",
                  "Pipeline. Lab items and PIDray training bags are combined according to one shared pairing "
                  "file; methods B, C and D differ only in the blending step. The detector is trained with "
                  "identical settings in all conditions and evaluated on the real PIDray test sets.")

    # ---- II. Related work
    R.h1("Related Work")
    R.para("**Physics-based TIP.** Rogers *et al.* [1] project threats into cargo X-ray images using the "
           "approximately multiplicative nature of transmission; Mery and Katsaggelos [2] use the equivalent "
           "additive form in the logarithmic domain. Bhowmik *et al.* [3] composite threats into baggage images "
           "for detector training and compare real and synthetic training data. These methods are simple and "
           "physically grounded but were designed mainly for grey-scale images and do not adapt the item to the "
           "style of a different scanner.")
    R.para("**Learned X-ray fusion.** RWSC-Fusion [4] is an unsupervised colour X-ray fusion network. A shared "
           "encoder with edge-attention (EA) blocks extracts features of the item and the bag; a region-wise "
           "style-controlled (RWSC) module predicts pixel-wise scale and shift parameters, separately for the "
           "overlap region and the rest of the bag, and modulates the normalised bag features. It is trained "
           "without ground truth by a luminance loss in logarithmic form (LL), which encodes the multiplicative "
           "TIP rule, and a correlation loss of saturation differences (CSD). Meta-TIP [5] additionally "
           "extracts clean items from cluttered source scans and uses material-aware style modulation across "
           "datasets. We chose RWSC-Fusion because our source items are already clean isolated scans, so "
           "Meta-TIP's main additional component is not needed.")
    R.para("**Datasets.** PIDray [6], [7] contains 47,677 annotated images of 12 prohibited-item classes in its "
           "original release, with official easy, hard and hidden test sets; the hidden set contains "
           "deliberately concealed items. We use it for all real training and test data.")

    # ---- III. Data
    R.h1("Data")
    R.h2("Laboratory source items")
    R.para("We acquired 52 scans of isolated items on the laboratory scanner. The scanner exports only "
           "1440×960 JPEG images at about quality 75 and its settings cannot be changed, so no raw dual-energy "
           "data are available. Items were scanned inside a thin empty bag. Three scans are unusable (empty "
           "bag, stripe artefact, blank) and some contain pliers (out of scope) or overlapping items, which "
           "are not clean sources. The team drew polygon masks by hand in X-AnyLabeling for 37 scans, giving "
           "44 items: 19 knives, 17 scissors and 8 wrenches (Fig. 2). Hand-drawn masks replaced an earlier "
           "automatic colour-threshold mask, which had a 1–2 px halo and broken finger loops (IoU 0.913 with "
           "the hand-drawn mask on scan 6). Each JPEG is decoded once and all derived files are PNG.")
    R.figure(ASSETS / "02_data/lab_items_all_44.jpg",
             "All 44 hand-annotated laboratory items used for synthesis (white-background cutouts). "
             "Several scans show the same physical item in different poses.")
    R.h2("PIDray splits")
    R.para("We use the original PIDray release; the expanded release with benign-only images could not be "
           "downloaded. Classes are reduced to knife (0), wrench (1) and scissors (2); objects of the other "
           "nine classes remain in the images as unlabelled bag contents. Validation is a fixed random 10% of "
           "the official training split and is used only for checkpoint selection. The official test sets "
           "are used only for final evaluation and never for tuning (Table I). Synthesis backgrounds are "
           "training-split images that contain none of our classes and are not already in the real training "
           "set (14,861 candidates), so no validation or test image enters synthesis.")
    R.table("PIDray images and instances used (3 classes)",
            ["split", "images", "with targets", "knife", "wrench", "scissors"],
            [["train", "11,650", "9,320", "2,984", "3,893", "3,950"],
             ["val", "2,946", "1,011", "306", "457", "402"],
             ["test_easy", "9,482", "2,625", "928", "714", "983"],
             ["test_hard", "3,733", "1,994", "829", "872", "1,222"],
             ["test_hidden", "5,005", "1,505", "502", "501", "503"]],
            [0.75, 0.55, 0.65, 0.5, 0.5, 0.55],
            note="Training uses all train images with a target class plus negatives equal to 25% of that number.")
    R.h2("Scanner-style gap")
    R.para("Our scanner renders items much brighter and paler than PIDray's. On item pixels, lab knives have "
           "mean HSV value 214 and saturation 77, against 118 and 162 for real PIDray knives; lab scissors 224 "
           "and 45 against 165 and 126 (Table IV). This gap is the reason a style-adaptive method is of "
           "interest at all.")

    # ---- IV. Method
    R.h1("Method")
    R.h2("Synthesis protocol")
    R.para("Each method produces 3,000 images, 1,000 per class, with one inserted item per image, all from the "
           "same pairing file (Fig. 1). Items are cycled evenly within each class. Each sample uses a distinct "
           "background bag. The item receives a random rotation (0–360°) and horizontal flip, and its long side "
           "is drawn from the size distribution of real PIDray training boxes of the same class (medians 177, "
           "188 and 168 px for knife, wrench and scissors), with the zoom factor limited to 0.4–1.5×. The item "
           "is placed so that at least 90% of it lies on the bag region, found by thresholding a median-filtered "
           "background. The YOLO box is computed from the transformed mask. All random choices are stored in "
           "the pairing file data/synth/pairings.csv (seed 0).")
    R.h2("Baseline: multiplicative TIP (experiment B)")
    R.para("By the Beer–Lambert law, the transmitted intensity through two stacked objects is the product of "
           "their individual transmissions, so with intensities normalised to [0, 1]")
    R.equation("I_fb(x) = I_f(x) · I_b(x),", 1)
    R.para("applied per colour channel inside a mask feathered by about 1 px. White item pixels (full "
           "transmission) leave the bag unchanged, so the unannotated finger loops of scissors and the rings of "
           "wrenches need no special handling. For figures we also render plain alpha pasting, which ignores "
           "transmission.", indent=False)
    R.h2("RWSC-Fusion reimplementation (experiment C)")
    R.para("No official code or weights exist, so we implemented the network from the paper's text and figures "
           "(0.67 M parameters). A shared encoder (Conv → EA-Dense → Conv) is applied to the item image I_f and "
           "the bag I_b. The RWSC module concatenates the two feature maps, computes mean maps by masked average "
           "pooling and deviation maps, and predicts scale γ and shift β for the item region from the fused "
           "features and for the remaining region from the bag features; the output is γ·Norm(F_b)+β. A shared "
           "decoder reconstructs both inputs and a second decoder produces the fused image I_fb. The loss is")
    R.equation("L = λ_LL · L_LL + L_CSD + L_recon,", 2)
    R.para("where L_LL = 1 − [log l(I_f, I_fb, w1) + log l(I_b, I_fb, w2)] with l(x, y, w) = (2·μ_x·μ_y + ε) / "
           "(μ_x^{4w} + μ_y^{2} + ε) over local means, whose optimum μ_fb = μ_f^{w1}·μ_b^{w2} reproduces (1) for "
           "w1 = w2 = 1; L_CSD correlates saturation differences between the fused image and each input; and "
           "L_recon is the L1 reconstruction loss. Details the paper leaves open were filled in and are "
           "documented in the code: 64 feature channels, LeakyReLU, instance normalisation in the RWSC module, "
           "and fixed w1 = w2 = 1 instead of the paper's per-channel estimates.", indent=False)
    R.para("The network is trained unsupervised on 96,000 random 256×256 crops of (item, bag, mask) triplets: "
           "12,000 iterations at batch 8, Adam with learning rate 10^{−4} and cosine decay, bf16 autocast, "
           "50.5 min on one RTX 5070 (12 GB). Because it has no down-sampling, inference runs at native "
           "resolution on a crop around the item, and the result is pasted back; pixels more than a few pixels "
           "outside the item keep the original bag. With the paper's equal loss weights (λ_LL = 1) the network "
           "recoloured the images (Section V-A); the model used for experiment C has λ_LL = 30.")
    R.h2("Ablation (experiment D)")
    R.para("To measure the contribution of region-wise style control, the RWSC module is replaced by plain "
           "feature concatenation followed by a convolution (0.41 M parameters). Everything else, including "
           "λ_LL = 30, training data and budget, is identical to C.")
    R.h2("Detector and experiment design")
    R.para("All four experiments train YOLO26s (COCO-pretrained, Ultralytics 8.4.175) at 640 px for 50 epochs, "
           "batch 16, seed 0, without early stopping; the checkpoint with the best validation mAP@0.5:0.95 is "
           "evaluated. Colour augmentation is reduced for X-ray images (no hue shift, saturation jitter 0.3) "
           "because hue encodes material. Random JPEG compression (quality 60–95, p = 0.5) is applied to all "
           "training images, so that the JPEG origin of the lab items cannot become a shortcut. Experiment A "
           "trains on the 11,650 real images; B, C and D add the 3,000 synthetic images of their method. "
           "Only the training images change between experiments.")

    # ---- V. Results
    R.h1("Experiments and Results")
    R.h2("RWSC-Fusion training and the loss-weight fix")
    R.para("Trained with the paper's equal weights, our network changed the hue of both bag and item: blue "
           "metal turned red or orange and blades turned green (Fig. 3, third row). On 48 held-out triplets the "
           "mean absolute change to the bag outside the item was 18.8 grey levels and the blue channel inside "
           "the item was 0.77× that of the multiplicative composite. The cause is in the losses: L_CSD uses "
           "saturation and correlation coefficients, both blind to hue, and with fixed exponents L_LL barely "
           "separates correct from channel-swapped colours (1.089 vs 1.178), while L_CSD strongly prefers the "
           "network's output (0.14) to the physically correct composite (0.43). We compared five loss variants "
           "in 1,500-iteration runs (Table II) and chose λ_LL = 30, which removes the hue swaps. After full "
           "training, the change outside the item fell to 6.2 grey levels (background PSNR 28.5 dB vs 17.6 dB) "
           "and the channel ratios to 0.97 / 1.05 / 0.96.")
    R.figure(rwsc_samples_figure(),
             "RWSC-Fusion outputs on six held-out triplets after 12,000 iterations. Rows: bag; multiplicative "
             "TIP; network trained with the paper's equal loss weights (hue of bag and item changed); network "
             "with λ_LL = 30 (used for experiment C).")
    R.table("Loss-weight variants (48 held-out triplets)",
            ["variant", "out MAE", "in MAE", "R / G / B ratio"],
            [["paper weights, 12k it", "18.8", "39.5", "1.12 / 1.21 / 0.77"],
             ["λ_bg = 1", "11.4", "48.7", "1.11 / 1.51 / 0.47"],
             ["λ_LL = 10", "12.3", "30.9", "0.96 / 1.22 / 0.91"],
             ["λ_LL = 10, λ_bg = 1", "9.0", "28.9", "0.92 / 1.22 / 0.88"],
             ["λ_LL = 30", "11.7", "19.2", "0.95 / 1.11 / 0.95"],
             ["λ_LL = 30, 12k it (C)", "6.2", "31.2", "0.97 / 1.05 / 0.96"],
             ["concat, λ_LL = 30 (D)", "12.2", "23.9", "0.97 / 1.05 / 0.98"]],
            [1.35, 0.5, 0.5, 1.1],
            note="out MAE: mean absolute change to the bag outside the item; in MAE: difference to multiplicative "
                 "TIP inside the item (grey levels). Ratio: per-channel mean inside the item relative to "
                 "multiplicative TIP. λ_bg adds an L1 loss to the bag outside the item (not in the paper). "
                 "Unless marked, runs are 1,500 iterations.")

    R.wide_figure(ASSETS / "03_synthesis_before_after/before_after_overview_zoom.jpg",
                  "The same item, bag and placement for every method (zoomed to the item). Alpha pasting ignores "
                  "transmission; multiplicative TIP (B) darkens overlap regions physically; RWSC-Fusion (C) and the "
                  "concatenation ablation (D) produce more saturated items with speckle texture.")

    R.h2("Synthesis quality")
    R.para("Table III compares the synthetic sets with real PIDray items. FID and KID [8], [9] are computed on "
           "square item crops with 25% context, against 3,000 real PIDray training crops (1,000 per class), "
           "with Inception-v3 features. Multiplicative TIP is closest to the real distribution (FID 22.7), "
           "RWSC-Fusion next (23.6) and the ablation last (24.7). The RWSC module clearly helps preserve the "
           "bag: its raw output differs from the bag by 6.1 grey levels (28.5 dB) away from the item, against "
           "12.2 (21.3 dB) for concatenation. Table IV shows why both networks still score worse than the "
           "physical rule: they over-saturate and brighten the items (knife saturation 187 for RWSC and 171 "
           "for concat, against 162 real and 117 multiplicative). Fig. 4 shows the speckled item texture.")
    R.table("Synthesis quality of the three methods",
            ["measure", "B mult.", "C RWSC", "D concat"],
            [["FID ↓", "22.69", "23.60", "24.69"],
             ["KID ×10³ ↓", "3.84±0.55", "4.72±0.58", "6.35±0.70"],
             ["bg MAE ↓", "0 (bag)", "6.11", "12.18"],
             ["bg PSNR (dB) ↑", "∞", "28.5", "21.3"]],
            [1.1, 0.75, 0.75, 0.75],
            bold_cells={(1, 1), (2, 1), (3, 2), (4, 2)},
            note="bg: network output vs. original bag, pixels more than 8 px from the item (300 pairings). "
                 "Multiplicative TIP leaves these pixels unchanged by construction. No real-vs-real FID "
                 "reference has been measured yet.")
    R.table("Mean HSV saturation / value of item pixels",
            ["class", "lab", "real", "B mult.", "C RWSC", "D concat"],
            [["knife", "77/214", "162/118", "117/143", "187/176", "171/160"],
             ["wrench", "123/141", "113/55", "141/96", "208/124", "206/115"],
             ["scissors", "45/224", "126/165", "111/162", "165/188", "149/172"]],
            [0.6, 0.55, 0.55, 0.55, 0.55, 0.6])

    R.wide_figure(ASSETS / "07_results/per_class_mAP50-95_A-D.png",
                  "Per-class mAP@0.5:0.95 on the real test sets. Almost all of the gain from synthetic data comes "
                  "from knives; wrench is near its ceiling, and scissors on test_hidden drop slightly for all "
                  "three synthetic sets.")

    R.h2("Downstream detection")
    R.para("Table V gives the main result. All three synthetic sets improve overall mAP@0.5:0.95 on test_easy "
           "and test_hard, and the ranking B > D > C holds on all three test sets. Multiplicative TIP gives the "
           "largest gains (+0.065 / +0.028 / +0.018), the ablation D smaller ones (+0.040 / +0.023 / +0.013) "
           "and RWSC-Fusion the smallest (+0.018 / +0.007 / +0.001). Precision rises for all methods on every "
           "test set (Table VI); recall rises for B and D but falls for C on test_hard and test_hidden.")
    R.table("Detection on the real test sets (mAP@0.5:0.95)",
            ["exp.", "val", "easy", "hard", "hidden", "knife easy"],
            [["A real only", "0.879", "0.713", "0.752", "0.598", "0.339"],
             ["B + mult. TIP", "0.894", "0.778", "0.780", "0.616", "0.521"],
             ["C + RWSC", "0.891", "0.731", "0.760", "0.599", "0.384"],
             ["D + concat", "0.891", "0.752", "0.776", "0.611", "0.421"]],
            [0.95, 0.45, 0.45, 0.45, 0.5, 0.6],
            bold_cells={(2, 1), (2, 2), (2, 3), (2, 4), (2, 5)})
    R.table("Overall mAP@0.5, precision and recall (easy / hard / hidden)",
            ["exp.", "mAP@0.5", "precision", "recall"],
            [["A", "0.827/0.877/0.727", "0.799/0.896/0.808", "0.784/0.829/0.693"],
             ["B", "0.898/0.901/0.743", "0.863/0.935/0.870", "0.854/0.846/0.699"],
             ["C", "0.839/0.876/0.721", "0.813/0.929/0.871", "0.810/0.817/0.662"],
             ["D", "0.864/0.895/0.750", "0.831/0.939/0.881", "0.820/0.832/0.704"]],
            [0.35, 1.05, 1.05, 1.05], size=7.5)

    R.para("**Per class.** Almost all of the gain is in knives (Fig. 5). Wrench is already near 0.94 in A and "
           "barely changes. Scissors gain slightly on test_easy and test_hard but fall slightly below A on "
           "test_hidden for all three methods (B −0.006, C −0.031, D −0.016).")
    R.para("**The knife gap.** In the real-only model, knife mAP@0.5:0.95 is 0.88 on validation but only "
           "0.34 / 0.54 / 0.29 on the test sets. Box sizes are similar in train and test, but the designs "
           "differ: training knives are mostly cleavers, folding and utility knives, while the test sets contain "
           "many long, thin kitchen blades (Fig. 6), which the detector often calls scissors. Our lab knives are "
           "mostly long kitchen blades. Counting the best prediction per real test knife (IoU ≥ 0.5, score ≥ "
           "0.25), knives on test_easy detected as knife rise from 440 of 928 (A) to 652 (B), and those called "
           "scissors fall from 112 to 48 (Table VII). C and D recover fewer (508 and 548).")
    R.figure(ASSETS / "08_qualitative_detections/knife_crops_train_vs_test.jpg",
             "Random knife boxes from PIDray train and the three test sets. Test knives include many long, thin "
             "blades that are rare in training.")
    R.table("Real test knives: detected / called scissors / missed",
            ["exp.", "easy (928)", "hard (829)", "hidden (502)"],
            [["A", "440 / 112 / 375", "521 / 60 / 248", "168 / 55 / 279"],
             ["B", "652 / 48 / 228", "565 / 50 / 214", "189 / 49 / 264"],
             ["C", "508 / 40 / 380", "515 / 38 / 276", "178 / 57 / 267"],
             ["D", "548 / 77 / 302", "544 / 47 / 238", "181 / 47 / 274"]],
            [0.35, 1.05, 1.05, 1.05], size=7.5,
            bold_cells={(2, 1), (2, 2), (2, 3)},
            note="Best prediction per real knife with IoU ≥ 0.5 and score ≥ 0.25. The few knives predicted as "
                 "wrench (at most one per run) are not shown.")

    R.h2("Run-to-run variation")
    R.para("Each detector was trained once. A first round of B–D used a pairing file with a small item-size "
           "error for flipped items, since fixed; between the two rounds the overall and knife numbers moved "
           "by −0.011 to +0.032 and the per-class test numbers by up to ±0.03, in both directions. We therefore "
           "treat differences below about 0.02, including all C-versus-D differences, as unresolved. The "
           "ranking B > D > C held on test_easy and test_hard in both rounds.")

    # ---- VI. Discussion
    R.h1("Discussion")
    R.para("**Synthetic data helps where real data lacks shapes.** The gain concentrates in the one class with "
           "a train/test design gap, and our lab knives supply exactly the missing long-blade shapes. This "
           "suggests that, at this scale, the synthetic images help mainly by adding object shapes rather than "
           "by making familiar shapes more realistic. It also means the result depends on our particular items, "
           "which come from only a few physical knives.")
    R.para("**Why the simple baseline wins.** Multiplication is the correct image-formation rule for stacked "
           "objects, has no learned parameters and leaves the bag untouched. Both fusion networks over-saturate "
           "and texture the items, so the detector sees items that are further from real ones. This is a test "
           "of *our reimplementation* trained on 44 items for about 50 minutes, not of the authors' model, "
           "which was trained on far more data; the loss-weight change we needed also suggests that the paper's "
           "per-channel weight estimation, which we have not reproduced, matters.")
    R.para("**The ablation separates image quality from usefulness.** The RWSC module improves every image "
           "measure (bag preservation, FID, KID) over concatenation, but not detection. Its benefit is in the "
           "bag, whereas the detector learns from the item, where RWSC is the more saturated of the two. With "
           "one seed the safe statement is that the module does not improve detection here, not that it hurts.")

    # ---- VII. Status against the brief
    R.h1("Status Against the Project Requirements")
    R.table("Brief requirements and midterm status",
            ["requirement (brief)", "status"],
            [["Lab scans of isolated threat items", "done: 52 scans, 44 items"],
             ["Benign bags / real data", "PIDray (approved deviation)"],
             ["Split at scan/bag level, no leakage", "done: official test sets untouched"],
             ["Implement RWSC-Fusion or Meta-TIP", "done: RWSC-Fusion, from paper"],
             ["Simple compositing baseline", "done: multiplicative TIP, alpha"],
             ["Ablation of fusion component", "done: concat (D); EA ablation planned"],
             ["Second synthesis strategy / variant", "done: alpha, multiplicative, λ variants"],
             ["Analysis by class, location, scale, overlap", "class done; others planned"],
             ["Realism: FID/KID, PSNR", "done (FID/KID, background PSNR)"],
             ["Realism: SSIM, edge-based fusion metrics", "planned"],
             ["Detector: real vs real + synthetic", "done: A–D, single seed"],
             ["AP/mAP, precision, recall on real test", "done, per class"],
             ["Checkpoints, samples, generation commands", "done; release with final"]],
            [1.85, 1.6], size=7.5, left_cols=2)

    # ---- VIII. Limitations
    R.h1("Limitations and Deviations")
    R.bullets([
        "**Data route.** Benign bags and all real images come from PIDray instead of lab baggage scans; the "
        "instructor approved this. Lab scans are JPEG only, and we have few physical items, especially wrenches "
        "(8 items from 5 scans).",
        "**Reimplementation.** RWSC-Fusion is rebuilt from the paper with a much smaller data and compute "
        "budget, fixed loss exponents, and λ_LL = 30 instead of the paper's equal weights.",
        "**Statistics.** One seed per detector; differences below about 0.02 are not conclusive.",
        "**Evaluation.** The original PIDray release has no benign-only images, so false alarms on clean bags "
        "are not measured separately. The validation split is random by image and is optimistic (knife 0.88 "
        "vs at most 0.59 on test), so it is used only for checkpoint selection.",
        "**Synthesis.** The 1.5× zoom limit makes synthetic scissors smaller than real ones (median long side "
        "150 vs 168 px), a possible cause of the test_hidden scissors drop. Inserted items are never hidden "
        "or occluded on purpose, unlike the hidden test set.",
    ])

    # ---- IX. Plan
    R.h1("Plan to the Final Report")
    R.para("The final deliverables are due on 25 November 2026. In order of priority:", indent=False)
    R.bullets([
        "**Repeated seeds** (at least three) for A–D, to put error bars on every comparison.",
        "**Improve RWSC-Fusion:** per-channel loss exponents as in the paper, a fix for the saturation "
        "overshoot and speckle, and possibly longer training; an edge-attention ablation.",
        "**Synthesis analysis** by class, location, scale and overlap. The metadata file already records "
        "box, scale and overlap density for every sample; detector recall on real test items will be binned "
        "the same way.",
        "**Realism measures:** SSIM and edge-based fusion metrics, and a real-vs-real FID reference to give "
        "the FID values a scale.",
        "**Synthesis protocol:** raise the zoom limit and investigate the test_hidden scissors drop.",
        "**Deliverables:** the 8-page IEEE report, final presentation, demonstration video, and a clean "
        "reproduction run from the documented commands.",
    ])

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
    ]
    for i, r in enumerate(refs, 1):
        p = fmt(d.add_paragraph(), after=1)
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        font(p.add_run(f"[{i}]\t{r}"), 8)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))
    return R


def export_pdf(docx: Path) -> Path:
    """Save a PDF next to the .docx with Microsoft Word (Windows only)."""
    import subprocess
    pdf = docx.with_suffix(".pdf")
    ps = (f"$w = New-Object -ComObject Word.Application; $w.Visible = $false; "
          f"$d = $w.Documents.Open('{docx}'); $d.SaveAs([ref]'{pdf}', [ref]17); $d.Close(); $w.Quit()")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    return pdf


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
