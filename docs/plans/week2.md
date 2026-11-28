# Week 2 plan: Sunday 2026-10-18 to Saturday 2026-10-24

**Goal for the week:** Experiment B (real + simple composites) trained and evaluated; RWSC-Fusion implemented and training, with first fused images; synthesis figures and a report skeleton ready.

Context: all experiments, figures and analysis must be done by Monday 2026-10-26; Tuesday 2026-10-27 is only for the report, slides and rehearsal (D-014). Background in `project_overview.md`.

## Done by Saturday, Oct 24

| # | Deliverable | Owner | Done when | Status |
|---|---|---|---|---|
| 1 | All masks hand-drawn | Member 1 (others help) | All 46 usable scans have a JSON in `data/lab/manual/` (D-012), `python scripts/build_lab_library.py` reports `manual: 46`, and the overview image has been checked. Carry-over from week 1 if not finished. | done: 37 of 46 scans labelled, unlabelled scans dropped (D-016); 44 items |
| 2 | Synthesis protocol decided | All (Member 2 leads) | Logged as a D-entry: number of synthetic images, items per image, placement (inside the bag area), item scale range (matched to PIDray box sizes), rotations, overlap levels, train-only backgrounds. A fixed pairing file (item, background, position, scale, angle) is saved and reused for B, C and D. | done: D-017, `data/synth/pairings.csv` (3,000 samples) |
| 3 | Simple compositor v1 + synthetic set for B | Member 2 | Generates the B images from the pairing file with alpha blending and multiplicative TIP, feathered masks (D-008), and YOLO labels from the transformed masks; 50 random outputs checked with boxes drawn. | done: `data/synth/multiplicative/` (B) and `alpha` for figures; contact sheets checked |
| 4 | Experiment B trained and evaluated | Member 3 | Notebook for B built from the A template (same settings, D-013); run finished; `summary.md` compared with A per class, especially knives (L-012); results logged in `progress.md`. | done: `runs/detect/expB_multiplicative`, test_easy mAP50-95 0.713 → 0.778, knife 0.339 → 0.521 (rerun on pairing file v2, `progress.md` 2026-10-25) |
| 5 | RWSC-Fusion implemented | Member 2 (+ Member 3 after B) | Official code checked (else implemented from the paper): item/mask/bag triplets at 256×256, EA-Dense encoders, RWSC fusion module, decoders, losses (log-luminance, saturation-correlation, reconstruction). It can overfit 8 triplets. | done: `src/xray_tip/rwsc.py` from the paper (no official code, L-013); loss decreases on CPU and GPU checks |
| 6 | RWSC-Fusion v1 trained, first fused images | Member 2 | First full training run (overnight Oct 22–23); fused samples saved for the slides; changes from the paper logged as L- or D-entries. | done: `runs/rwsc/rwsc` (v2, lambda_ll 30 after v1 recoloured images, L-016); samples in `runs/rwsc/rwsc/samples/` |
| 7 | Synthesis figures | Member 1 | (a) Scanner-style comparison: color histograms of lab items vs PIDray items. (b) Side-by-side panel: the same item and bag with alpha / multiplicative / RWSC. (c) FID/KID script ready (synthetic vs real PIDray images). | done: `runs/analysis/style_comparison.png`, `synthesis_side_by_side.jpg`, `fid_kid.csv` |
| 8 | Report skeleton | All | Midterm format and page limit confirmed with the course; outline and figure list written; Data and Method sections drafted from `project_overview.md` and the logs. | drafted: `docs/report/midterm_report_draft.md`; format/page limit still to confirm with the course |
| 9 | Experiment C started *(stretch)* | Member 3 | If item 6 gives reasonable images by Oct 23: RWSC images generated with the same pairing file as B, and C training started by Oct 24. | done: `runs/detect/expC_rwsc`; test_easy mAP50-95 0.731 (A 0.713, B 0.778; pairing file v2) |

## Day by day

### Sun–Mon (Oct 18–19): decide and finish the inputs
- Finish the masks (item 1).
- Decide the synthesis protocol together (item 2) and write the pairing file.
- Member 2 checks for official RWSC-Fusion code and starts the data loader.

### Tue–Wed (Oct 20–21): Experiment B
- Generate the B images and check them visually (item 3).
- Train Experiment B (about 1.5 h). Use the GPU during the day for B and overnight for RWSC.
- Compare B with A per class; log the result.

### Thu–Fri (Oct 22–23): RWSC-Fusion
- Overfit test on 8 triplets, then the first full training run overnight.
- Save fused samples; build the side-by-side figure (item 7b).

### Sat (Oct 24): figures, report skeleton, stretch goal
- FID/KID numbers for the composites (and RWSC samples, if ready).
- Report skeleton and draft sections (item 8).
- If RWSC images look reasonable: start Experiment C (item 9).
- 30-minute team sync; update `progress.md`, `decisions.md`, `limitations.md`.

## Decisions needed this week
- Synthesis protocol (item 2).
- Which simple method is "B": multiplicative TIP (closer to X-ray physics; suggested), alpha blending, or a 50/50 mix. Whatever is chosen, B and C must use the same pairings.
- RWSC-Fusion training budget on the 5070 (number of triplets, epochs), and any change from the paper.

## Not this week
- Experiment D (RWSC ablation): after the midterm.
- Full RWSC training and final synthesis metrics: after the midterm.

## Risks
| Risk | Response |
|---|---|
| RWSC-Fusion takes longer to implement than planned | The midterm shows the architecture, the training status and early samples; Experiment C moves after the midterm. B is the must-have result. |
| Masks not finished by Oct 18 | Split the remaining scans across all three members; the build script falls back to automatic masks per scan, but B should use hand-drawn masks only. |
| GPU contention (B and RWSC training) | Detector runs during the day, RWSC overnight; keep a shared note of who uses the GPU when. |
