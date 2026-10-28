# 12. Open items and next steps

## Midterm (report and presentation due 2026-10-28)

| item | state |
|---|---|
| Experiments A–D trained and evaluated | done (v2, single seed) |
| Results tables | done (`summaries/results/`, `report_assets/tables/`) |
| Figures | done (`report_assets/`) |
| Report draft | `docs/report/midterm_report_draft.md`; numbers are v2; needs final editing and formatting by the team |
| Slides | not made (the team makes them) |

## Decisions the team still needs to make

These are listed under Pending decisions in `docs/decisions.md`:

1. Confirm λ_LL = 30 for RWSC-Fusion, or implement the paper's per-channel w1/w2 estimation (L-016).
2. Raise the zoom cap above 1.5×, so that synthetic scissors reach their real size.
3. Development OS (WSL2, Linux or Windows), rescans, scan 7, and the PIDray expanded release.

## Plan to the final report (2026-11-25)

**Experiments**

- **Repeated seeds** for A–D, at least 3 each, to get variance estimates. This is the most important open item for the claims.
- **RWSC-Fusion improvements:**
  - per-channel loss exponents as in the paper;
  - fixing the saturation over-shoot and speckle;
  - possibly longer training.
- **Second ablation:** without edge attention (D-006).

**Analysis**

- **Synthesis analysis** by class, location, scale and overlap. `meta.csv` already records the box, scale and overlap density for every sample.
- **Scissors on test_hidden:** investigate the small drop (size cap, occlusion).
- **FID real-vs-real reference** (two disjoint real crop sets), to give the FID values a scale.

**Deliverables**

- An 8-page IEEE report.
- The final presentation.
- A demo video.
- A clean reproduction run from `summaries/11_reproduce.md`.
