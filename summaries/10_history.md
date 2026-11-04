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
- `summaries/` and `report_assets/` were created.
- The work was committed and pushed.
