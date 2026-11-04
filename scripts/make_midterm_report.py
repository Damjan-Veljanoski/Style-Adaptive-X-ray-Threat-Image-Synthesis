"""Build the midterm progress report as an IEEE-style two-column Word document.

    python scripts/make_midterm_report.py            # -> docs/report/midterm_report.docx

Text is written here; every number comes from the measured runs as logged in docs/progress.md and
report_assets/09_tables/ (pairing file v2, seed 0). Figures are read from report_assets/ (regenerate
with scripts/make_report_assets.py). Layout follows the IEEE conference template: US Letter, Times
New Roman 10 pt, two columns of 3.5 in. Authors and affiliation are set in AUTHORS / AFFILIATION.
To export a PDF, use the --pdf option (Microsoft Word on Windows or macOS), or open the .docx in Word
and save as PDF.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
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

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]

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
SUBSCRIPTED = re.compile(r"(?<![\w/])(I|L|λ|μ|F|S|D|γ|β)_(fb|f|b|LL|CSD|recon|bg|out|x|y)(?![a-z])"
                         r"|(?<![\w/{])w([12])\b")


def rich(p, text: str, size: float = 10, bold: bool | None = None, italic: bool | None = None) -> None:
    """Add text with **bold**, *italic*, _{subscript} and ^{superscript} spans."""
    text = SUBSCRIPTED.sub(lambda m: f"{m[1]}_{{{m[2]}}}" if m[1] else f"w_{{{m[3]}}}", text)
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]+\}|\^\{[^}]+\})", text):
        if not tok:
            continue
        if tok.startswith("**"):
            rich(p, tok[2:-2], size, bold=True, italic=italic)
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

    def wide_figure(self, image, caption: str, width: float = PAGE_W) -> int:
        self.columns(1)
        n = self.figure(image, caption, width)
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

    def wide_table(self, *args, **kwargs) -> int:
        self.columns(1)
        n = self.table(*args, **kwargs)
        self.columns(2)
        return n

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(path)


# ----------------------------------------------------------------------------- figures built here

def rwsc_samples_figure() -> io.BytesIO:
    """Rows: bag, multiplicative TIP, RWSC output with the paper's loss weights, output with lambda_LL = 30.

    The two training-sample grids (report_assets/05_rwsc_training/samples/) show six triplets of the last
    training batch in rows item / bag / multiplicative / network output, 256 px per row. Both runs use the
    same dataset seed, so the triplets are the same in both.
    """
    v1 = cv2.imread(str(ASSETS / "05_rwsc_training/samples/rwsc_v1_paper_weights_iter012000.jpg"))
    c = cv2.imread(str(ASSETS / "05_rwsc_training/samples/C_rwsc_lambda30_iter012000.jpg"))
    row = lambda img, i: img[256 * i:256 * (i + 1)]
    grid = np.vstack([row(c, 1), row(c, 2), row(v1, 3), row(c, 3)])
    ok, buf = cv2.imencode(".jpg", grid, [cv2.IMWRITE_JPEG_QUALITY, 92])
    assert ok
    return io.BytesIO(buf.tobytes())


def loss_curves_figure() -> io.BytesIO:
    """The L_LL and L_CSD panels of the training-loss figure, without its title and the L_recon panel."""
    img = cv2.imread(str(ASSETS / "05_rwsc_training/fusion_training_losses.png"))
    ok, buf = cv2.imencode(".png", img[85:, :1845])
    assert ok
    return io.BytesIO(buf.tobytes())


def qualitative_figure() -> io.BytesIO:
    """Column header, two knives fixed by B, one knife missed by all four detectors (A-D side by side).

    The source panels (report_assets/08_qualitative_detections/) have a header strip and four image rows."""
    header_h = 44
    fixed = cv2.imread(str(ASSETS / "08_qualitative_detections/knife_fixed_by_B_1.jpg"))
    missed = cv2.imread(str(ASSETS / "08_qualitative_detections/knife_missed_by_all_A-D_1.jpg"))
    row = lambda img, i: img[header_h + (img.shape[0] - header_h) * i // 4:
                             header_h + (img.shape[0] - header_h) * (i + 1) // 4]
    grid = np.vstack([fixed[:header_h], row(fixed, 0), row(fixed, 2), row(missed, 0)])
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
                   "image-quality measures. All results are from a single training seed, so differences "
                   "below about 0.02 are not conclusive; repeated seeds, RWSC-Fusion improvements and a "
                   "per-condition synthesis analysis are planned for the final report."), 9, bold=True)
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
           "images. At this point the full pipeline runs end to end, and all four planned detector experiments "
           "(A: real only; B: + multiplicative TIP; C: + RWSC-Fusion; D: + ablation) have been trained once and "
           "evaluated on the three official PIDray test sets.")

    R.wide_figure(ASSETS / "01_pipeline/pipeline_diagram.png",
                  "Pipeline. Lab items and PIDray training bags are combined according to one shared pairing "
                  "file; methods B, C and D differ only in the blending step. The detector is trained with "
                  "identical settings in all conditions and evaluated on the real PIDray test sets.", width=5.0)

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
           "TIP rule, and a correlation loss of saturation differences (CSD). The authors train on 12,000 "
           "groups composed from 12,000 bag images and 60 items of 15 categories at 256×256, and report an mAP "
           "gain of more than 3% with YOLOv4 when synthetic items are added to a reduced real training set. "
           "Meta-TIP [5] additionally extracts clean items from cluttered source scans and uses material-aware "
           "style modulation across datasets. We chose RWSC-Fusion because our source items are already clean "
           "isolated scans, so Meta-TIP's main additional component is not needed.")
    R.para("**Datasets.** PIDray [6], [7] contains 47,677 annotated images of 12 prohibited-item classes in its "
           "original release (29,457 training and 18,220 test images), collected on three inspection machines, "
           "with official easy, hard and hidden test sets; the hidden set contains deliberately concealed "
           "items. The journal version adds 76,809 benign images. We use the original release for all real "
           "training and test data.")

    # ---- III. Data
    R.h1("Data")
    R.h2("Laboratory source items")
    R.para("We acquired 52 scans of isolated items on the laboratory scanner. The scanner exports only "
           "1440×960 JPEG images at about quality 75 with 4:2:0 chroma subsampling, and its settings cannot be "
           "changed, so no raw dual-energy data are available. Items were scanned inside a thin empty bag, "
           "whose fabric is faintly visible and whose zipper pulls look dense and blue, like threats. Three "
           "scans are unusable (scan 8 empty bag, 23 stripe artefact, 25 blank). Pliers (scans 57, 58; out of "
           "scope) and overlapping items (scans 42, 56), whose masks would contain another item's attenuation, "
           "are not used as sources.")
    R.para("Of the 46 scans that remained usable, the team drew polygon masks by hand in X-AnyLabeling for 37, "
           "giving 44 items: 19 knives from 19 scans, 17 scissors from 13 scans and 8 wrenches from 5 scans "
           "(Fig. 2). The other nine scans, three edge-on knives (scans 10–12) and six wrench scans, were not "
           "labelled and are not used. The items are views of few physical objects, about 3–4 knives and 3 "
           "pairs of scissors, so different scans often show one object in a new pose. Hand-drawn masks "
           "replaced an earlier automatic colour-threshold mask, which had a 1–2 px halo and broken finger "
           "loops (IoU 0.913 with the hand-drawn mask on scan 6). Finger loops and "
           "wrench rings were not cut out of the masks; automatic hole removal also removed the pale plastic "
           "of the scissors and was rejected. Each JPEG is decoded once, all derived files are PNG, and no "
           "deblocking or denoising is applied.")
    R.figure(ASSETS / "02_data/lab_items_all_44.jpg",
             "All 44 hand-annotated laboratory items used for synthesis (white-background cutouts). "
             "Several scans show the same physical item in different poses.", width=3.0)
    R.h2("PIDray splits")
    R.para("We use the original PIDray release; the expanded release with benign-only images could not be "
           "downloaded. Classes are reduced to knife (0), wrench (1) and scissors (2); objects of the other "
           "nine classes remain in the images as unlabelled bag contents. PIDray has no bag or session "
           "identifiers, so validation is a fixed random 10% of the official training split (seed 0) and is "
           "used only for checkpoint selection. The official test sets are used in full, only for final "
           "evaluation and never for tuning (Table I). Synthesis backgrounds are drawn from the 17,191 "
           "non-validation training-split images that contain none of our classes. Removing the 2,330 already "
           "used as real negatives leaves 14,861 candidates, of which 3,000 are used, so no validation or test "
           "image enters synthesis or generator training.")
    R.table("PIDray images and instances used (3 classes)",
            ["split", "images", "with targets", "knife", "wrench", "scissors"],
            [["train", "11,650", "9,320", "2,984", "3,893", "3,950"],
             ["val", "2,946", "1,011", "306", "457", "402"],
             ["test_easy", "9,482", "2,625", "928", "714", "983"],
             ["test_hard", "3,733", "1,994", "829", "872", "1,222"],
             ["test_hidden", "5,005", "1,505", "502", "501", "503"]],
            [0.75, 0.55, 0.65, 0.5, 0.5, 0.55],
            note="Training uses all 9,320 train images with a target class plus 2,330 negatives (25% of that "
                 "number). The test sets keep their 6,857 / 1,739 / 3,500 images (easy / hard / hidden) with none "
                 "of our classes, so false alarms on them lower precision.")
    R.h2("Scanner-style gap")
    R.para("Our scanner renders items much brighter and paler than PIDray's. On item pixels, lab knives have "
           "mean HSV value 214 and saturation 77, against 118 and 162 for real PIDray knives; lab scissors 224 "
           "and 45 against 165 and 126 (Table VI). Real items also contain many near-black pixels that the "
           "lab items lack. This gap is the reason a style-adaptive method is of interest at all; "
           "multiplicative TIP closes only part of it.")

    # ---- IV. Method
    R.h1("Method")
    R.h2("Synthesis protocol")
    R.para("Each method produces 3,000 images, 1,000 per class, with one inserted item per image, all from the "
           "same pairing file (Fig. 1). Items are cycled evenly within each class, so each knife item is used "
           "about 53 times, each scissors item about 59 times and each wrench item about 125 times. Each sample "
           "uses a distinct background bag. The item receives a random rotation (0–360°) and a horizontal flip "
           "(p = 0.5), and its long side is drawn from the size distribution of real PIDray training boxes of "
           "the same class (medians 177, 188 and 168 px for knife, wrench and scissors), with the zoom factor "
           "limited to 0.4–1.5×. The limit is reached by 605 of the 3,000 samples, so the median item long "
           "sides become 163, 174 and 150 px. The placement tries up to 60 random positions for one with at "
           "least 90% of the item on the bag region, and moves on to the next bag if none exists.")
    R.para("The bag region is found by a 5×5 median filter, which removes PIDray's fine speckle, a grey-level "
           "threshold at 225, morphological opening and closing, the largest connected component with holes "
           "filled, and a dilation of about 15 px to include the bag's faint outer layers. The YOLO box is "
           "computed from the transformed mask (α ≥ 0.5), so labels need no manual work and are identical for "
           "B, C and D. All random choices are stored in the pairing file data/synth/pairings.csv (seed 0).")
    R.h2("Baseline: multiplicative TIP (experiment B)")
    R.para("By the Beer–Lambert law, the transmitted intensity through two stacked objects is the product of "
           "their individual transmissions, so with intensities normalised to [0, 1]")
    R.equation("I_fb(x) = I_f(x) · I_b(x),", 1)
    R.para("applied per colour channel. With a mask α feathered by about 1 px (Gaussian, σ = 0.7), the "
           "rendered pixel is", indent=False)
    R.equation("I(x) = (1 − α) · I_b(x) + α · I_f(x) · I_b(x).", 2)
    R.para("White item pixels (full transmission) leave the bag unchanged, so the unannotated finger loops of "
           "scissors and the rings of wrenches need no special handling. For figures we also render plain alpha "
           "pasting, which copies the item and ignores transmission; it is not used to train a detector.",
           indent=False)
    R.h2("RWSC-Fusion reimplementation (experiment C)")
    R.para("No official code or weights exist, so we implemented the network from the paper's text and figures "
           "(0.67 M parameters). A shared encoder (Conv → EA-Dense → Conv) is applied to the item image I_f, "
           "which is white outside the item, and to the bag I_b. The EA-Dense block has four densely connected "
           "3×3 convolutions that also receive the edge-enhanced input")
    R.equation("w = sigmoid(mean_{c} |AvgPool_{3×3}(F) − F|),   F′ = w · F.", 3)
    R.para("The RWSC module (paper Eq. 8–9) has two branches. The fused branch combines the two feature "
           "maps, then uses masked average pooling over the item mask M, broadcast to full size, to split "
           "them into mean maps and deviation maps:", indent=False)
    R.equation("F_fb = Conv_{1×1}([F_f, F_b]),", 4)
    R.equation("F^{m}_{fb} = Σ(F_fb ⊙ M) / ΣM,   F^{d}_{fb} = F_fb − F^{m}_{fb}.", 5)
    R.para("Separate 3×3 convolutions then predict the pixel-wise scale and shift:", indent=False)
    R.equation("γ_fb = Conv_{γ}([F^{m}_{fb}, F^{d}_{fb}]),   β_fb = Conv_{β}([F^{m}_{fb}, F^{d}_{fb}]).", 6)
    R.para("The bag branch repeats (5) and (6) on F_b with its own convolutions, pooled outside the item with "
           "1 − M, to give γ_b and β_b. The two are merged by region and applied to the normalised bag features:",
           indent=False)
    R.equation("γ = M ⊙ γ_fb + (1 − M) ⊙ γ_b,", 7)
    R.equation("β = M ⊙ β_fb + (1 − M) ⊙ β_b,", 8)
    R.equation("F_out = γ ⊙ Norm(F_b) + β,", 9)
    R.para("so the overlap region is styled jointly by item and bag, and the rest of the bag by the bag alone. "
           "Norm is instance normalisation in our code and batch normalisation in the paper. One shared decoder "
           "reconstructs both inputs (Î_{f}, Î_{b}) and a second decoder produces the fused image I_fb from "
           "F_out. The training loss is", indent=False)
    R.equation("L = λ_LL · L_LL + L_CSD + L_recon,", 10)
    R.para("with λ_LL = 1 in the paper (Eq. 18). The luminance term comes from the attenuation model. With "
           "weights w1 and w2 and I_{0} = 1, Beer–Lambert gives (paper Eq. 11–12)", indent=False)
    R.equation("I_fb = I_f^{w1} · I_b^{w2},", 11)
    R.para("which is multiplicative, so the loss is written in logarithmic form (paper Eq. 14):", indent=False)
    R.equation("L_LL = 1 − [log l(I_f, I_fb, w1) + log l(I_b, I_fb, w2)],", 12)
    R.equation("l(x, y, w) = (2·μ_x·μ_y + ε) / (μ_x^{4w} + μ_y^{2} + ε).", 13)
    R.para("Here μ is a 7×7 local mean of the intensities in [0, 1] and ε = 10^{−4}; our code also clamps μ_x to "
           "at least 10^{−4} and averages over pixels and colour channels. The optimum is μ_fb = μ_f^{w1}·μ_b^{w2}, "
           "which reproduces (1) for w1 = w2 = 1. Substituting it, with ε → 0, gives the lowest value L_LL can "
           "reach at a pixel:", indent=False)
    R.equation("L_LL^{min} = 1 − log[4·μ_f·μ_b / (μ_f^{2} + μ_b^{2})^{2}].", 14)
    R.para("This is our own derivation, and the values below follow from (14); they are not measurements. "
           "L_LL is therefore not zero at the optimum, and its best value depends on the image. Where the item "
           "image is white (μ_f = 1), which is most of each crop, (14) gives 1.000, 0.906, 0.753 and 1.302 "
           "for μ_b = 1, 0.9, 0.5 and 0.2. Over the item it gives 0.297 for μ_f = 0.5, μ_b = 0.8, and −0.386 "
           "for μ_f = μ_b = 0.5. Measured values near 1 are thus expected, and L_LL values can only be compared "
           "on the same images. The saturation term (paper Eq. 15–16), with HSV saturation S and normalised "
           "correlation coefficient CC, is", indent=False)
    R.equation("D_b = (1 − S_fb) / (1 − S_f),   D_f = (1 − S_fb) / (1 − S_b),", 15)
    R.equation("L_CSD = 1 − [CC(D_f, 1 − S_f) + CC(D_b, 1 − S_b)] / 2,", 16)
    R.para("where our code clamps the denominators of (15) to at least 0.05. The reconstruction term (paper Eq. "
           "17), which acts only on the shared decoder's outputs and never on I_fb, is", indent=False)
    R.equation("L_recon = |I_f − Î_{f}|_{1} + |I_b − Î_{b}|_{1}.", 17)
    R.para("Details the paper leaves open were filled in and are documented in the code: "
           "channel widths (64 features, 32 into the encoder's EA-Dense block, growth 16), LeakyReLU, instance "
           "instead of batch normalisation in the RWSC module, separate 3×3 convolutions for γ and β, bag-branch "
           "pooling outside the mask, one shared reconstruction decoder, and fixed w1 = w2 = 1 instead of the "
           "paper's per-channel estimates. Before training we checked that the losses rank composites "
           "correctly: the multiplicative composite scores better than alpha pasting or the plain bag (L_LL "
           "0.960 vs 0.971 / 0.964; L_CSD 0.315 vs 0.548 / 0.553).", indent=False)
    R.para("The network is trained unsupervised on 96,000 random 256×256 (item, bag, mask) triplets. Each "
           "places a lab item with random rotation, flip and 0.5–1.3× zoom on a random bag from the background "
           "pool and crops around it with ±20 px jitter. Training runs for 12,000 iterations at batch 8 with "
           "Adam, learning rate 10^{−4}, cosine decay and gradient clipping at norm 1.0, seed 0, and took 50.5 "
           "min on one RTX 5070 (12 GB). The network runs under bf16 autocast with the losses in fp32, which "
           "cut the time per iteration from 0.47 s to 0.26 s; at 10.7 GB in fp32 it cannot share the GPU with a "
           "detector run. Because it has no down-sampling, inference runs at native resolution on a crop around "
           "the item (item box plus 32 px, at least 256×256). The output is blended back with a weight from "
           "the item mask dilated by a 7×7 kernel and blurred (σ = 1.5), so pixels more than a few pixels "
           "outside the item keep the original bag. With the paper's equal loss weights (λ_LL = 1) the network "
           "recoloured the images (Section V-A); the model used for experiment C has λ_LL = 30.")
    R.h2("Ablation (experiment D)")
    R.para("To measure the contribution of region-wise style control, the RWSC module is replaced by plain "
           "feature concatenation: a 1×1 convolution, LeakyReLU and a 3×3 convolution, with no mask pooling and "
           "no region-wise modulation (0.41 M parameters, 40.4 min of training). Everything else, including "
           "λ_LL = 30, training data and budget, is identical to C. The planned second ablation, removing edge "
           "attention, has not been run.")
    R.h2("Detector and experiment design")
    R.para("All four experiments train YOLO26s (COCO-pretrained, Ultralytics 8.4.175, PyTorch 2.11.0) at 640 px "
           "for 50 epochs, batch 16, seed 0, in deterministic mode. There is no early stopping (patience 100), "
           "so every condition gets the same budget and keeps the low-learning-rate final epochs, in the last "
           "10 of which Ultralytics turns mosaic augmentation off. The checkpoint with the best validation "
           "mAP@0.5:0.95 is evaluated once on each test set. Colour augmentation is reduced for X-ray images "
           "because hue encodes material: no hue shift and saturation jitter 0.3 instead of the default 0.7, "
           "while brightness jitter stays at 0.4 because it resembles thickness and density variation. Random "
           "JPEG compression (quality 60–95, p = 0.5) is applied to all training images, so that the JPEG "
           "origin of the lab items cannot become a shortcut. Experiment A trains on the 11,650 real images; "
           "B, C and D add the 3,000 synthetic images of their method (14,650 images). Validation and test "
           "images are always real, and only the training images change between experiments.")
    R.para("Training took 76.5 min for A and 94.4 / 92.5 / 91.8 min for B / C / D, plus about 2.5 min of "
           "evaluation each. The best validation epochs were 48, 50, 49 and 42. In A, validation mAP@0.5:0.95 "
           "levelled off between epochs 40 and 50 (0.876 to 0.879) and validation loss did not rise.")
    R.para("Table II gives the reasons for the main choices not explained above. The choice of λ_LL is treated "
           "in Section V-A.")
    R.table("Other design choices and the reasons for them",
            ["choice", "reason"],
            [["Lab items + PIDray bags", "Smallest scanning workload. All-lab needed about 270 scans plus manual "
              "annotation; public-only needed items extracted from cluttered scans."],
             ["Knife, wrench, scissors", "The items available for scanning; all are PIDray categories."],
             ["Multiplicative as B", "Alpha pasting ignores transmission and pastes white loop interiors."],
             ["1,000 images per class", "Extra knives would mix class balance with method."],
             ["w1 = w2 = 1", "Keeps the paper's sum of 2; makes the optimum of L_LL the multiplicative rule."],
             ["bf16 network", "Loss over the first 100 iterations matches fp32 (total 1.646 vs 1.649)."],
             ["YOLO26s, 640 px", "Small model of the newest family fits 12 GB; PIDray images are about 620×450."],
             ["25% negatives", "The detector also learns what not to flag."]],
            [1.1, 2.4], size=7.5, left_cols=2)

    # ---- V. Results
    R.h1("Experiments and Results")
    R.h2("RWSC-Fusion training and the loss-weight fix")
    R.para("Trained with the paper's equal weights (12,000 iterations, 49.9 min), our network changed the hue of "
           "both bag and item: blue metal turned red or orange and blades turned green or cyan (Fig. 3, third "
           "row). We measure this on 48 fresh random triplets (seed 999), drawn from the same item and "
           "background pools as training. The mean absolute change to the bag more than 3 px outside the item "
           "was 18.8 grey levels and the blue channel inside the item was 0.77× that of the multiplicative "
           "composite. The cause is in the losses: L_CSD uses saturation and correlation coefficients, both "
           "blind to hue, and with fixed exponents L_LL barely separates correct from channel-swapped colours "
           "(1.089 vs 1.178), while L_CSD strongly prefers the network's output (0.14) to the physically "
           "correct composite (0.43). The network therefore trades colour fidelity for a lower L_CSD (Table "
           "III).")
    R.para("**Why λ_LL = 30.** L_LL is the only term that constrains the colour of the fused image: it is "
           "computed on each colour channel, L_CSD cannot see hue, and L_recon acts only on the reconstructions, "
           "not on I_fb. The fix must therefore strengthen L_LL or add a new term. The size of the imbalance "
           "gives a rough scale: swapping colours costs only 0.089 in L_LL, while L_CSD favours the network's "
           "output by 0.29, about 3.3 times as much. These gaps come from different image pairs, so this is an "
           "indication and not a derivation, but it shows that a weight of a few units would not be enough. In "
           "Table III, L_LL also moves little during training (1.22 to 1.04), while L_CSD falls from 1.03 to "
           "0.19, which fits L_LL starting close to its image-dependent floor (14).")
    R.para("We then ran four 1,500-iteration variants (Table IV). There is no 1,500-iteration run with the "
           "paper's weights, so the 12,000-iteration values (39.5 inside the item) are only a loose baseline. "
           "λ_LL = 10 gave 30.9 inside the item but left the green channel at 1.22×. λ_LL = 30 gave the lowest "
           "inside-item error (19.2), the channel ratios closest to 1 overall (0.95 / 1.11 / 0.95) and no hue "
           "swaps in the samples. The alternative fix, an L1 term λ_bg that holds the bag in place, did not "
           "solve the colour fault: alone it gave the worst inside-item error (48.7) and blue ratio (0.47). "
           "Combined with λ_LL = 10 it gave the lowest change outside the item among the short runs (9.0), but "
           "kept the 1.22× green ratio. It is also not in the paper, so we left it off (λ_bg = 0).")
    R.para("The choice has clear limits. It deviates from the paper's equal weights. It comes from a coarse grid "
           "(λ_LL = 1, 10, 30); no value above 30 was tested, so 30 is the best tested value and not a proven "
           "optimum. It was selected on short runs against the multiplicative composite, using only the colour "
           "check, so no validation image, test image or detector result influenced it. The price is a slightly "
           "weaker saturation fit (final L_CSD 0.229 against 0.19). The paper's per-channel estimate of w1 and "
           "w2 remains the more direct remedy, and λ_LL = 30 is provisional until we have tried it.")
    R.para("After full training, the change more than 3 px outside the item fell from 18.8 to 6.2 grey levels "
           "and the channel ratios moved to 0.97 / 1.05 / 0.96. Over 300 pairings, more than 8 px from the item, "
           "background MAE fell from 18.0 to about 6.1 and background PSNR rose from 17.6 to 28.5 dB. Inside the "
           "item the picture is less clean: the difference to multiplicative TIP is 31.2 grey levels after "
           "12,000 iterations against 19.2 after 1,500, so longer training improved the bag but moved the item "
           "further from the physical rule. The final losses of the model used for C are L_LL 1.002, L_CSD "
           "0.229 and L_recon 0.031 (Table III, Fig. 4). With the weight at 30, the L_LL term is about 99% of "
           "the total (30.06 of 30.32). In Fig. 4 the concatenation ablation holds L_CSD at about 0.4, twice "
           "the RWSC level, although both use the same weights.")
    R.figure(rwsc_samples_figure(),
             "RWSC-Fusion outputs after 12,000 iterations on six triplets of the last training batch (both runs "
             "use the same seed, so the triplets match; these are training samples). Rows: bag; multiplicative "
             "TIP; network trained with the paper's equal loss weights (hue of bag and item changed); network "
             "with λ_LL = 30 (used for experiment C).", width=3.1)
    R.table("Recorded loss values (unweighted terms)",
            ["state", "L_LL", "L_CSD", "L_recon", "total"],
            [["*Training*", "", "", "", ""],
             ["paper weights, start", "1.22", "1.03", "0.86", "3.10"],
             ["paper weights, it. ≈450", "≈1.0", "0.29–0.37", "0.07", "1.36–1.48"],
             ["paper weights, final", "1.04", "0.19", "0.036", "1.27"],
             ["λ_LL = 30 (C), final", "1.002", "0.229", "0.031", "30.32"],
             ["concat (D), final", "≈0.98", "≈0.41", "≈0.02", "n/a"],
             ["*Before training*", "", "", "", ""],
             ["multiplicative composite", "0.960", "0.315", "n/a", "n/a"],
             ["alpha paste", "0.971", "0.548", "n/a", "n/a"],
             ["plain bag", "0.964", "0.553", "n/a", "n/a"],
             ["*Colour diagnosis*", "", "", "", ""],
             ["multiplicative composite", "1.089", "0.43", "n/a", "n/a"],
             ["same, R and B swapped", "1.178", "n/a", "n/a", "n/a"],
             ["paper-weight output", "n/a", "0.14", "n/a", "n/a"]],
            [1.45, 0.45, 0.6, 0.5, 0.6],
            note="Total as trained; the λ_LL = 30 total is computed from its terms. Concat is read from Fig. 4. It. "
                 "≈450 is a first attempt that crashed there. Groups use different samples, so compare only within a "
                 "group, see (14). Not recorded: losses of the 1,500-iteration variants; the two log terms of L_LL.")
    R.table("Loss-weight variants (48 random triplets)",
            ["variant", "out MAE", "in MAE", "R / G / B ratio"],
            [["paper weights, 12k it", "18.8", "39.5", "1.12 / 1.21 / 0.77"],
             ["λ_bg = 1", "11.4", "48.7", "1.11 / 1.51 / 0.47"],
             ["λ_LL = 10", "12.3", "30.9", "0.96 / 1.22 / 0.91"],
             ["λ_LL = 10, λ_bg = 1", "9.0", "28.9", "0.92 / 1.22 / 0.88"],
             ["λ_LL = 30", "11.7", "19.2", "0.95 / 1.11 / 0.95"],
             ["λ_LL = 30, 12k it (C)", "6.2", "31.2", "0.97 / 1.05 / 0.96"],
             ["concat, λ_LL = 30 (D)", "12.2", "23.9", "0.97 / 1.05 / 0.98"]],
            [1.35, 0.5, 0.5, 1.1],
            note="out MAE: change to the bag more than 3 px outside the item; in MAE: difference to multiplicative "
                 "TIP inside it (grey levels). Ratio: per-channel mean inside the item relative to multiplicative "
                 "TIP. λ_bg: L1 loss to the bag outside the item. Unless marked, runs are 1,500 iterations.")

    R.figure(loss_curves_figure(),
             "Unweighted training losses over 12,000 iterations (bold: moving average): RWSC-Fusion with λ_LL = 30 "
             "(C), concatenation ablation (D), and RWSC-Fusion with the paper's equal weights (dashed).")
    R.figure(ASSETS / "03_synthesis_before_after/before_after_overview_zoom.jpg",
             "The same item, bag and placement for every method (zoomed to the item). Alpha pasting ignores "
             "transmission; multiplicative TIP (B) darkens overlap regions physically; RWSC-Fusion (C) and the "
             "concatenation ablation (D) produce more saturated items with speckle texture.")

    R.h2("Synthesis quality")
    R.para("Table V compares the synthetic sets with real PIDray items. FID and KID [8], [9] are computed on "
           "the 3,000 square item crops of each set with 25% context, against 3,000 real PIDray training crops "
           "(1,000 per class), with Inception-v3 features; KID uses 50 subsets of 500. Multiplicative TIP is "
           "closest to the real distribution (FID 22.7), RWSC-Fusion next (23.6) and the ablation last (24.7). "
           "The three FID values lie within two units and have no real-vs-real reference, so their absolute "
           "size is hard to interpret. The RWSC module clearly helps preserve the bag: its raw output differs "
           "from the bag by 6.1 grey levels (28.5 dB) away from the item, against 12.2 (21.3 dB) for "
           "concatenation. In the rendered images these pixels are the original bag in any case, so this "
           "measures the network and not the final image. For scale, the authors report MAE 1.938 and PSNR "
           "39.08 dB on non-overlapping regions over 6,000 pairs [4]. The data and regions differ, so this is "
           "only indicative, but our network changes the bag noticeably more.")
    R.para("Table VI shows why both networks still score worse than the physical rule: they over-saturate and "
           "brighten the items (knife saturation 187 for RWSC and 171 for concat, against 162 real and 117 "
           "multiplicative). Multiplicative TIP is closest to the real items in brightness for all three "
           "classes and in saturation for wrenches and scissors; for knives it undershoots, and concat is "
           "closer in saturation. All three methods stay much brighter than real wrenches (value 96–124 "
           "against 55). Fig. 5 shows the speckled item texture.")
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
            [0.6, 0.55, 0.55, 0.55, 0.55, 0.6],
            note="Lab: all items. Real and synthetic: 300 images per class.")

    R.h2("Downstream detection")
    R.para("Table VII gives the main result. Overall mAP@0.5:0.95 is higher than A for all three synthetic sets on "
           "all three test sets, and the ranking B > D > C holds on each. Multiplicative TIP gives the largest "
           "gains (+0.065 / +0.028 / +0.018), the ablation D smaller ones (+0.040 / +0.023 / +0.013) and "
           "RWSC-Fusion the smallest (+0.018 / +0.007 / +0.001). Set against the run-to-run movement of about "
           "0.02 (Section V-D), only the B and D gains on test_easy and test_hard clear that level. C's overall "
           "gains and all gains on test_hidden do not, and neither do the B-versus-D gaps on test_hard and "
           "test_hidden (0.004 and 0.005). Precision rises for all methods on every test set (Table VIII); recall "
           "rises for B and D but falls for C on test_hard and test_hidden. For context, the PIDray paper's best "
           "detector reports 74.5 / 64.8 / 53.0 AP on easy / hard / hidden over all 12 classes [7], which is "
           "not directly comparable with our three classes.")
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

    R.wide_table("Per-class results on the real test sets (mAP@0.5:0.95 / mAP@0.5 / precision / recall)",
                 ["set", "exp.", "knife\n.5:.95", "knife\n.5", "knife\nP", "knife\nR",
                  "wrench\n.5:.95", "wrench\n.5", "wrench\nP", "wrench\nR",
                  "scissors\n.5:.95", "scissors\n.5", "scissors\nP", "scissors\nR"],
                 [["easy", "A", "0.339", "0.529", "0.714", "0.393", "0.942", "0.977", "0.810", "0.996",
                   "0.858", "0.974", "0.873", "0.963"],
                  ["", "B", "0.521", "0.754", "0.866", "0.616", "0.938", "0.966", "0.791", "0.992",
                   "0.875", "0.975", "0.932", "0.955"],
                  ["", "C", "0.384", "0.588", "0.758", "0.474", "0.919", "0.951", "0.749", "0.992",
                   "0.890", "0.979", "0.930", "0.963"],
                  ["", "D", "0.421", "0.631", "0.800", "0.499", "0.950", "0.983", "0.772", "0.993",
                   "0.887", "0.976", "0.921", "0.967"],
                  ["hard", "A", "0.535", "0.692", "0.795", "0.598", "0.910", "0.982", "0.955", "0.971",
                   "0.811", "0.957", "0.937", "0.918"],
                  ["", "B", "0.588", "0.749", "0.864", "0.636", "0.920", "0.983", "0.974", "0.981",
                   "0.831", "0.971", "0.967", "0.922"],
                  ["", "C", "0.538", "0.688", "0.855", "0.567", "0.915", "0.982", "0.964", "0.975",
                   "0.825", "0.959", "0.968", "0.908"],
                  ["", "D", "0.580", "0.739", "0.881", "0.604", "0.920", "0.982", "0.966", "0.977",
                   "0.827", "0.964", "0.971", "0.916"],
                  ["hidden", "A", "0.288", "0.391", "0.835", "0.281", "0.938", "0.990", "0.969", "0.966",
                   "0.568", "0.801", "0.620", "0.832"],
                  ["", "B", "0.341", "0.432", "0.918", "0.332", "0.945", "0.990", "0.983", "0.962",
                   "0.562", "0.808", "0.708", "0.803"],
                  ["", "C", "0.319", "0.401", "0.920", "0.283", "0.941", "0.988", "0.979", "0.934",
                   "0.537", "0.775", "0.714", "0.767"],
                  ["", "D", "0.335", "0.433", "0.957", "0.308", "0.946", "0.991", "0.980", "0.962",
                   "0.552", "0.825", "0.706", "0.841"]],
                 [0.5, 0.35] + [0.5] * 12, size=7.5, left_cols=2,
                 bold_cells={(2, 2), (4, 6), (3, 10), (6, 2), (6, 6), (8, 6), (6, 10), (10, 2), (12, 6), (9, 10)},
                 note="Bold: best mAP@0.5:0.95 per class on each test set. Validation mAP@0.5:0.95 (knife / wrench / "
                      "scissors): A 0.883 / 0.937 / 0.816, B 0.896 / 0.944 / 0.841, C 0.897 / 0.943 / 0.832, "
                      "D 0.893 / 0.942 / 0.837.")

    R.para("**Per class.** Almost all of the gain is in knives (Table IX): B adds +0.183 / +0.053 / "
           "+0.053 on easy / hard / hidden, D +0.082 / +0.045 / +0.047 and C +0.045 / +0.003 / +0.030. On "
           "test_easy, B raises knife recall from 0.393 to 0.616 and knife mAP@0.5 from 0.529 to 0.754. Wrench "
           "stays at 0.91–0.95 in every run; its largest change is C on test_easy (−0.023). Scissors gain on "
           "test_easy (+0.018 / +0.032 / +0.029 for B / C / D) and test_hard (+0.020 / +0.014 / +0.016) but fall "
           "below A on test_hidden for all three methods (B −0.006, C −0.031, D −0.016). On that set, scissors "
           "precision rises from 0.620 to about 0.71 for all three, while recall falls for B (0.803) and C "
           "(0.767) from 0.832 and rises slightly for D (0.841).")
    R.para("**The knife gap.** In the real-only model, knife mAP@0.5:0.95 is 0.88 on validation but only "
           "0.34 / 0.54 / 0.29 on the test sets. Box sizes are similar in train and test (median box area 6.9% "
           "vs 5.4–5.9% of the image), but the designs differ: training knives are mostly cleavers, folding and "
           "utility knives, while the test sets contain many long, thin kitchen blades (Fig. 6), which the "
           "detector often calls scissors. Our lab knives are mostly long kitchen blades. Counting the best "
           "prediction per real test knife (IoU ≥ 0.5, score ≥ 0.25), knives on test_easy detected as knife "
           "rise from 440 of 928 (A) to 652 (B), and those called scissors fall from 112 to 48 (Table X). C "
           "and D recover fewer (508 and 548). Even with B, 228, 214 and 264 knives stay missed on the three "
           "test sets, which on test_hidden is more than half of all knives. Over all three sets, 376 images contain a knife "
           "that A misses or misclassifies and B detects, and 644 contain a knife that none of the four "
           "detectors finds (Fig. 7).")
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
    R.para("Each detector was trained once, so we have no variance estimate. A first round of B–D used a pairing "
           "file whose item size ignored the horizontal flip: 1,186 flipped samples came out at 0.72–1.35× "
           "their target size, while the labels stayed correct. The error surfaced when RWSC training crashed on "
           "an item larger than its crop. After the fix, actual over target long side is 0.998 ± 0.004 "
           "(unflipped) and 0.997 ± 0.004 (flipped); B–D were re-rendered and retrained, and all results above "
           "are from this second round. A uses no synthetic data and was not rerun.")
    R.para("Between the rounds, overall mAP@0.5:0.95 on easy / hard / hidden changed by +0.008 / +0.003 / −0.009 "
           "for B, +0.004 / −0.001 / −0.001 for C and +0.009 / +0.008 / +0.016 for D, and B's knife score by "
           "+0.032 / +0.001 / −0.011. All per-class test numbers moved by −0.030 to +0.032. This is not a seed "
           "study, because the data also changed, but it is the best estimate we have, so we treat differences "
           "below about 0.02 as unresolved. That covers two of the three overall C-versus-D gaps (0.022 / 0.016 "
           "/ 0.012). The ranking B > D > C held on test_easy and test_hard in both rounds; on test_hidden the "
           "first round had D below C.")

    R.figure(qualitative_figure(),
             "Detections of A–D on real test images (white: ground truth; coloured: score ≥ 0.25; red knife, "
             "green scissors). Top two rows: knives that A misses or misclassifies and B detects. Bottom row: a "
             "concealed knife that no detector finds. Selected examples, not a random sample.")

    # ---- VI. Discussion
    R.h1("Discussion")
    R.para("**Synthetic data helps where real data lacks shapes.** The gain concentrates in the one class with "
           "a train/test design gap, and our lab knives supply exactly the missing long-blade shapes. This "
           "suggests that, at this scale, the synthetic images help mainly by adding object shapes rather than "
           "by making familiar shapes more realistic. It also means the result depends on our particular items, "
           "which come from only a few physical knives, so our claims cover these items and not unseen designs.")
    R.para("**Why the simple baseline wins.** Multiplication is the correct image-formation rule for stacked "
           "objects, has no learned parameters and leaves the bag untouched. Both fusion networks brighten and "
           "texture the items and push their saturation above real values, so the detector sees items that "
           "differ from real ones in ways the rule does not produce, and may learn cues that real images lack. "
           "This is a test of *our reimplementation*, not of the authors' model. "
           "Their fusion network is trained on 12,000 groups from 12,000 bags and 60 items of 15 categories "
           "[4]; ours sees 96,000 random triplets, so it does not lack samples, but its 44 items are views of "
           "few objects in three classes, and they come from a different scanner than the bags. The paper does "
           "not state its optimiser or training length, so the budgets cannot be compared directly. The "
           "loss-weight change we needed also suggests that the paper's per-channel weight estimation, which "
           "we have not reproduced, matters.")
    R.para("**The ablation separates image quality from usefulness.** The RWSC module improves every image "
           "measure (bag preservation, FID, KID) over concatenation, but not detection: D is ahead of C by "
           "0.022 / 0.016 / 0.012 overall. Its benefit is in the bag, whereas the detector learns from the "
           "item, where RWSC is the more saturated and brighter of the two (knife 187/176 against 171/160). "
           "With one seed the safe statement is that the module does not improve detection here, not that it "
           "hurts.")
    R.para("**Image measures and validation predict detection poorly.** FID and KID rank the methods B, C, D, "
           "whereas detection ranks them B, D, C. Validation mAP@0.5:0.95 places B, C and D within 0.003 of "
           "each other (0.891–0.894) and does not show the test-set differences, so only the test sets support "
           "our conclusions.")

    # ---- VII. Status against the brief
    R.h1("Status Against the Project Requirements")
    R.table("Brief requirements and midterm status",
            ["requirement (brief)", "status"],
            [["Benign bags / real data", "PIDray (approved deviation)"],
             ["Split at scan/bag level, no leakage", "official test sets untouched; val by image"],
             ["RWSC-Fusion, baseline, ablation", "done; EA ablation planned"],
             ["Analysis by class, location, scale, overlap", "class done; others planned"],
             ["Realism: FID/KID, PSNR, qualitative", "done (background PSNR; Figs. 3, 5, 6, 7)"],
             ["Realism: SSIM, edge-based fusion metrics", "planned"],
             ["Detector: real vs real + synthetic; AP, P, R", "done: A–D, per class, single seed"],
             ["Checkpoints, samples, generation commands", "done; release with final"]],
            [1.85, 1.6], size=7.5, left_cols=2)

    # ---- VIII. Reproducibility
    R.h1("Reproducibility")
    R.para("Settings are in configs/*.yaml, seeds are fixed, environment.yml pins the software, and every random "
           "choice of synthesis is stored in the version-controlled pairing file. Each detector run keeps its "
           "configuration, versions, git commit and logs. PIDray, checkpoints and generated images are not in "
           "the repository: github.com/Damjan-Veljanoski/Style-Adaptive-X-ray-Threat-Image-Synthesis.")

    # ---- IX. Limitations
    R.h1("Limitations and Deviations")
    R.bullets([
        "**Data.** Bags and all real images come from PIDray instead of lab baggage scans, as the instructor "
        "approved, so items and bags come from different scanners. Lab scans are JPEG only (quality about 75, "
        "4:2:0), we have few physical items (8 wrench items from 5 scans), and faint bag fabric remains inside "
        "the masks.",
        "**Reimplementation.** RWSC-Fusion is rebuilt from the paper with fewer and less varied items (44 views "
        "against 60 items), fixed exponents, and a provisional λ_LL = 30. Only the concatenation ablation has "
        "been run.",
        "**Compute and statistics.** One shared RTX 5070 (12 GB) limits the seeds to one per detector, so "
        "differences below about 0.02 are not conclusive, and that level is itself only a rough estimate.",
        "**Evaluation.** The original PIDray release has no benign-only images, so false alarms on clean bags "
        "are not measured separately. Validation is random by image and optimistic (knife 0.88 vs at most 0.59 "
        "on test). FID and KID have no real-vs-real reference.",
        "**Synthesis.** The 1.5× zoom limit makes synthetic scissors smaller than real ones (median 150 vs 168 "
        "px), and each image holds one clean item, never hidden on purpose. Both may explain the test_hidden "
        "scissors drop; neither has been tested.",
    ])

    # ---- X. Plan
    R.h1("Plan to the Final Report")
    R.para("The final deliverables are due on 25 November 2026. In order of priority:", indent=False)
    R.bullets([
        "**Repeated seeds** (at least three) for A–D, to put error bars on every comparison.",
        "**Improve RWSC-Fusion:** per-channel exponents as in the paper, which will also settle whether "
        "λ_LL = 30 stays, a fix for the saturation overshoot and speckle, and an edge-attention ablation.",
        "**Analysis** by class, location, scale and overlap, using the recorded box, scale and overlap of "
        "every sample, plus SSIM, edge-based fusion metrics and a real-vs-real FID reference.",
        "**Synthesis protocol:** raise the zoom limit and investigate the test_hidden scissors drop.",
        "**Deliverables:** the 8-page IEEE report, presentation, demonstration video and a clean reproduction "
        "run.",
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
    """Save a PDF next to the .docx with Microsoft Word (Windows or macOS).

    On macOS, Word's sandbox shows a Grant File Access prompt the first time it writes to a folder, and this
    call waits until someone answers it."""
    import subprocess
    pdf = docx.with_suffix(".pdf")
    if sys.platform == "darwin":
        script = (f'tell application "Microsoft Word"\n'
                  f'open POSIX file "{docx}"\n'
                  f'save as active document file name "{pdf}" file format format PDF\n'
                  f'close active document saving no\n'
                  f'end tell')
        subprocess.run(["osascript", "-e", script], check=True)
        return pdf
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
