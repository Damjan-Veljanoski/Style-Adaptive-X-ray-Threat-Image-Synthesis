# 1. The project

## Course and deliverables

- **Course:** COSC 635 (Deep Learning System Design), Fall 2026.
- **Project:** Project 3, *Style-Adaptive X-ray Threat Image Synthesis*.
- **Team:** three people. Planned roles:
  - Member 1: data.
  - Member 2: synthesis.
  - Member 3: detector, evaluation and reproducibility.
- **Specification:** the course brief is in `docs/references/ECCE735_Course_Projects_Fall-2026.docx` (Project 3 section).
- **Deadlines:**
  - Midterm report and presentation: **2026-10-28**. The team target was 2026-10-26, with experiments frozen on 2026-10-24 (D-010, D-014).
  - Final deliverables: **2026-12-01** (extended from 2026-11-25). These are an 8-page IEEE report, a presentation, a demo video and a reproducible code release.

## Problem

AI detectors for prohibited items in baggage X-rays need many annotated images of bags that contain threats. Such images are rare, slow to stage and expensive to label.

**Threat Image Projection (TIP)** scans a threat on its own and then digitally inserts it into ordinary bag scans. The bounding-box label comes for free, because we know where the item was placed.

Naive pasting looks wrong in X-ray images, for three reasons:

- **X-rays are transmissive.** Overlapping objects attenuate each other multiplicatively, so the overlap gets darker and changes colour.
- **Pseudo-colour encodes material.** Orange means organic, blue means metal, green means mixed.
- **Scanners differ in style.** Our lab scanner renders items differently from the scanners PIDray was collected with.

## Research question

> Do synthetic threat images, and in particular *style-adaptive learned fusion* (RWSC-Fusion), improve a prohibited-item detector on **real** X-ray test images?

## Route (D-001)

The brief describes scanning packed bags in the lab. We used a route that the professor approved on 2026-10-11:

- The **lab scanner** provides only **isolated threat items**.
- **PIDray** provides all the benign bag backgrounds for synthesis and all the real detector training, validation and test images.

The alternatives were rejected. Scanning everything in the lab would have meant about 270 scans plus manual annotation. Using public data only would have required extracting threats from cluttered scans, as Meta-TIP does. The background analysis is in `docs/plans/Project_3_Discussion_Summary.md`.

## Classes (D-002)

`0 = knife`, `1 = wrench`, `2 = scissors`. These are the items we physically had, and all three are PIDray categories.

Pliers are out of scope (D-007). Other PIDray classes remain in the images as ordinary bag contents, with their labels dropped.

## Method choice (D-003)

The learned synthesis method is **RWSC-Fusion** (Duan et al., CVPR 2023), used at the paper's 256×256 training resolution.

We chose it over Meta-TIP because our items are clean, isolated scans, which matches RWSC's input. Meta-TIP's extra contribution is extracting threats from cluttered scans, which we don't need.

No official code exists, so we reimplemented RWSC-Fusion from the paper (L-013).

## Task (D-004)

The task is three-class **object detection**: a class and a box for each instance. Benign images have no labels; there is no "no threat" class.

## Experiments (D-006)

The same detector is trained four times; only the training images change.

| Exp | Training data | Question |
|---|---|---|
| A | real PIDray only | baseline |
| B | real + simple composites (multiplicative TIP) | does physics-based pasting help? |
| C | real + RWSC-Fusion composites | does learned style-adaptive fusion help more? (main question) |
| D | real + RWSC ablation (RWSC module replaced by feature concatenation) | is the style-control module what matters? |

B, C and D are matched on several things:

- the same number of synthetic images (3,000);
- the same items, backgrounds, rotations, flips, scales and positions, all fixed by one pairing file;
- the same class balance.

Only the blending method differs between them.

## Reference papers (in `docs/`)

- **RWSC-Fusion** (Duan et al., CVPR 2023): unsupervised colour X-ray image fusion with region-wise style control.
- **Meta-TIP** (Ma et al., IEEE TIP 2025): material-aware, style-adaptive threat image projection.
- **PIDray** (Wang et al., ICCV 2021; Zhang et al., IJCV 2023): the dataset.
