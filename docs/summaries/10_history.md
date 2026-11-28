# 10. History: what happened, in order

Details for each step are in `docs/progress.md`.

## 2026-09-26 to 2026-10-11: setup

- **Route analysis.** Three data routes were compared, and the route "lab isolated threats + PIDray" was recommended. The professor approved it on 2026-10-11 (D-001).
- **Lab scans.** 52 isolated-item scans were collected and reviewed (L-001, L-004–L-006).
- **Fixed decisions:** classes, method, JPEG handling, compute, schedule and detector settings (D-002–D-014).
- **PIDray.** The expanded release could not be downloaded; the original release was downloaded instead and converted to three-class YOLO (L-009).
- **Experiment A** (real only) was trained and evaluated:
  - test mAP50-95 0.713 / 0.752 / 0.598;
  - the knife gap was discovered (L-012).
- **Masks.** The first automatic masks (`lab_masks.py`) were judged inaccurate (L-010). The team switched to hand-drawn polygons in X-AnyLabeling (D-012).

## 2026-10-12 to 2026-10-13

- An environment was recreated on a Mac (no CUDA). Training stays on the Windows RTX 5070 machine.
- The manual scan copies were renamed `1.jpg`–`46.jpg` (D-015).

## Up to 2026-10-24: labelling by the team

- Polygons were drawn for 37 scans (the git commits "some labeling" … "labelling").

## 2026-10-24: week 2 work

1. **Library rebuild, revert and restart.**
   - A first library build mixed manual and automatic masks.
   - A first attempt to "fix" labels the assistant thought were wrong (knives labelled as scissors) was **reverted at the user's request**: the team had checked the JSON files themselves, for example `17.json` really is scissors.
   - The library was then rebuilt **only from the hand-drawn labels**, and the unlabelled copies were deleted, giving 44 items (D-016).
2. **Synthesis pipeline.**
   - Pairing file, multiplicative and alpha rendering (D-017).
   - Bug fixed: PIDray speckle noise made the bag region cover the whole image.
3. **Experiment B, v1** was trained on the first pairing file: test_easy mAP50-95 0.770, knife 0.489.
4. **RWSC-Fusion.**
   - Implemented from the paper (D-018).
   - The first training crashed at about iteration 450: a rotated and flipped item was larger than its 256 px crop. This exposed the flip bug in `rotated_long_side` (L-015).
   - Also fixed: a Windows data-loader pickling error.
   - Training was sped up from 0.47 to 0.26 s per iteration with bf16.
5. **RWSC v1 recoloured the images** when trained with the paper's loss weights (blue to red/orange). Diagnosis: L_CSD is hue-blind and dominates (L-016).
   - Four short variants were tested, and λ_LL = 30 was chosen.
   - RWSC v2 was trained in 50.5 min.
6. **Experiment C, v1:** test_easy 0.727.
7. **Synthesis measures:** FID/KID, background preservation, colour statistics and the side-by-side figure.
8. **Concat ablation generator** and **Experiment D, v1:** test_easy 0.744. All four experiments complete.
9. **"We can't fix the item size bug?"** At the user's request, L-015 was fixed properly.
   - The pairing file was regenerated (v2).
   - All v1 outputs were archived (`*_v1`).
   - B, C and D were re-rendered from v2, using the same generators.

## 2026-10-25

- **B, C and D v2 finished:**

  | exp | test_easy | test_hard | test_hidden |
  |---|---|---|---|
  | B | 0.778 | 0.780 | 0.616 |
  | C | 0.731 | 0.760 | 0.599 |
  | D | 0.752 | 0.776 | 0.611 |

- The comparison, knife confusion and synthesis measures were redone.
- The conclusions were unchanged, and the ranking B > D > C now holds on all test sets.
- The logs, overview, week-2 plan and report draft were updated to v2.

## 2026-10-28

- **Correction:** the "mAP50" line of the 2026-10-25 progress entry had listed the precision values; it is now fixed.
- `docs/summaries/` and `docs/figures/` were created.
- The work was committed and pushed.

## 2026-11-21 and 2026-11-22: final experiments

Worked through `docs/plans/final_push_agent_brief.md` (run ledger in its section 10). Details and every number: `docs/progress.md`.

- **Review (2026-11-21, before the work started).** C v2 and D v2 helped less than B. The review found over-saturated, dotted items from the RWSC model and coloured outlines from the concat model (L-017), and that lab metal is much paler than PIDray metal (L-003). The final deadline was extended to 2026-12-01 (D-019).
- **Calibration and B+.** Item exponents per class and channel were fitted on train-split statistics: knife 3.5 / 2.5 / 2.0, wrench 3.25 / 2.5 / 3.0, scissors 1 (L-018). The calibrated multiplicative set B+ was rendered and trained (D-021, D-022).
- **A wrong turn that cost 15 minutes.** The first loss tests ran for 1,500 iterations, like the tests of 2026-10-24. The first one showed no dot pattern, but neither did the v2 test of that length: the pattern appears only after about 2,000 iterations. This is also how v2 had been chosen without the pattern being seen. The tests were repeated at 6,000 iterations.
- **Loss tests.** Ten 6,000-iteration tests on calibrated items confirmed the cause: the v2 losses give +26 to +47 grey levels of saturation; pixel-level luminance windows remove the texture noise; a log-gradient term restores the value; the paper's correlation form of L_CSD keeps saturation about 15 too high even when masked; the pointwise form removes it. An fp32 control matched the bf16 run, so the number format is not a cause. A check of the luminance loss showed its optimum is too bright for dark items with ε = 10⁻⁴ (L-019).
- **v3 generators (D-024).** `rwsc_v3` and `concat_v3` were trained once each, rendered and gated: no pattern, item statistics within 7 grey levels of the calibrated composite, background MAE 2.0 and 3.0 (v2: 6.1 and 12.2). Gates not met are in L-020.
- **Detector runs.** C3 and D3 at seed 0, then seeds 1 and 2 for C3, B, A, B+ and D3: 12 runs, each followed by an automatic check (`scripts/check_run.py`); all passed.
- **A failed launch.** The first seed run stopped after 6 seconds because the queue script (not project code) passed a wrong data path; nothing had trained, and the queue was restarted.
- **Result over three seeds.** Every synthetic condition is above A on test_easy and test_hard; C3 ties B (0.769 and 0.767 on test_easy) and, with this first generator instance, is above B+ and D3 there (withdrawn below); the calibration does not help; nothing is conclusive on test_hidden (`07_results.md` 7.0, `08_interpretation.md` 8.0).
- **Analyses the course brief asked for** were completed on all six sets: FID/KID with a real-vs-real reference, PSNR/SSIM, Q^AB/F and edge intensity, and the analysis by class, overlap, scale and location.
- **Optional items (2026-11-22).** A generator without edge attention (E) and a noise-matched calibrated composite (F) were rendered, gated and trained with three seeds each: neither gives a supported gain. An adversarial style term was tried twice (weights 1.0 and 0.2); both generators failed image gates (items too bright, recoloured handles; then the green ratio by 0.005), so the term was dropped without a detector run (L-022).
- **A second instance of the RWSC v3 generator (2026-11-22 to 23).** The same settings with generator seed 1 (`rwsc_v3_g1`), three detector seeds: 0.757 ± 0.004 on test_easy against 0.769 ± 0.009 for the first instance. The rule calls the two instances of the same method "supported" different, and the second is not distinguishable from B+ or D3. The lead of C3 over B+ and D3 recorded the day before was therefore withdrawn in every document (L-021).
- **One canary flag (2026-11-23).** Seed 2 of F differed from seed 0 by 0.044 on test_hidden (limit 0.04). Re-evaluating both runs reproduced the numbers exactly; it is seed variation on the hardest test set, not a defect.
- **A rounding inconsistency (2026-11-23).** Tables and chart labels disagreed by 0.001 in four cells because means were rounded twice. One rounding rule is now used everywhere; no verdict changed.
- All GPU work finished on 2026-11-23 11:10; the team notebooks were regenerated and executed (15 of 15) and the report assets regenerated the same morning.
- New scripts, configs, a 15th team notebook and `docs/figures/10_final/` were added; the reproduction list is `11_reproduce.md`, section 7.
