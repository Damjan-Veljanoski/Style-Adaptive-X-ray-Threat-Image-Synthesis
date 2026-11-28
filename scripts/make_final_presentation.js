// Build the final presentation: docs/presentation/xray_tip_final_presentation.pptx
//
//   npm install pptxgenjs            (once; any folder on Node's module path, or set NODE_PATH)
//   python scripts/make_final_presentation_figures.py [--data-root <checkout with data/synth>]
//   node scripts/make_final_presentation.js
//
// Same format as the midterm decks (16:9, Calibri, navy / orange / blue / green theme, footer and
// slide number, speaker notes on every slide), without code blocks. Every slide compares the midterm
// state with the final state. Figures come from report_assets/ (scripts/make_report_assets.py and
// scripts/make_final_presentation_figures.py). Every number is a measured value from
// report_assets/09_tables/ or docs/progress.md; nothing is computed here.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const A = (rel) => path.join(ROOT, "report_assets", rel);
const OUT = path.join(ROOT, "docs", "presentation", "xray_tip_final_presentation.pptx");

// Theme of the midterm decks.
const THEME = {
  name: "X-ray TIP",
  colors: { dk1: "14213D", lt1: "FFFFFF", dk2: "4A5568", lt2: "FCFCFB", accent1: "2A78D6", accent2: "EA6A35",
            accent3: "1BAF7A", accent4: "8A8985", accent5: "F2B134", accent6: "EDF0F4", hlink: "2A78D6",
            folHlink: "6B5B95" },
};
const PURPLE = "6550D6";   // B+ in the figures (not a theme slot)
const RULE = "D5DAE1";     // table borders

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.33 x 7.5 in
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
pres.title = "Style-Adaptive X-ray Threat Image Synthesis: final presentation";
pres.author = "Mohammad Mohammad, Osama Hussein, Damjan Veljanoski";
const C = pres.SchemeColor;
const NAVY = C.text1, GREY = C.text2, WHITE = C.background1, PAPER = C.background2;
const BLUE = C.accent1, ORANGE = C.accent2, GREEN = C.accent3, STONE = C.accent4, GOLD = C.accent5, CARD = C.accent6;

const FOOTER = "COSC 635 · Project 3 · Style-Adaptive X-ray Threat Image Synthesis";
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: PAPER },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.3, w: 12.13, h: 0.8, fontSize: 30,
                                bold: true, color: NAVY, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { text: { text: FOOTER, options: { x: 0.6, y: 7.05, w: 8, h: 0.3, fontSize: 10, color: STONE, margin: 0 } } },
  ],
  slideNumber: { x: 12.13, y: 7.05, w: 0.6, h: 0.3, fontSize: 10, color: STONE, align: "right" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: NAVY }, objects: [] });

// ----------------------------------------------------------------------------- helpers

function imageSize(file) {
  const b = fs.readFileSync(file);
  if (b[0] === 0x89 && b[1] === 0x50) return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };   // PNG IHDR
  let i = 2;                                                                                      // JPEG SOFn
  while (i < b.length) {
    const marker = b[i + 1];
    const len = b.readUInt16BE(i + 2);
    if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker))
      return { w: b.readUInt16BE(i + 7), h: b.readUInt16BE(i + 5) };
    i += 2 + len;
  }
  throw new Error(`cannot read the size of ${file}`);
}

/** Place an image inside the box (x, y, w, h), keeping its aspect ratio. Returns the box it occupies. */
function img(slide, rel, x, y, w, h, align = "center", name = undefined) {
  const file = A(rel);
  const s = imageSize(file);
  const k = Math.min(w / s.w, h / s.h);
  const iw = s.w * k, ih = s.h * k;
  const ix = align === "left" ? x : align === "right" ? x + w - iw : x + (w - iw) / 2;
  slide.addImage({ path: file, x: ix, y, w: iw, h: ih, objectName: name || path.basename(rel) });
  return { x: ix, y, w: iw, h: ih };
}

function T(slide, text, x, y, w, h, o = {}) {
  slide.addText(text, { x, y, w, h, margin: 0, isTextBox: true, fontSize: 12, color: GREY, valign: "top", ...o });
}

function box(slide, x, y, w, h, fill = CARD) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill },
                                                  line: { color: fill, width: 0.75 } });
}

function circle(slide, label, x, y, d, fill = ORANGE, fontSize = 13) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill, width: 0.75 } });
  T(slide, label, x, y, d, d, { fontSize, bold: true, color: WHITE, align: "center", valign: "middle" });
}

/** Small filled label, used for the MIDTERM / FINAL / NEW tags. */
function tag(slide, text, x, y, w, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.26, rectRadius: 0.06, fill: { color: fill },
                                                  line: { color: fill, width: 0.75 } });
  T(slide, text, x, y, w, 0.26, { fontSize: 10, bold: true, color: WHITE, align: "center", valign: "middle" });
}

/** Navy box with a gold heading and white body text. */
function callout(slide, heading, body, x, y, w, h, o = {}) {
  box(slide, x, y, w, h, NAVY);
  if (heading) {
    T(slide, heading, x + 0.25, y + 0.1, w - 0.5, 0.32, { fontSize: 15, bold: true, color: GOLD, valign: "middle" });
    T(slide, body, x + 0.25, y + 0.45, w - 0.5, h - 0.55, { fontSize: 12.5, color: WHITE, ...o });
  } else {
    T(slide, body, x + 0.3, y, w - 0.6, h, { fontSize: 14, color: WHITE, valign: "middle", ...o });
  }
}

/** Card with a bold heading and a short description. */
function note(slide, heading, body, x, y, w, h, o = {}) {
  box(slide, x, y, w, h);
  T(slide, heading, x + 0.2, y + 0.1, w - 0.4, 0.3, { fontSize: 13.5, bold: true, color: o.headColor || NAVY });
  T(slide, body, x + 0.2, y + 0.42, w - 0.4, h - 0.5, { fontSize: o.fontSize || 12 });
}

function bullets(slide, items, x, y, w, h, fontSize = 12.5) {
  slide.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 13 }, breakLine: i < items.length - 1,
                                                           paraSpaceAfter: 4 } })),
                { x, y, w, h, margin: 0, isTextBox: true, fontSize, color: GREY, valign: "top" });
}

/** Table in the deck style: navy header, bold first column. `emph` = [[row, col], ...] in bold navy. */
function table(slide, header, rows, x, y, colW, o = {}) {
  const fs_ = o.fontSize || 12;
  const cell = (text, opt) => ({ text: String(text), options: { fontSize: fs_, valign: "middle", margin: [3, 6, 3, 6],
                                                                 border: { type: "solid", pt: 0.75, color: RULE }, ...opt } });
  const emph = new Set((o.emph || []).map(([r, c]) => `${r},${c}`));
  const data = [header.map((h, c) => cell(h, { bold: true, color: WHITE, fill: { color: NAVY },
                                               align: c < (o.leftCols || 1) ? "left" : "center" }))];
  rows.forEach((r, i) => data.push(r.map((v, c) => cell(v, {
    bold: c === 0 || emph.has(`${i},${c}`),
    color: o.rowColors && c === 0 && o.rowColors[i] ? o.rowColors[i] : (c === 0 || emph.has(`${i},${c}`) ? NAVY : GREY),
    fill: { color: i % 2 ? CARD : WHITE },
    align: c < (o.leftCols || 1) ? "left" : "center" }))));
  slide.addTable(data, { x, y, w: colW.reduce((a, b) => a + b, 0), colW, rowH: o.rowH || 0.34, objectName: o.name });
}

/** "midterm value -> final value" with a caption, as on the midterm knife slide. */
function stat(slide, big, caption, x, y, w, colour = BLUE, size = 24) {
  T(slide, big, x, y, w, 0.55, { fontSize: size, bold: true, color: colour, valign: "middle" });
  T(slide, caption, x, y + 0.57, w, 0.5, { fontSize: size < 24 ? 11 : 11.5 });
}

function content(titleText, notes) {
  const s = pres.addSlide({ masterName: "CONTENT" });
  s.addText(titleText, { placeholder: "title" });
  s.addNotes(notes);
  return s;
}

// ----------------------------------------------------------------------------- 1 title

{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "Style-Adaptive X-ray Threat Image Synthesis", 0.6, 1.0, 7.2, 1.9, { fontSize: 40, bold: true, color: WHITE, valign: "middle" });
  T(s, "Final presentation: what we changed since the midterm, and what it showed", 0.6, 3.0, 6.9, 0.8, { fontSize: 18, color: WHITE });
  T(s, "COSC 635 Deep Learning System Design · Fall 2026 · Project 3", 0.6, 3.95, 6.9, 0.35, { fontSize: 14, color: GOLD });
  T(s, "Group members", 0.6, 4.85, 6.0, 0.35, { fontSize: 14, bold: true, color: WHITE });
  [["Mohammad Mohammad", "100069919"], ["Osama Hussein", "100069874"], ["Damjan Veljanoski", "100070132"]]
    .forEach(([n, id], i) => {
      T(s, n, 0.6, 5.25 + 0.42 * i, 3.4, 0.38, { fontSize: 16, color: WHITE });
      T(s, id, 4.0, 5.25 + 0.42 * i, 2.0, 0.38, { fontSize: 16, color: WHITE, charSpacing: 1 });
    });
  [["11_final_presentation/title_1_bag.jpg", "bag (before)", 8.2, 1.2],
   ["11_final_presentation/title_1_c3.jpg", "inserted knife, RWSC-Fusion (final)", 10.55, 1.2],
   ["11_final_presentation/title_2_bag.jpg", "bag (before)", 8.2, 3.85],
   ["11_final_presentation/title_2_c3.jpg", "inserted wrench, RWSC-Fusion (final)", 10.55, 3.85]].forEach(([f, cap, x, y]) => {
    img(s, f, x, y, 2.15, 2.15);
    T(s, cap, x - 0.1, y + 2.2, 2.35, 0.3, { fontSize: 11, color: WHITE, align: "center" });
  });
  s.addNotes("This is our final presentation for Project 3. We insert threat items that we scanned in the lab, on their own, into real baggage X-rays from PIDray, and test whether these synthetic images make a detector better on real test images. The pictures show two examples from the final version of our learned fusion model: a bag before, and the same bag with a lab knife or wrench inserted. The talk is organised as a comparison: for every part of the project we show where we stood at the midterm and where we are now.");
}

// ----------------------------------------------------------------------------- 2 problem and idea

{
  const s = content("The project: problem, idea and research question",
    "A short recap. Detectors need many labelled threat images, but threats are rare in real bags, slow to stage and expensive to annotate. Threat Image Projection scans a threat once and inserts it into many ordinary bag images, so the label is known exactly. Plain copy-paste does not work for X-ray images, because they are see-through and colour encodes material; multiplicative blending follows the physics. Our question has two parts: does synthetic data help on real test images, and does learned, style-adaptive fusion help more than the simple composite? At the midterm we had four experiments, each run once. Now there are five conditions: the baseline A, the simple composite B, a new calibrated composite B plus, and the fixed versions of the learned fusion C and its ablation D. Each is trained three times.");
  [["Rare", "Real bags almost never contain a knife or a wrench, so real positives are scarce."],
   ["Slow", "Staging threats in bags and scanning them takes scanner time and care."],
   ["Expensive", "Every threat needs a hand-drawn bounding box before a detector can learn from it."]].forEach(([h, d], i) => {
    const y = 1.35 + 0.72 * i;
    box(s, 0.6, y, 6.1, 0.62);
    circle(s, String(i + 1), 0.75, y + 0.1, 0.42);
    T(s, h, 1.35, y, 1.3, 0.62, { fontSize: 15, bold: true, color: NAVY, valign: "middle" });
    T(s, d, 2.6, y, 3.95, 0.62, { valign: "middle" });
  });
  callout(s, "Our idea: Threat Image Projection (TIP)", "Scan each threat once, on its own, then insert it digitally into thousands of real bag X-rays. We know where we put it, so the label comes for free.", 0.6, 3.55, 6.1, 1.2);
  T(s, "Why not plain copy-paste?", 7.0, 1.35, 5.73, 0.35, { fontSize: 16, bold: true, color: NAVY });
  [["recap_bag.jpg", "bag (before)"], ["recap_alpha.jpg", "alpha paste"], ["recap_mult.jpg", "multiplicative"]].forEach(([f, cap], i) => {
    const x = 7.0 + 1.975 * i;
    T(s, cap, x, 1.75, 1.78, 0.28, { bold: true, color: NAVY, align: "center" });
    img(s, "11_final_presentation/" + f, x, 2.05, 1.78, 1.78);
  });
  bullets(s, ["X-rays are see-through: overlapping objects both stay visible and get darker",
              "Colour encodes material (orange organic, blue metal, green mixed)",
              "Our lab scanner renders items paler and brighter than PIDray's scanners"], 7.0, 3.95, 5.73, 0.85, 12.5);
  callout(s, null, [{ text: "Research question: ", options: { bold: true, color: GOLD } },
                    { text: "do synthetic threat images improve a detector on REAL X-ray test images, and does learned, style-adaptive fusion beat simple compositing?", options: { bold: true } }], 0.6, 4.92, 12.13, 0.72);
  const cards = [["A", STONE, "Baseline", "real PIDray training images only", null],
                 ["B", BLUE, "+ composite", "3,000 multiplicative TIP images", null],
                 ["B+", PURPLE, "+ calibrated", "same, items first matched to PIDray", "NEW"],
                 ["C", ORANGE, "+ RWSC-Fusion", "3,000 learned-fusion images", "FIXED"],
                 ["D", GREEN, "+ ablation", "RWSC module replaced by concatenation", "FIXED"]];
  const cw = (12.13 - 4 * 0.2) / 5;
  cards.forEach(([l, col, h, d, flag], i) => {
    const x = 0.6 + (cw + 0.2) * i;
    box(s, x, 5.8, cw, 1.05);
    circle(s, l, x + 0.13, 6.05, 0.55, col, l.length > 1 ? 15 : 20);
    T(s, h, x + 0.78, 5.9, cw - 0.85, 0.3, { fontSize: 12.5, bold: true, color: NAVY });
    T(s, d, x + 0.78, 6.22, cw - 0.85, 0.6, { fontSize: 10.5 });
    if (flag) tag(s, flag, x + 0.1, 5.67, 0.62, ORANGE);
  });
}

// ----------------------------------------------------------------------------- 3 data

{
  const s = content("Data: lab-scanned threats + PIDray baggage X-rays",
    "The data did not change since the midterm. On the left are all 44 lab items that we hand-labelled: 19 knives, 17 scissors and 8 wrenches, from 37 scans. The lab scanner exports only JPEG. All real images come from PIDray: we train on 11,650 images, select the checkpoint on a validation part cut from the training split, and evaluate once on the three official test sets, easy, hard and hidden. The bags we insert into come only from training images without our classes, so no validation or test image ever enters the synthesis or the training of the fusion network. This rule matters later, because every new decision in the final round was taken on training-split images only.");
  T(s, "Our lab scans: isolated threats", 0.6, 1.33, 5.6, 0.35, { fontSize: 16, bold: true, color: NAVY });
  img(s, "02_data/lab_items_all_44.jpg", 0.6, 1.75, 5.6, 3.45, "left");
  [["knife", "19 lab items", "D94040"], ["wrench", "8 lab items", THEME.colors.accent1],
   ["scissors", "17 lab items", THEME.colors.accent3]].forEach(([n, d, col], i) => {
    const x = 0.6 + 1.92 * i;
    box(s, x, 5.42, 1.78, 0.68);
    s.addShape(pres.shapes.OVAL, { x: x + 0.14, y: 5.63, w: 0.24, h: 0.24, fill: { color: col }, line: { color: col, width: 0.75 } });
    T(s, n, x + 0.5, 5.46, 1.2, 0.3, { fontSize: 13.5, bold: true, color: NAVY });
    T(s, d, x + 0.5, 5.76, 1.2, 0.28, { fontSize: 11 });
  });
  bullets(s, ["52 raw scans → 46 usable → 44 hand-labelled item instances",
              "JPEG-only lab scanner (quality ≈ 75): PNG derivatives, soft mask edges"], 0.6, 6.28, 5.9, 0.6, 12);
  T(s, "PIDray: real baggage X-rays", 6.9, 1.33, 5.83, 0.35, { fontSize: 16, bold: true, color: NAVY });
  T(s, "47,677 images, 12 classes (Wang et al., ICCV 2021); we keep our 3 classes", 6.9, 1.7, 5.83, 0.3, { fontSize: 11.5 });
  table(s, ["split", "images", "knife", "wrench", "scissors", "used for"],
        [["train", "11,650", "2,984", "3,893", "3,950", "training"], ["val", "2,946", "306", "457", "402", "best epoch"],
         ["test_easy", "9,482", "928", "714", "983", "final test"], ["test_hard", "3,733", "829", "872", "1,222", "final test"],
         ["test_hidden", "5,005", "502", "501", "503", "final test"]], 6.9, 2.08, [1.25, 0.9, 0.8, 0.85, 0.9, 1.13], { name: "PIDray splits" });
  callout(s, "No test leakage, then and now", "Synthesis bags come only from train images without our classes (3,000 of 14,861). Validation and test images are never used for synthesis, for training the fusion network, or for choosing its settings.", 6.9, 4.3, 5.83, 1.25);
  note(s, "Unchanged since the midterm", "Lab items, masks, PIDray splits and the pairing file (item, bag, angle, flip, size, position of all 3,000 samples) are exactly the midterm ones, so every final set is comparable with the midterm sets image by image.", 6.9, 5.7, 5.83, 1.15);
}

// ----------------------------------------------------------------------------- 4 pipeline

{
  const s = content("Pipeline: what stayed, and what is new in the final version",
    "The pipeline has the same shape as at the midterm. A lab scan gets a hand-drawn mask and becomes a cutout. One shared pairing file fixes which item goes into which bag, with which angle, size and position, so all methods differ only in how the item is blended. The strip below shows one knife end to end. The orange boxes are what is new. First, a calibration step that matches the colour of the lab items to PIDray before blending, which gives the new set B plus. Second, new training losses for the two fusion networks, which give C3 and D3. Third, every detector is now trained with three seeds, and every job is followed by an automatic check.");
  const steps = [["Lab scans", "44 hand-labelled items", CARD, NAVY], ["Item calibration", "per class and colour channel", ORANGE, WHITE],
                 ["Pairing file", "3,000 samples, 1,000 per class, shared by all sets", CARD, NAVY],
                 ["Blending", "B · B+ · C3 · D3 (v3 losses for C3, D3)", ORANGE, WHITE],
                 ["Synthetic set", "images + automatic YOLO labels", CARD, NAVY],
                 ["Detector ×3 seeds", "YOLO26s, identical settings", ORANGE, WHITE],
                 ["Real test sets", "easy · hard · hidden", CARD, NAVY]];
  const bw = 1.52, gap = 0.248;
  steps.forEach(([h, d, fill, col], i) => {
    const x = 0.6 + (bw + gap) * i;
    box(s, x, 1.55, bw, 1.25, fill);
    T(s, h, x + 0.08, 1.62, bw - 0.16, 0.42, { fontSize: 13, bold: true, color: col, align: "center", valign: "middle" });
    T(s, d, x + 0.08, 2.04, bw - 0.16, 0.7, { fontSize: 10.5, color: col === WHITE ? WHITE : GREY, align: "center" });
    if (i < steps.length - 1)
      s.addShape(pres.shapes.LINE, { x: x + bw + 0.03, y: 2.175, w: gap - 0.06, h: 0, line: { color: STONE, width: 1.5, endArrowType: "triangle" } });
  });
  tag(s, "NEW", 0.6 + (bw + gap) * 1 + 0.45, 1.4, 0.62, NAVY);
  tag(s, "NEW", 0.6 + (bw + gap) * 3 + 0.45, 1.4, 0.62, NAVY);
  tag(s, "NEW", 0.6 + (bw + gap) * 5 + 0.45, 1.4, 0.62, NAVY);
  T(s, "PIDray train bags without our classes enter at the pairing file; orange = new or changed since the midterm", 0.6, 2.9, 12.13, 0.3, { fontSize: 11, italic: true, align: "center" });
  img(s, "01_pipeline/pipeline_illustrated.jpg", 0.6, 3.3, 12.13, 2.25);
  T(s, "One knife end to end (unchanged). Each lab item is reused ≈ 53–125× with new bags, angles and positions.", 0.6, 5.58, 12.13, 0.3, { fontSize: 11, italic: true, align: "center" });
  const w3 = (12.13 - 0.4) / 3;
  note(s, "Same pairings for every set", "B, B+, C v2, D v2, C3 and D3 share item, bag, angle, size and position for all 3,000 images, and the labels.", 0.6, 5.92, w3, 1.0, { fontSize: 11.5 });
  note(s, "Multiplicative TIP (B)", "Stacked objects multiply in X-ray: out = bag · item / 255 inside the mask. No learning; the bag stays untouched.", 0.6 + w3 + 0.2, 5.92, w3, 1.0, { fontSize: 11.5 });
  note(s, "RWSC-Fusion (C) and ablation (D)", "Reimplemented from Duan et al., CVPR 2023 (no official code): region-wise style control; D uses concatenation.", 0.6 + 2 * (w3 + 0.2), 5.92, w3, 1.0, { fontSize: 11.5 });
}

// ----------------------------------------------------------------------------- 5 midterm status

{
  const s = content("Where we stood at the midterm",
    "This was the midterm result, with one training run per experiment. All three synthetic sets beat the real-only baseline, but the ranking was B, then D, then C: the simple physics-based composite was best, and our learned RWSC-Fusion was the weakest of the three, 0.731 against 0.778 on the easy test set. On the right are the five things that were open. The learned fusion lost to the simple composite. Its items were over-saturated and speckled. The lab items were paler and brighter than PIDray's and no method closed that gap. We had a single seed, so differences under about 0.02 could not be trusted. And several analyses that the project brief asks for were still missing. We ended the midterm talk with one open question, shown at the bottom. The rest of this talk answers it.");
  tag(s, "MIDTERM", 0.6, 1.3, 0.95, STONE);
  T(s, "mAP50-95 on the real test sets, one seed", 1.65, 1.28, 5.0, 0.3, { fontSize: 12, italic: true });
  table(s, ["experiment", "val", "easy", "hard", "hidden", "knife easy"],
        [["A real only", "0.879", "0.713", "0.752", "0.598", "0.339"], ["B + multiplicative", "0.894", "0.778", "0.780", "0.616", "0.521"],
         ["C + RWSC-Fusion", "0.891", "0.731", "0.760", "0.599", "0.384"], ["D + concat", "0.891", "0.752", "0.776", "0.611", "0.421"]],
        0.6, 1.68, [2.0, 0.78, 0.78, 0.78, 0.78, 0.98], { emph: [[1, 1], [1, 2], [1, 3], [1, 4], [1, 5]], rowColors: [THEME.colors.accent4, THEME.colors.accent1, THEME.colors.accent2, THEME.colors.accent3], rowH: 0.38, name: "Midterm results" });
  bullets(s, ["Ranking on every test set: B > D > C > A", "The simple composite beat our learned fusion; the ablation beat the full model",
              "Validation barely separated the models (0.879–0.894)"], 0.6, 3.75, 6.1, 0.95, 12.5);
  img(s, "07_results/overall_mAP50-95_A-D.png", 0.6, 4.7, 6.1, 2.2, "left");
+
  T(s, "Open after the midterm", 7.0, 1.28, 5.73, 0.35, { fontSize: 16, bold: true, color: NAVY });
  [["Learned fusion lost to the simple composite", "C 0.731 against B 0.778 on test_easy; knives 0.384 against 0.521."],
   ["RWSC items were over-saturated and speckled", "Knife saturation 187 against 162 for real knives; visible dot texture."],
   ["Scanner style gap not closed", "Lab knives: brightness 214, real PIDray knives 118. No method matched it."],
   ["One seed per experiment", "Differences below about 0.02 were not conclusive."],
   ["Analyses still missing", "SSIM, edge-based fusion metrics, real-vs-real FID, analysis by overlap, scale and location, second ablation."]].forEach(([h, d], i) => {
    const y = 1.72 + 0.74 * i;
    box(s, 7.0, y, 5.73, 0.65);
    circle(s, String(i + 1), 7.12, y + 0.115, 0.42);
    T(s, h, 7.68, y + 0.05, 4.95, 0.28, { fontSize: 13, bold: true, color: NAVY });
    T(s, d, 7.68, y + 0.33, 4.95, 0.3, { fontSize: 11 });
  });
  callout(s, "Open question at the midterm", "Does a correctly coloured, better-trained RWSC-Fusion close the gap to multiplicative TIP, or is simple physics-based compositing the better choice for training X-ray detectors?", 7.0, 5.5, 5.73, 1.35);
}

// ----------------------------------------------------------------------------- 6 what changed

{
  const s = content("What we changed: midterm → final at a glance",
    "This table is the map of the talk. The lab items are now calibrated to PIDray's rendering before blending, which gives a new control set, B plus. The fusion network's losses were rewritten, and the two networks retrained, giving C3 and D3. The network settings were chosen with seven fixed gates measured only on training-split images, instead of by eye. The detector comparison went from four runs with one seed to twenty-four runs with three seeds and a fixed rule for reading differences. We added the ablations and controls that were missing, and the synthesis measures the brief asks for. And every job is now followed by an automatic check. All GPU work ran on the same single RTX 5070 as before.");
  table(s, ["", "Midterm (28 Oct)", "Final (23 Nov)"],
        [["Lab item colour", "Used as scanned: paler and brighter than PIDray items", "Calibrated per class and colour channel to PIDray train items → new control set B+"],
         ["Fusion losses (C, D)", "v2: luminance on 7×7 means, correlation saturation loss, λ_LL = 30", "v3: pixel-level luminance, pointwise saturation, log-gradient and background terms → C3, D3"],
         ["Choosing the generator", "Sample grids by eye and one colour check", "7 fixed gates on train-split images, set before any new detector result"],
         ["Detector comparison", "4 runs, 1 seed; “below 0.02 is noise” as a rule of thumb", "24 runs, 3 seeds per condition; mean ± std and a fixed reading rule"],
         ["Ablations and controls", "Concat ablation only", "+ no edge attention, second generator instance, noise-matched composite, adversarial term (dropped)"],
         ["Synthesis measures", "FID, KID, background MAE / PSNR", "+ real-vs-real FID reference, SSIM, Q^AB/F, edge intensity; by class, overlap, scale, location"],
         ["Checks", "Manual", "Automatic after every job: logs, image counts, canary values, exit code stops the queue"]],
        0.6, 1.4, [2.35, 4.4, 5.38], { leftCols: 3, rowH: 0.62, fontSize: 12.5, name: "Midterm versus final" });
  T(s, "Same data, same pairing file, same detector settings and the same single RTX 5070 in both rounds: only the items' colour, the fusion losses and the number of seeds changed.", 0.6, 6.5, 12.13, 0.45, { fontSize: 12, italic: true });
}

// ----------------------------------------------------------------------------- 7 diagnosis

{
  const s = content("Diagnosis: why the midterm RWSC-Fusion lost",
    "Before changing anything we looked for the cause. The close-up shows one knife. The midterm RWSC model filled the item with a dot pattern and made it too bright and too saturated; the midterm ablation drew a coloured outline around it. The numbers say the same: high-frequency energy inside knives was 19.4 against 12.3 for real knives, and 45 percent of knife pixels were very bright against 13 percent for real ones. The cause was in our losses. The luminance loss compared only seven-by-seven local means, so any texture with the right mean cost nothing. The saturation loss was a correlation, which ignores scale, so it could be satisfied by pushing saturation up. And nothing tied the output to the bag outside the item. A side lesson: our first short tests of 1,500 iterations could not show the problem, because the pattern only appears after about 2,000 iterations. We reran them at 6,000.");
  img(s, "11_final_presentation/artifact_zoom.jpg", 0.6, 1.3, 12.13, 2.9);
  tag(s, "MIDTERM", 0.6, 4.4, 0.95, STONE);
  T(s, "What the midterm RWSC-Fusion (C v2) did to knives", 1.65, 4.38, 5.0, 0.3, { fontSize: 13, bold: true, color: NAVY });
  const st = [["19.4 vs 12.3", "high-frequency energy inside the item, C v2 vs real knives (dot pattern)"],
              ["0.45 vs 0.13", "share of very bright item pixels (V > 200), C v2 vs real knives"],
              ["188 vs 162", "mean saturation, C v2 vs real knives"],
              ["6.1", "grey levels of change to the bag outside the item (D v2: 12.2)"]];
  st.forEach(([b, c], i) => stat(s, b, c, 0.6 + 1.55 * i, 4.75, 1.42, ORANGE, 18));
  T(s, "Causes, all in our training losses", 7.0, 4.38, 5.73, 0.3, { fontSize: 13, bold: true, color: NAVY });
  [["Luminance loss saw only 7×7 means", "Any fine texture with the right local mean was free: the dots."],
   ["Saturation loss was a correlation", "Scale-invariant, so the network could raise saturation without cost."],
   ["Nothing held the bag in place", "The output drifted from the bag outside the item."]].forEach(([h, d], i) => {
    const y = 4.75 + 0.6 * i;
    circle(s, String(i + 1), 7.0, y + 0.03, 0.38, ORANGE, 12);
    T(s, h, 7.52, y - 0.02, 5.2, 0.26, { fontSize: 12.5, bold: true, color: NAVY });
    T(s, d, 7.52, y + 0.24, 5.2, 0.28, { fontSize: 11.5 });
  });
  T(s, "The pattern appears only after ≈ 2,000 iterations: 1,500-iteration tests (as at the midterm) cannot show it, so all new loss tests ran for 6,000.", 0.6, 6.55, 12.13, 0.4, { fontSize: 11.5, italic: true });
}

// ----------------------------------------------------------------------------- 8 calibration

{
  const s = content("Fix 1: calibrate the lab items to PIDray’s rendering (new set B+)",
    "The first change addresses the scanner style gap. Our lab scanner renders metal much paler than PIDray's scanners. We raise each colour channel of the item image to an exponent, which makes the item denser, the same idea as the item exponent in the RWSC paper. The exponents are fitted per class and per channel by minimising the Wasserstein distance between the composite's item pixels and real PIDray training items; the curves on the right show the fit. Knives and wrenches get exponents between 2 and 3.5. Scissors stay at 1, because they were already close. After calibration, knife brightness in the composites goes from 142 to 108, against 119 for real training knives. This gives a new control set, B plus: the same multiplicative blending with calibrated items. It lets us separate the effect of the colour from the effect of the network.");
  tag(s, "MIDTERM", 0.6, 1.33, 0.95, STONE);
  T(s, "Lab items used as scanned: brightness 214 against 118 for real knives", 1.65, 1.31, 5.0, 0.3, { fontSize: 12 });
  tag(s, "FINAL", 0.6, 1.72, 0.95, ORANGE);
  T(s, "Each channel raised to a fitted exponent, per class", 1.65, 1.7, 5.0, 0.3, { fontSize: 12, bold: true, color: NAVY });
  img(s, "11_final_presentation/eq_calibration.png", 0.75, 2.15, 4.6, 0.42, "left");
  bullets(s, ["k > 1 makes the item denser (darker); white stays white, so the bag is untouched",
              "Fitted on train-split item pixels only (1-D Wasserstein distance, per channel)",
              "Applied before blending: B → B+ (same pairings, same multiplicative rule)",
              "The fusion networks are now trained on, and towards, calibrated items"], 0.6, 2.72, 6.0, 1.3, 12);
  img(s, "11_final_presentation/calibration_items.jpg", 0.6, 3.98, 6.0, 1.15, "left");
  table(s, ["class", "exponent R / G / B", "distance to real, before → after (R)"],
        [["knife", "3.5 / 2.5 / 2.0", "46.9 → 5.9"], ["wrench", "3.25 / 2.5 / 3.0", "31.9 → 11.5"], ["scissors", "1 / 1 / 1 (already close)", "13.0 (unchanged)"]],
        0.6, 5.2, [1.1, 2.2, 2.7], { rowH: 0.32, fontSize: 11.5, name: "Calibration exponents" });
  img(s, "10_final/calibration_fit.png", 6.9, 1.3, 5.83, 1.7, "left");
  T(s, "Distance between composite and real train item pixels against the exponent; dotted = chosen", 6.9, 2.92, 5.83, 0.3, { fontSize: 11, italic: true });
  const sw = (5.83 - 0.4) / 3;
  stat(s, "142 → 108", "knife brightness in the composite (real train knives: 119)", 6.9, 3.4, sw, PURPLE);
  stat(s, "96 → 48", "wrench brightness in the composite (real: 58)", 6.9 + sw + 0.2, 3.4, sw, PURPLE);
  stat(s, "121 → 172", "knife saturation in the composite (real: 162)", 6.9 + 2 * (sw + 0.2), 3.4, sw, PURPLE);
  callout(s, "Why a separate set B+", "B against B+ isolates the colour calibration; B+ against C3 isolates the network; C3 against D3 isolates the RWSC module. At the midterm, colour and network effects were mixed.", 6.9, 4.75, 5.83, 1.35);
  T(s, "Statistics on 120 pairings per class; real = 200 train instances per class.", 6.9, 6.2, 5.83, 0.3, { fontSize: 11, italic: true });
}

// ----------------------------------------------------------------------------- 9 losses

{
  const s = content("Fix 2: new training losses for the fusion network (v3)",
    "The second change is the loss. At the midterm the total loss had three terms: the luminance loss on seven-by-seven means with weight 30, the correlation-based saturation loss, and reconstruction. The final loss keeps the weight of 30 but changes four things. The luminance loss now uses windows of 1, 3 and 7 pixels, so it constrains individual pixels and the dot pattern is no longer free. The saturation term compares saturation point by point with the target instead of correlating it, which removed the over-saturation: the knife saturation error fell from plus 33 to plus 2 grey levels. A log-gradient term keeps the item's edges and brightness. And a background term holds the bag in place outside the item. We tested ten variants for 6,000 iterations each and chose this one on image gates measured on training-split images only. No test image and no detector result influenced the choice. The picture shows samples of the final network: calibrated item, bag, the calibrated composite, and the network output.");
  tag(s, "MIDTERM", 0.6, 1.36, 0.95, STONE);
  img(s, "11_final_presentation/eq_loss_v2.png", 1.75, 1.3, 3.6, 0.4, "left");
  tag(s, "FINAL", 0.6, 1.92, 0.95, ORANGE);
  img(s, "11_final_presentation/eq_loss_v3.png", 1.75, 1.86, 5.6, 0.4, "left");
  table(s, ["term", "midterm (v2)", "final (v3)", "effect (6,000-iteration tests)"],
        [["Luminance L_LL", "7×7 local means", "windows 1, 3 and 7", "dot pattern gone"],
         ["Saturation", "correlation (scale-free)", "pointwise, to the target", "knife saturation error +33 → +2"],
         ["Edges", "none", "log-gradient term, λ = 10", "brightness error +10 → +4"],
         ["Background", "none", "L1 to the bag, λ = 10", "change to the bag 7.3 → 3.3"],
         ["Item input", "as scanned", "calibrated (Fix 1)", "target = calibrated composite"]],
        0.6, 2.5, [1.55, 1.75, 1.95, 2.3], { leftCols: 4, rowH: 0.44, fontSize: 11.5, name: "Loss terms" });
  bullets(s, ["Ten loss variants, 6,000 iterations each, compared on item statistics and background error",
              "Chosen on train-split image gates only: no test image, no detector result",
              "Mixed precision ruled out as a cause by an fp32 control run",
              "Architecture unchanged (0.67 M parameters); 12,000 iterations, 50 min on one RTX 5070"], 0.6, 5.3, 7.55, 1.55, 12);
  img(s, "10_final/samples/rwsc_v3_iter012000.jpg", 8.45, 1.3, 4.28, 2.86, "right");
  T(s, "Final RWSC-Fusion (v3) on training triplets. Rows: calibrated item, bag, calibrated composite (target), network output", 8.45, 4.2, 4.28, 0.5, { fontSize: 11, italic: true });
  callout(s, "A bias we found on the way", "The luminance loss's ε = 10⁻⁴ pulls dark item pixels brighter. We documented it and kept ε, because the gates were met with it.", 8.45, 4.85, 4.28, 1.5);
}

// ----------------------------------------------------------------------------- 10 images then vs now

{
  const s = content("Synthesis, midterm vs final: same item, bag and position",
    "Here are the same three pairings in all sets. On the left, the midterm: the multiplicative composite B, the RWSC model with its dot pattern and bright, saturated items, and the concat ablation with its coloured outlines. On the right, the final sets: the calibrated composite B plus, RWSC-Fusion v3 and the concat ablation v3. The patterns and outlines are gone, and the items are as dark as PIDray renders metal. C3 and D3 now look almost like B plus, which is expected, because they are trained toward the calibrated composite: C3 differs from B plus by about 5 grey levels inside the item. So the visible defect of the midterm model is fixed. Whether that helps the detector is the next question.");
  img(s, "11_final_presentation/then_vs_now_grid.jpg", 0.6, 1.25, 12.13, 5.0);
  const w3 = (12.13 - 0.4) / 3;
  T(s, [{ text: "Midterm: ", options: { bold: true, color: NAVY } }, { text: "C v2 dotted and too bright, D v2 with coloured outlines; both over-saturated." }], 0.6, 6.32, w3, 0.6, { fontSize: 11.5 });
  T(s, [{ text: "Final: ", options: { bold: true, color: ORANGE } }, { text: "no pattern, no outline; items as dark as PIDray renders metal." }], 0.6 + w3 + 0.2, 6.32, w3, 0.6, { fontSize: 11.5 });
  T(s, [{ text: "C3 ≈ B+ by design: ", options: { bold: true, color: NAVY } }, { text: "5 grey levels apart inside the item, 1.1 in a ring around it." }], 0.6 + 2 * (w3 + 0.2), 6.32, w3, 0.6, { fontSize: 11.5 });
}

// ----------------------------------------------------------------------------- 11 quality then vs now

{
  const s = content("Synthesis quality: midterm vs final",
    "The same improvement in numbers. The charts compare the midterm and the final RWSC model. High-frequency energy inside knives fell from 19.4 to 5.1, bright pixels from 45 to 4.5 percent, and the change to the bag outside the item from 6.1 to 2.0 grey levels, which is at the level the paper reports for its own model, 1.9. The table adds the measures that were missing at the midterm. Background PSNR rose from 28.5 to 37.2 decibels and SSIM from 0.83 to 0.99. The edge-preservation measure Q A B F rose from 0.74 to 0.78. FID improved slightly, and we now have a reference: two disjoint sets of real crops score 13.9, so all our synthetic sets are still about 9 points from real. Two honest notes. The final items are smoother than real ones, 5 against 12 in high-frequency energy, because lab scans are smooth. And of the seven gates, RWSC v3 misses only one condition for wrench and scissors, which the calibrated composite itself also misses.");
  img(s, "11_final_presentation/quality_then_vs_now.png", 0.6, 1.25, 12.13, 2.6);
  table(s, ["measure", "C v2 (midterm)", "D v2 (midterm)", "C3 (final)", "D3 (final)", "reference"],
        [["Bag outside the item: MAE ↓", "6.11", "12.18", "2.02", "3.01", "paper: 1.94"],
         ["Bag outside the item: PSNR (dB) ↑ / SSIM ↑", "28.5 / 0.828", "21.3 / 0.754", "37.2 / 0.988", "34.3 / 0.976", "paper: 39.1 dB"],
         ["Edge preservation Q^AB/F ↑", "0.739", "0.757", "0.778", "0.776", "B: 0.803"],
         ["FID ↓ (item crops vs real train crops)", "23.60", "24.69", "22.97", "23.04", "real vs real: 13.93"],
         ["Visual check of sample grids", "dot pattern", "outlines", "pass", "pass", ""],
         ["Train-split image gates met", "2 of 7", "2 of 7", "6 of 7*", "5 of 7*", "fixed in advance"]],
        0.6, 3.98, [3.55, 1.6, 1.6, 1.6, 1.6, 2.18], { emph: [[0, 3], [1, 3], [2, 3], [3, 3]], rowH: 0.34, fontSize: 11.5, name: "Synthesis quality" });
  T(s, "* The “no further from real than B” condition fails for wrench and scissors, also for the calibrated composite itself (scissors by 0.04 grey levels); D3 also misses the background gate by 0.15. New since the midterm: SSIM, Q^AB/F, the real-vs-real reference and the gates.", 0.6, 6.5, 12.13, 0.5, { fontSize: 10.5, italic: true });
}

// ----------------------------------------------------------------------------- 12 protocol

{
  const s = content("Evaluation protocol: from one run to three seeds",
    "The detector setup is unchanged: YOLO26s, 640 pixels, 50 epochs, no early stopping, no hue augmentation because hue encodes material, and JPEG augmentation on every training image. What changed is how we compare. At the midterm each experiment was trained once, and we used a rule of thumb that differences under 0.02 are noise. Now every condition is trained with seeds 0, 1 and 2: 24 detector runs in the final comparison, about 100 minutes each. We report mean and standard deviation and use one fixed reading rule: a difference between two conditions is called supported only if their three-seed ranges do not overlap. This rule is coarse, and we say so: two identical conditions would pass it by chance in one of ten comparisons. After every run an automatic check verifies the logs, the image counts and three canary values, and stops the queue on failure. It caught one failed launch; the run was repeated.");
  table(s, ["setting (unchanged)", "value"],
        [["model", "YOLO26s, COCO-pretrained (Ultralytics 8.4.175)"], ["training", "640 px · 50 epochs · batch 16 · no early stopping"],
         ["checkpoint", "best validation mAP50-95"], ["augmentation", "no hue shift; saturation ±30 %, brightness ±40 %; JPEG q 60–95"],
         ["training data", "A: 11,650 real · others: + 3,000 synthetic"], ["test sets (real)", "easy 9,482 · hard 3,733 · hidden 5,005 images"],
         ["metric", "mAP50-95 (also mAP50, precision, recall)"]],
        0.6, 1.4, [1.9, 4.2], { leftCols: 2, rowH: 0.4, fontSize: 11.5, name: "Detector settings" });
  note(s, "Why the settings stay fixed", "Only the training images and the seed differ between runs, so a difference between conditions can only come from the synthetic images or from chance.", 0.6, 4.85, 6.1, 1.1);
  T(s, "Detector seeds 0–2 change the training order and augmentation; the synthetic images stay the same.", 0.6, 6.1, 6.1, 0.5, { fontSize: 11, italic: true });
  const x = 7.0, w = 5.73;
  tag(s, "MIDTERM", x, 1.4, 0.95, STONE);
  tag(s, "FINAL", x + 3.0, 1.4, 0.95, ORANGE);
  [["4 runs", "24 runs", "detector runs in the comparison"], ["1 seed", "3 seeds", "per condition (8 conditions)"],
   ["“< 0.02 is noise”", "range rule", "how a difference is read"]].forEach(([a, b, c], i) => {
    const y = 1.8 + 0.92 * i;
    box(s, x, y, w, 0.8);
    T(s, a, x + 0.2, y + 0.08, 2.5, 0.4, { fontSize: 19, bold: true, color: STONE, valign: "middle" });
    T(s, "→", x + 2.45, y + 0.08, 0.45, 0.4, { fontSize: 19, bold: true, color: NAVY, valign: "middle", align: "center" });
    T(s, b, x + 3.0, y + 0.08, 2.6, 0.4, { fontSize: 19, bold: true, color: ORANGE, valign: "middle" });
    T(s, c, x + 0.2, y + 0.5, w - 0.4, 0.26, { fontSize: 11 });
  });
  callout(s, "Reading rule, stated with every comparison", "A difference is “supported” only if the three-seed ranges (minimum to maximum) of the two conditions do not overlap; otherwise it is “inconclusive”. Two identical conditions pass this rule by chance in 10 % of comparisons, so single supported cells are weak evidence.", x, 4.6, w, 1.45);
  T(s, "Automatic check after every run: 50 epochs, image counts, validation mAP 0.87–0.90, wrench ≥ 0.90, seeds within 0.04 of seed 0. One failed launch caught and rerun.", x, 6.15, w, 0.75, { fontSize: 11, italic: true });
}

// ----------------------------------------------------------------------------- 13 main result

{
  const s = content("Results: synthetic data helps, and the fixed RWSC-Fusion now ties B",
    "The main result. Pale hatched bars are the midterm, one seed; solid bars are the final mean over three seeds, with the seed range as a whisker. First, every synthetic set is above the real-only baseline on the easy and hard test sets, with non-overlapping seed ranges: plus 0.05 to 0.07 on easy and plus 0.01 to 0.02 on hard. That confirms the midterm finding with three seeds. Second, the learned fusion closed its gap. At the midterm C was 0.047 below B on the easy set. Now C3 is at 0.769 against 0.767 for B: a tie. No cell of B against C3 is supported. C3 is 0.038 above the midterm C. Part of B's midterm lead was also luck: its seed 0, the midterm run, is its best seed. Third, on the hidden test set nothing is conclusive: the seed spread of the baseline alone covers every condition. The new calibrated set B plus and the ablation D3 sit slightly below B and C3; the next slides look at that.");
  img(s, "11_final_presentation/then_vs_now_detection_all.png", 0.6, 1.25, 12.13, 3.55);
  const cw = (12.13 - 4 * 0.2) / 5;
  [["A", STONE, "Baseline", "0.713 → 0.704 ± 0.010", "Seed 0 was the midterm run; three seeds span 0.693–0.713."],
   ["B", BLUE, "+ multiplicative", "0.778 → 0.767 ± 0.013", "The midterm run was B’s best seed (0.753–0.778)."],
   ["B+", PURPLE, "+ calibrated (new)", "0.752 ± 0.005", "Above A, but not above B: the calibration does not help."],
   ["C", ORANGE, "+ RWSC-Fusion", "0.731 → 0.769 ± 0.009", "Gap to B: −0.047 at the midterm, +0.002 now. A tie."],
   ["D", GREEN, "+ concat ablation", "0.752 → 0.751 ± 0.010", "Unchanged in the mean; no longer ahead of C."]].forEach(([l, col, h, v, d], i) => {
    const x = 0.6 + (cw + 0.2) * i;
    box(s, x, 4.98, cw, 1.8);
    circle(s, l, x + 0.14, 5.08, 0.46, col, l.length > 1 ? 13 : 17);
    T(s, h, x + 0.7, 5.08, cw - 0.8, 0.46, { fontSize: 12.5, bold: true, color: NAVY, valign: "middle" });
    T(s, v, x + 0.14, 5.62, cw - 0.28, 0.34, { fontSize: 14.5, bold: true, color: NAVY, valign: "middle" });
    T(s, d, x + 0.14, 5.98, cw - 0.28, 0.85, { fontSize: 11 });
  });
  T(s, "test_easy mAP50-95, midterm → final (mean ± std over seeds 0–2)", 7.9, 4.72, 4.83, 0.22, { fontSize: 10, italic: true, align: "right" });
}

// ----------------------------------------------------------------------------- 14 knives

{
  const s = content("Knives: still where the gain is, now for the learned fusion too",
    "As at the midterm, almost all of the gain is in knives. Over three seeds, knife mAP on the easy test set rises from 0.31 for the baseline to 0.49 with B, and now also to 0.49 with the fixed RWSC-Fusion; at the midterm the RWSC model reached only 0.38. Counting real test knives in the seed-0 runs: of 928 knives on the easy set, the baseline finds 440, B finds 652, the midterm RWSC model 508 and the final one 608. Knives mistaken for scissors fall from 112 to 39. The reason is the same as before: the test sets contain many long, thin kitchen blades that PIDray's training split mostly lacks, and our lab knives supply exactly those shapes. Wrenches are above 0.9 everywhere and scissors move by one or two points. One worry from the midterm is resolved: the drop of scissors on the hidden set that we saw with one seed is within seed variation.");
  const sw = (12.13 - 0.6) / 4;
  stat(s, "0.308 → 0.490", "knife mAP50-95 on test_easy, A → B (3 seeds; midterm, 1 seed: 0.339 → 0.521)", 0.6, 1.3, sw, BLUE);
  stat(s, "0.384 → 0.489", "knife mAP50-95 on test_easy with RWSC-Fusion, midterm C → final C3", 0.6 + (sw + 0.2), 1.3, sw, ORANGE);
  stat(s, "508 → 608", "of 928 real test_easy knives detected, midterm C → final C3 (A: 440, B: 652)", 0.6 + 2 * (sw + 0.2), 1.3, sw, ORANGE);
  stat(s, "112 → 39", "test_easy knives mistaken for scissors, A → C3 (B: 48)", 0.6 + 3 * (sw + 0.2), 1.3, sw, ORANGE);
  img(s, "11_final_presentation/then_vs_now_detection_knife.png", 0.6, 2.5, 8.2, 2.45, "left");
  img(s, "08_qualitative_detections/knife_crops_train_vs_test.jpg", 9.0, 2.6, 3.73, 1.75, "right");
  T(s, "Random knife crops: PIDray train vs easy / hard / hidden test", 9.0, 3.8, 3.73, 0.5, { fontSize: 11, italic: true });
  const w3 = (12.13 - 0.4) / 3;
  note(s, "Why synthetic knives help (unchanged)", "The test sets contain long, thin kitchen blades that PIDray train mostly lacks; our lab knives supply those shapes.", 0.6, 5.15, w3, 1.25);
  note(s, "Other classes", "Wrench stays at 0.91–0.95 in every condition; scissors gain 0.01–0.02 on easy and hard.", 0.6 + w3 + 0.2, 5.15, w3, 1.25);
  note(s, "Midterm worry resolved", "The scissors drop on test_hidden seen with one seed is within seed variation (A 0.564 ± 0.022; B 0.579; C3 0.571).", 0.6 + 2 * (w3 + 0.2), 5.15, w3, 1.25);
  T(s, "Knife counts: best prediction per real knife (IoU ≥ 0.5, score ≥ 0.25), seed-0 runs.", 0.6, 6.52, 12.13, 0.3, { fontSize: 11, italic: true });
}

// ----------------------------------------------------------------------------- 15 controls

{
  const s = content("Controls: what did not help, and one result we withdrew",
    "This slide is the honest part. First, the calibration. B plus is not above B anywhere, and for knives on the easy set it is lower, 0.443 against 0.490. A look at the test images after all decisions were final suggests why: real knives are rendered differently in every split. Their mean brightness is 119 in the training split, 182 on the easy test set, 133 on hard and 83 on hidden. We calibrated toward the training split, as the leakage rule requires, and that moved the lab knives away from the easy test set. Second, the first RWSC generator scored above B plus and above the ablation D3 on the easy set, and our rule called that supported. So we trained the same generator a second time with another seed. It reached 0.757 instead of 0.769, and is not distinguishable from B plus or D3. We therefore withdrew the claim: neither the network nor the RWSC module is shown to improve detection. Third, removing edge attention changed nothing. A noise-matched composite had the best FID of all sets but no supported gain. An adversarial term failed the image gates twice and was dropped.");
  img(s, "10_final/seeds_mAP50-95_optional_all.png", 0.6, 1.25, 6.3, 2.87, "left");
  T(s, "B+, C3, D3 next to the second generator instance (C3-g1), no edge attention (E) and the noise-matched composite (F)", 0.6, 4.13, 6.3, 0.45, { fontSize: 11, italic: true });
  img(s, "11_final_presentation/knife_value_by_split.png", 7.15, 1.25, 5.58, 2.87, "left");
  T(s, "Reporting only: computed after every generator decision was final", 7.15, 4.13, 5.58, 0.3, { fontSize: 11, italic: true });
  const rows = [["Calibration (B vs B+)", "No gain; knives on test_easy lower (0.490 → 0.443, supported). Calibrating to the train split moved lab knives away from test_easy."],
                ["Second generator instance", "Same settings, other seed: 0.769 → 0.757 on test_easy. C3’s lead over B+ and D3 is within generator-to-generator variation: withdrawn."],
                ["RWSC module (C3 vs D3)", "Not shown to help detection. It does preserve the bag better (MAE 2.0 vs 3.0)."],
                ["No edge attention (E)", "No measurable effect on images or detector (0.756 ± 0.003)."],
                ["Noise-matched composite (F)", "Best FID of all sets (22.02) but no supported gain (0.763 ± 0.019)."],
                ["Adversarial style term", "Failed the image gates in two attempts; dropped, no detector run."]];
  const cw = (12.13 - 0.4) / 3;
  rows.forEach(([h, d], i) => {
    const x = 0.6 + (cw + 0.2) * (i % 3), y = 4.68 + 1.14 * Math.floor(i / 3);
    box(s, x, y, cw, 1.04);
    T(s, h, x + 0.18, y + 0.07, cw - 0.36, 0.27, { fontSize: 12.5, bold: true, color: i < 3 ? ORANGE : NAVY });
    T(s, d, x + 0.18, y + 0.35, cw - 0.36, 0.66, { fontSize: 10.5 });
  });
}

// ----------------------------------------------------------------------------- 16 analyses

{
  const s = content("New analyses by class, overlap, scale and location",
    "These are the analyses the brief asks for that were missing at the midterm. We binned all 3,000 samples by class, by how dense the bag is under the item, by item size, and by whether the item is in the inner or outer half of the bag. The upper chart is edge preservation, the lower one is high-frequency energy inside the item. Edge preservation falls with overlap density for every method: for C3 from 0.81 in the lowest third to 0.74 in the highest, simply because a dense bag hides the item's edges. Size and location change it by at most 0.014. The midterm RWSC model, the green bars, shows its dot pattern in every bin, so it was a property of the model and not of particular images; the final models stay within half a grey level of the calibrated composite everywhere. The last point is a caution. FID and the other image measures were good at detecting defects, but they do not predict the detection ranking: sets with the same image statistics, even two instances of the same generator, gave detectors that differ by 0.01.");
  img(s, "10_final/fusion_metrics_by_bin.png", 0.6, 1.25, 7.3, 3.7, "left");
  T(s, "Q^AB/F (top) and high-frequency energy inside the item (bottom) per bin, for B, B+, C v2, D v2, C3, D3", 0.6, 4.97, 7.3, 0.3, { fontSize: 11, italic: true });
  tag(s, "MIDTERM", 8.2, 1.3, 0.95, STONE);
  T(s, "per class only; FID without a reference", 9.25, 1.28, 3.48, 0.3, { fontSize: 12 });
  tag(s, "FINAL", 8.2, 1.68, 0.95, ORANGE);
  T(s, "four binnings, six sets, five measures", 9.25, 1.66, 3.48, 0.3, { fontSize: 12, bold: true, color: NAVY });
  [["Overlap matters most", "Q^AB/F falls with overlap density for every method (C3: 0.812 low → 0.742 high)."],
   ["Scale and location barely matter", "Item size and inner / outer position change Q^AB/F by at most 0.014."],
   ["The midterm pattern was everywhere", "C v2: high-frequency energy 14–17 in every bin; v3 stays within 0.5 of B+."]].forEach(([h, d], i) => {
    note(s, h, d, 8.2, 2.1 + 0.98 * i, 4.53, 0.88, { fontSize: 11.5 });
  });
  const hw = (12.13 - 0.2) / 2;
  callout(s, "Realism against a reference", "FID of item crops: B 22.69, B+ 23.00, C3 22.97, D3 23.04; two disjoint real sets: 13.93. All synthetic sets are about 9 points from real and within 0.35 of each other.", 0.6, 5.42, hw, 1.4);
  callout(s, "Image measures find defects; they do not rank methods", "They exposed the midterm dot pattern, and fixing it moved detection by 0.02–0.04. Below that, sets with the same image statistics still gave detectors that differ by about 0.01.", 0.6 + hw + 0.2, 5.42, hw, 1.4);
}

// ----------------------------------------------------------------------------- 17 requirements and limits

{
  const s = content("Project requirements and limitations: midterm vs final",
    "Against the project brief. At the midterm, the second ablation, SSIM and edge-based metrics, the analysis by location, scale and overlap, and repeated seeds were all listed as planned. All of them are done. Reproducibility also improved: every result has a script, a config, a seed and a command in one ordered list, every run keeps its settings and logs, and fifteen notebooks explain the code in pipeline order. The limitations that remain are on the right. We have few physical items, which are views of three or four knives and a few scissors and wrenches. The lab scans are JPEG. Three seeds are a coarse instrument, and the generator-to-generator variation we measured, 0.012, is as large as the differences between the calibrated conditions; the ablation generator was trained once. Each synthetic image has one clean item, which does not model the hidden test set. And the test sets are rendered differently from the training split, so a style target fitted on training data is not the style of the test data.");
  table(s, ["Requirement (brief)", "Midterm", "Final"],
        [["RWSC-Fusion, baseline, ablation", "done; second ablation planned", "done: concat, no edge attention, second instance"],
         ["Realism: FID / KID, PSNR, qualitative", "done, no reference", "done, with real-vs-real reference"],
         ["Realism: SSIM, edge-based fusion metrics", "planned", "done: SSIM, Q^AB/F, edge intensity"],
         ["Analysis by class, location, scale, overlap", "class only", "done for all four"],
         ["Detector: real vs real + synthetic", "A–D, one seed", "5 conditions × 3 seeds, mean ± std"],
         ["Split discipline, no leakage", "kept", "kept; no test-informed change"],
         ["Reproducibility", "configs, seeds, pairing file", "+ command list, per-job checks, 15 notebooks"]],
        0.6, 1.4, [3.05, 2.05, 2.3], { leftCols: 3, rowH: 0.52, fontSize: 11, name: "Requirements" });
  T(s, "Remaining limitations", 8.3, 1.33, 4.43, 0.4, { fontSize: 18, bold: true, color: NAVY });
  [["Few physical items", "44 views of a handful of objects; claims cover these items, not unseen designs."],
   ["JPEG-only lab scans", "Handled with PNG derivatives, soft edges and JPEG augmentation; items are smoother than real ones."],
   ["Three seeds, coarse rule", "10 % chance rate; generator variation (0.012) measured for RWSC only, concat trained once."],
   ["One clean item per image", "No occlusion or concealment: nothing is conclusive on test_hidden."],
   ["Style target = train split", "PIDray’s test sets are rendered differently from its train split."]].forEach(([h, d], i) => {
    const y = 1.9 + 0.97 * i;
    circle(s, String(i + 1), 8.3, y + 0.05, 0.4, ORANGE, 12.5);
    T(s, h, 8.85, y, 3.88, 0.28, { fontSize: 13.5, bold: true, color: NAVY });
    T(s, d, 8.85, y + 0.3, 3.88, 0.6, { fontSize: 11.5 });
  });
  T(s, "Bags and all real images come from PIDray instead of lab baggage scans, as approved by the instructor.", 0.6, 5.75, 7.4, 0.3, { fontSize: 11, italic: true });
  callout(s, null, [{ text: "Answer to the midterm question: ", options: { bold: true, color: GOLD } },
                    { text: "yes, a correctly trained RWSC-Fusion closes the gap to multiplicative TIP. It does not go beyond it.", options: { bold: true } }], 0.6, 6.12, 7.4, 0.78, { fontSize: 13 });
}

// ----------------------------------------------------------------------------- 18 closing

{
  const s = pres.addSlide({ masterName: "DARK" });
  T(s, "Thank you. Questions?", 0.6, 0.55, 7.6, 0.9, { fontSize: 40, bold: true, color: WHITE, valign: "middle" });
  T(s, "Key findings, midterm → final", 0.6, 1.6, 7.6, 0.35, { fontSize: 14, bold: true, color: GOLD });
  [["Synthetic data helps on real test images: confirmed", "One seed → three seeds: test_easy 0.704 → 0.767 (B) and 0.769 (C3); all sets beat A on easy and hard."],
   ["The gain is mostly on knives", "Knife mAP50-95 on test_easy 0.308 → 0.49, now with the learned fusion as well (midterm: 0.384)."],
   ["The learned fusion’s deficit was our defect, not the method", "After fixing the losses, RWSC-Fusion ties the simple composite (midterm: B > D > C)."],
   ["Calibration, the RWSC module and edge attention did not improve detection", "A lead of C3 over B+ and D3 did not repeat with a second generator instance."],
   ["Image realism measures find defects but do not rank methods", "Nothing is conclusive on test_hidden."]].forEach(([h, d], i) => {
    const y = 2.1 + 0.9 * i;
    circle(s, String(i + 1), 0.6, y + 0.08, 0.5, ORANGE, 15);
    T(s, h, 1.35, y, 6.6, 0.32, { fontSize: 15, bold: true, color: WHITE });
    T(s, d, 1.35, y + 0.34, 6.6, 0.5, { fontSize: 12, color: WHITE });
  });
  T(s, "Mohammad Mohammad · Osama Hussein · Damjan Veljanoski", 0.6, 6.75, 7.6, 0.35, { fontSize: 13, color: GOLD });
  img(s, "11_final_presentation/closing_midterm_c.jpg", 8.35, 1.6, 2.1, 2.1);
  img(s, "11_final_presentation/closing_final_c.jpg", 10.63, 1.6, 2.1, 2.1);
  T(s, "RWSC-Fusion, midterm", 8.35, 3.75, 2.1, 0.3, { fontSize: 11, color: WHITE, align: "center" });
  T(s, "RWSC-Fusion, final", 10.63, 3.75, 2.1, 0.3, { fontSize: 11, color: WHITE, align: "center" });
  [["0.731 → 0.769", "RWSC-Fusion, test_easy mAP50-95"], ["6.1 → 2.0", "grey levels of change to the bag"],
   ["4 → 24", "detector runs in the comparison"]].forEach(([b, c], i) => {
    const y = 4.3 + 0.82 * i;
    T(s, b, 8.35, y, 4.38, 0.42, { fontSize: 22, bold: true, color: GOLD, valign: "middle" });
    T(s, c, 8.35, y + 0.43, 4.38, 0.28, { fontSize: 11.5, color: WHITE });
  });
  s.addNotes("To summarise, midterm against final. One: synthetic data helps on real test images; this is now confirmed over three seeds on the easy and hard test sets. Two: the gain is mostly on knives, and now the learned fusion delivers it as well. Three: the midterm deficit of our RWSC-Fusion came from a defect in our loss functions, not from learned fusion as such; with the fixed losses it ties the simple multiplicative composite, but it does not beat it. Four: the item calibration, the RWSC module and edge attention did not improve detection, and an apparent lead of the fusion network did not repeat when we trained the generator a second time. Five: image realism measures are useful for finding defects, but they do not rank methods, and nothing is conclusive on the hidden test set. Thank you; we are happy to take questions.");
}

// ----------------------------------------------------------------------------- write

/** pptxgenjs writes Office's default colours into the theme; replace them with THEME. */
async function applyTheme(file) {
  const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const part = "ppt/theme/theme1.xml";
  const slots = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
  const scheme = `<a:clrScheme name="${THEME.name}">` + slots.map((k) => `<a:${k}><a:srgbClr val="${THEME.colors[k]}"/></a:${k}>`).join("") + "</a:clrScheme>";
  const xml = (await zip.file(part).async("string"))
    .replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, () => scheme)
    .replace(/(<a:(?:theme|fontScheme)\b[^>]*?\bname=")[^"]*"/g, (_, head) => `${head}${THEME.name}"`);
  if (!xml.includes(scheme)) throw new Error("theme part has no colour scheme to replace");
  zip.file(part, xml);
  for (const name of Object.keys(zip.files)) {
    if (zip.files[name].dir) { delete zip.files[name]; continue; }
    if (!name.endsWith(".xml")) continue;
    const bad = (await zip.file(name).async("string")).match(/<a:srgbClr val="((?![0-9A-Fa-f]{6}")[^"]*)"/);
    if (bad) throw new Error(`${name}: "${bad[1]}" is not a hex colour (a scheme colour was passed to a hex-only option)`);
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

(async () => {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT);
  console.log(`wrote ${path.relative(ROOT, OUT)} (${pres.slides.length} slides)`);
})().catch((e) => { console.error(e.message); process.exit(1); });
