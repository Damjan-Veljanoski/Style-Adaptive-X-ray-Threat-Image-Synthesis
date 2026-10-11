# Progress

A dated log of what was done, with concrete results. This feeds the midterm report, final report and presentation. Newest entry at the bottom.

Record only things that actually happened, with numbers and file paths where possible. Planned work goes in **Milestones**, not in the log. Failed attempts and negative results are progress too; record them.

Entry format:

```
## YYYY-MM-DD: <short title>
- What was done
- Results (numbers, paths to outputs, figures)
- Problems found (link L-xxx) and decisions made (link D-xxx)
```

---

## Milestones: midterm (target 2026-10-26, due 2026-10-28)

Experiments freeze on 2026-10-24 (D-010).

| Item | Owner | Status |
|---|---|---|
| PyTorch environment working on the RTX 5070 | | not started |
| PIDray downloaded and unpacked (original `pidray.zip` from Google Drive; expanded release if course staff can provide it, L-009) | Member 1 | in progress |
| Scan manifest (`manifest.csv`) | Member 1 | not started |
| Per-instance masks + white-background cutouts (PNG) | Member 1 | not started |
| PIDray filtered to knife/wrench/scissors, YOLO format, train/val/test splits | Member 3 | not started |
| Detector configuration fixed | Member 3 | not started |
| **Experiment A (real only) trained and evaluated** | Member 3 | not started |
| Simple compositor (alpha + multiplicative TIP) with automatic labels, verified visually | Member 2 | not started |
| Scanner-style comparison figure (lab vs PIDray colors) | Member 1 | not started |
| Experiment B (real + simple composites) *(nice to have)* | Member 2/3 | not started |
| RWSC-Fusion first fused samples *(nice to have)* | Member 2 | not started |
| Midterm report and slides | All | not started |

## Milestones: final (due 2026-11-25)

| Item | Status |
|---|---|
| RWSC-Fusion trained | not started |
| Ablation model(s) for Experiment D | not started |
| Experiments B, C, D trained and evaluated on real test images | not started |
| Synthesis metrics (FID/KID, edge-based measures) and analysis by class, location, scale and overlap | not started |
| Final report (8-page IEEE), presentation, demo video, reproducible code release | not started |

---

## Log

## 2026-09-26: Project route analysis
- Compared three data routes (all lab, public data + Meta-TIP, lab isolated threats + public baggage) and recommended Option 3. Details in `docs/Project_3_Discussion_Summary.md`.

## 2026-10-11: Isolated threat scans collected and reviewed
- 52 isolated-item scans collected on the lab scanner (`Data Aug Project/`, 1440×960 JPEG, items inside an empty bag).
- Approximate inventory from visual review, to be confirmed in the manifest:
  - Knife: ~23 scans (6–7, 9–18, 26, 31–40), at least 3–4 different knives, including edge-on views.
  - Scissors: 13 scans (19–21, 24, 27–30, 41–45), ~20 instances, at least 3 pairs.
  - Wrench: 13 scans (46–58), ~30 instances.
  - Unusable: 8 (empty bag), 23 (artifact), 25 (blank).
- Problems found: L-001, L-004, L-005, L-006.

## 2026-10-11: Route, classes, compute and schedule confirmed
- Professor approved using PIDray in place of lab baggage scans (D-001).
- Classes fixed as knife / wrench / scissors (D-002); RWSC-Fusion selected (D-003).
- JPEG-only constraint identified (L-001) and a handling strategy decided (D-008).
- Compute: one RTX 5070 (D-009). Midterm due 2026-10-28, team target 2026-10-26 (D-010).
- Created the project logs (`docs/decisions.md`, `docs/limitations.md`, `docs/progress.md`) and agent instructions (`AGENTS.md`, `CLAUDE.md`).

## 2026-10-11: PIDray download attempt
- Baidu download of the expanded PIDray release failed. The repo's Google Drive folder has only annotations and model weights, not images (L-009).
- Found the original release on Google Drive: `pidray.zip`, 11 GB, file ID `1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp` (from github.com/bywang2018/security-dataset).

