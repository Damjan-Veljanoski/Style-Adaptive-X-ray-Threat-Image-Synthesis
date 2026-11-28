# 12. Open items and next steps

State on 2026-11-23, after the final experiments. Final deliverables are due **2026-12-01**.

## Done

| item | state |
|---|---|
| Experiments A, B, B+, C3, D3 with seeds 0–2 | done (15 runs; `07_results.md` 7.0) |
| Second RWSC generator instance and optional conditions E, F with seeds 0–2 | done (9 runs; `07_results.md` 7.0.9) |
| First-version C v2 and D v2 | kept as one-seed historical results |
| RWSC-Fusion fixed (v3 losses, calibrated items) | done (D-024; gates in `07_results.md` 7.0.6) |
| Synthesis metrics and analysis by class, overlap, scale and location | done (`07_results.md` 7.0.5) |
| Figures and tables | done (`report_assets/10_final/`, `09_tables/final_*`) |
| Reproduction list | done (`11_reproduce.md`, section 7) |
| Midterm report and slides | done 2026-10-30 / 2026-11-04 |

## For the team: the final deliverables

- **Written 2026-11-28, for the team to review (branch `worktree-final-deliverables`):** the final report `docs/report/final_report.docx` / `.pdf` (8 pages) and the final deck `docs/presentation/xray_tip_final_presentation.pptx` (18 slides, midterm against final). Edit the text in `scripts/make_final_report.py` and `scripts/make_final_presentation.js`, then regenerate.
- **8-page IEEE report.** Source material: `08_interpretation.md` 8.0 (including a one-paragraph summary), `07_results.md` 7.0, `report_assets/10_final/`. State the reading rule and its 10% chance rate wherever conditions are compared (L-021).
- **Final presentation** and **demo video**.
- **Clean code release.** Nothing was committed or pushed during the final experiments: the working tree holds all changes for the team to review and commit.

## Decisions the team still needs to confirm

Listed under Pending decisions in `docs/decisions.md`:

1. λ_LL = 30 and the other deviations from the paper's losses (D-024, L-013, L-016): confirm the wording for the report.
2. Item zoom limit (1.5×), development OS, rescans, scan 7, the expanded PIDray release: unchanged since the midterm.
3. More item variety (the unlabelled edge-on knives and wrench scans) needs new hand-drawn labels, so it was not done.

## Open questions the results raise

- **Was C3 really above B+ and D3 on test_easy?** No: a second instance of the RWSC generator (generator seed 1) gave 0.757 ± 0.004 against 0.769 ± 0.009 for the first, not distinguishable from B+ or D3 (`08_interpretation.md` 8.0, points 4 and 5). The concat generator was trained once; a second instance of it would complete the picture.
- **Why does the calibration cost knife accuracy on test_easy?** Likely answer (reporting-only analysis of 2026-11-22, `runs/analysis/item_stats_by_split.md`): real knives in test_easy are much paler than in the train split (mean value 182 against 119), so calibrating to the train split moved the lab knives the wrong way for that test set. Not a controlled test; a calibration fitted per target scanner would be the experiment, and it needs target-domain data that the leakage rule keeps out.
- **test_hidden:** no method gives a conclusive gain. Its items are hidden deliberately; single clean insertions do not model that.
- **Generator variance:** measured for the RWSC generator only (two instances); 0.012 on test_easy in the mean, as large as the differences between the calibrated conditions.

## Optional items of the final-push brief

All three were done (`07_results.md` 7.0.9): the no-edge-attention ablation (no effect on images or detector), a noise-matched composite (best FID, no supported detector gain) and an adversarial style term (failed the image gates twice and was dropped, L-022). A second instance of the RWSC generator was added to measure generator-to-generator variation.
