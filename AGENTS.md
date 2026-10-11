# AGENTS.md

Instructions for AI coding agents working in this repository. Read this file fully before starting any task.

## Project

ECCE 735 (Advanced Computer Vision Paradigms), Fall 2026, Project 3: **Style-Adaptive X-ray Threat Image Synthesis**. Three-person team.

Goal: insert lab-scanned isolated threat items into benign X-ray baggage images with a learned, style-adaptive fusion model, automatically generate detection labels, and test whether the synthetic images improve a prohibited-item detector on **real** X-ray test images.

Pipeline:

```
lab isolated item (JPEG) + instance mask
        + PIDray benign bag (train split)
        -> RWSC-Fusion (or a simple compositing baseline)
        -> synthetic image + automatic YOLO labels
        -> detector training (real + synthetic) -> evaluation on real PIDray test sets
```

Key dates: midterm report/presentation **2026-10-28** (team target 2026-10-26, experiments frozen 2026-10-24); all final deliverables **2026-11-25**.

## Where things are

| Path | Contents |
|---|---|
| `Data Aug Project/` | **Raw lab scans. Read-only. Never modify, rename, re-save or delete.** |
| `docs/ECCE735_Course_Projects_Fall-2026.docx` | Course brief (Project 3 section is the specification) |
| `docs/*.pdf` | Reference papers: RWSC-Fusion (CVPR 2023), Meta-TIP (TIP 2025), PIDray (IJCV 2023) |
| `docs/Project_3_Discussion_Summary.md` | Background analysis of the data routes (snapshot; the logs below are now authoritative) |
| `docs/decisions.md` | Decision log (D-xxx) |
| `docs/limitations.md` | Limitations log (L-xxx) |
| `docs/progress.md` | Progress log and milestone tables |
| `docs/week*.md` | Weekly plans with per-item status. When a weekly item is finished, update its Status there as well as logging it in `progress.md`. |

Before making a non-trivial change, read `docs/decisions.md` so you don't contradict a decision that has already been made.

## Fixed project facts

These are settled. Do not change them without the user's say-so; see `docs/decisions.md` for the reasoning.

- **Route (D-001):** lab scans provide only isolated threats. PIDray provides benign backgrounds and all real train/val/test images. No lab baggage collection.
- **Classes (D-002):** `0 = knife`, `1 = wrench`, `2 = scissors`. Pliers are out of scope.
- **Method (D-003):** RWSC-Fusion, starting at 256×256.
- **Task (D-004):** multi-class object detection. Benign images have no labels.
- **Splits (D-005):** PIDray official test sets (easy/hard/hidden) are for final evaluation only. Validation is carved from PIDray train. Synthesis uses train-split backgrounds only. Never let validation or test images into synthesis or generator training.
- **Experiments (D-006):** A = real only, B = + simple composites, C = + RWSC-Fusion, D = + RWSC ablation. The detector configuration, augmentation and budget must be identical across A–D, and synthetic counts, pairings and class balance matched across B–D.
- **JPEG handling (D-008):** decode lab JPEGs once and save every derived file as PNG; erode or feather masks; apply JPEG-compression augmentation to all training images; no deblocking or denoising of lab scans.
- **Compute (D-009):** one shared RTX 5070 (12 GB). Needs a PyTorch build for CUDA 12.8 or newer.

## Working rules

- Never commit datasets, model checkpoints or large generated outputs (PIDray, synthetic sets, `runs/`, `*.pt`). Add them to `.gitignore` when you create them.
- Make every script reproducible: fixed seeds, paths and hyperparameters in config files rather than hard-coded, and a command that reproduces each result. The brief grades reproducibility.
- Never invent results, metrics or file contents. If a number has not been measured, say so.

## Keeping the project logs up to date (required)

The three logs in `docs/` are the source material for the report and presentation. Keep them current as you work, **without waiting to be asked**. Update them in the same turn the event happens, and tell the user in one line which entry you added (e.g., "Logged L-009 in docs/limitations.md").

### When to write

| Event | File | What to write |
|---|---|---|
| The user or team **decides** something (method, setting, data rule, scope, tool, schedule) | `docs/decisions.md` | New `D-xxx` entry: decision, reason, alternatives, consequences |
| You **recommend** something the user has not confirmed | `docs/decisions.md` | Add it under **Pending decisions** only, never as a D-entry. Move it to a D-entry once the user confirms. |
| You hit a **limitation**: data problem, constraint, missing resource, method weakness, deviation from a paper or the brief, a compromise forced by compute or time | `docs/limitations.md` | New `L-xxx` entry with evidence, impact, mitigation and status |
| A limitation's mitigation is implemented or the problem goes away | `docs/limitations.md` | Update that entry's **Status** and **Mitigation**; do not delete it |
| **Progress**: a script/pipeline stage works, a dataset is prepared, a training run finishes, a metric is measured, a figure is produced, or an attempt fails | `docs/progress.md` | Dated log entry with concrete numbers and output paths. Update the milestone table status. |

Examples:

- "We'll use YOLO11s at 640 px for 50 epochs": D-entry, and remove it from Pending decisions.
- PIDray download is missing the benign images: L-entry, plus a progress-log line.
- Experiment A finished: progress entry with mAP@0.5, mAP@0.5:0.95, per-class AP, precision and recall for each test subset, the run directory, and the config used.
- RWSC-Fusion had to use batch size 4 instead of the paper's setting because of memory: L-entry (compute) and a D-entry if the team accepts it.

### How to write

- Use the entry format given at the top of each file. Number IDs sequentially: read the file first to find the next free ID.
- Use absolute dates (YYYY-MM-DD), never "today" or "last week".
- Be specific: scan numbers, file paths, metric values, config names. Entries should be usable in the report as they are.
- Cross-link: limitations point to the decisions that mitigate them, and progress entries point to related L- and D-entries.
- Never delete or rewrite history. Supersede decisions with a new entry, and update limitation statuses.
- Record only what actually happened or was actually decided. Your own proposals go under Pending decisions.
- Keep entries short. One fact per bullet. Don't duplicate content between files; link instead.
