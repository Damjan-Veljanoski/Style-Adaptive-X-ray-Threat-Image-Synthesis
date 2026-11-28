# Week 3 plan: Sunday 2026-10-25 to Tuesday 2026-10-27

**Goal:** by the end of **Monday Oct 26** every experiment, number, figure and analysis for the midterm is finished. **Tuesday Oct 27** is only for the report, the slides and rehearsal. Submission and presentation: **Wednesday Oct 28** (D-014).

## Done by Monday, Oct 26

| # | Deliverable | Owner | Done when | Status |
|---|---|---|---|---|
| 1 | All running work finished | Member 3 | Experiment C finished and evaluated if it was started; otherwise its status (RWSC training progress, sample images) is documented. No new experiments after this. | done: A–D finished on pairing file v2 (2026-10-25) |
| 2 | Results tables final | Member 3 | One table comparing A vs B (vs C) per class and per test set (mAP50-95, mAP50, precision, recall), taken from the runs' `summary.md`. | done: `docs/figures/09_tables/` (md/csv/png), `runs/analysis/comparison.md` |
| 3 | Figures final | Member 1 | In one folder for the report: pipeline diagram, lab items and masks, scanner-style comparison, synthesis side-by-side (alpha / multiplicative / RWSC), training curves, per-class results, failure cases (error galleries, knife examples from L-012). | done: `docs/figures/` (2026-10-28) |
| 4 | Analysis written | All | Bullet-point findings and limitations for the report: what helped, what did not, why (from `progress.md` and `limitations.md`). | done: `docs/summaries/08_interpretation.md`, `09_limitations.md` |
| 5 | Report text drafted | All | All sections drafted; only formatting and polish left for Oct 27. | partly: `docs/report/midterm_report_draft.md` has all sections with v2 numbers; the team still has to edit it |
| 6 | Docs and code committed | anyone | Logs up to date; code, configs and docs committed and pushed. | done: committed and pushed 2026-10-28 |

## Day by day

### Sun (Oct 25): finish the work
- Finish Experiment C if it is running, evaluate it, and log the result.
- Make the final figures; fill in the results table.

### Mon (Oct 26): everything done
- Numbers and figures frozen.
- Analysis and limitations written; report draft complete apart from polish.
- Commit and push.

### Tue (Oct 27): report, slides, rehearsal only
- **Report:** final edit, formatting (IEEE template if required for the midterm), figure captions, references (RWSC-Fusion, Meta-TIP, PIDray).
- **Slides** (suggested 10–12 slides):
  1. Problem: why synthetic threat images
  2. Threat Image Projection and why X-ray is hard (transmission, pseudo-color, scanner style)
  3. Our route: lab-scanned items + PIDray (professor-approved)
  4. Data: 44 lab items, masks, PIDray splits
  5. Pipeline diagram
  6. Experiments A–D and fairness rules
  7. Experiment A results; the knife gap (L-012)
  8. Simple composites and Experiment B results
  9. RWSC-Fusion: method and first fused images (C results if available)
  10. Limitations (JPEG, few items, scanner style, validation split)
  11. Plan to Nov 25
- **Rehearse** twice with a timer; agree who presents which part.
- **Prepare answers** to likely questions: Why PIDray instead of lab bags? How is leakage prevented? Why are knives weak? Why YOLO26s and these settings? Why not early stopping? How do you know synthetic images are realistic?

### Wed (Oct 28): submit and present

## Risks
| Risk | Response |
|---|---|
| Experiment C not finished | Present B as the main result and RWSC samples + training status as work in progress. Do not start new runs after Oct 26. |
| Report needs more time than one day | Draft sections during week 2 (week 2, item 8) and on Oct 25–26 so Oct 27 is editing, not writing. |
