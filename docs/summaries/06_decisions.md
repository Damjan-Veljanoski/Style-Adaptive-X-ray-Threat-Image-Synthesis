# 6. Decisions

Short form of `docs/decisions.md`, which is authoritative and gives the full reasoning and alternatives for each entry.

| ID | Date | Decision | Main reason |
|---|---|---|---|
| D-001 | 2026-10-11 | Route: lab scanner for isolated threats only; PIDray for backgrounds and all real train/val/test data | Smallest scanning workload, clean items, an existing real test set; approved by the professor |
| D-002 | 2026-10-11 | Classes 0 knife, 1 wrench, 2 scissors | Physically available, and all three are PIDray classes |
| D-003 | 2026-10-11 | Learned method: RWSC-Fusion at 256×256 | Matches clean isolated inputs; Meta-TIP's extraction step isn't needed |
| D-004 | 2026-09-26 | Task: 3-class object detection; benign images unlabelled | Matches the brief's mAP evaluation and PIDray |
| D-005 | 2026-10-11 | Official test sets for final evaluation only; validation from train; synthesis uses train backgrounds only | No leakage |
| D-006 | 2026-10-11 | Experiments A–D with an identical detector; B–D matched in count, pairings and class balance | Isolates the effect of the blending method |
| D-007 | 2026-10-11 | Pliers and overlapping instances are not used as sources | Out of scope, or not clean isolated items |
| D-008 | 2026-10-11 | JPEG: decode once, all derivatives PNG, feathered masks, JPEG augmentation on all training images, no deblocking | The scanner exports JPEG only (L-001); keeps the detector from learning compression artifacts |
| D-009 | 2026-10-11 | Compute: one RTX 5070 (12 GB), CUDA 12.8+ build | Available hardware |
| D-010 | 2026-10-11 | Midterm target dates (timeline superseded by D-014) | Buffer before 2026-10-28 |
| D-011 | 2026-10-11 | No hue augmentation, saturation 0.3, brightness 0.4 | In pseudo-colour X-ray, colour encodes material |
| D-012 | 2026-10-11 | Hand-drawn polygon masks (X-AnyLabeling, labelme JSON) | Automatic masks were jagged and had halos (IoU 0.913 against hand-drawn on scan 6) |
| D-013 | 2026-10-11 | Detector fixed: YOLO26s, 640 px, 50 epochs, batch 16, seed 0, no early stopping | Validation mAP levelled off by epoch 40–50; same budget for all conditions |
| D-014 | 2026-10-11 | Midterm schedule: everything done by 2026-10-26; 2026-10-27 for report and slides | A full day for writing and rehearsal |
| D-015 | 2026-10-13 | Manual scan copies renamed `1.jpg`–`46.jpg`; map kept in `manual_filename_map.csv` | Simpler annotation workflow |
| D-016 | 2026-10-24 | Lab library built only from hand-drawn labels; unlabelled copies deleted; no automatic fallback | The team wants only verified items. Result: 37 scans, 44 items |
| D-017 | 2026-10-24 | Synthesis protocol: 3,000 images, 1,000 per class, one item each, size matched to real boxes, zoom 0.4–1.5×, ≥ 90% on the bag; one pairing file shared by B–D; B = multiplicative TIP | Physically motivated baseline; fair comparison |
| D-018 | 2026-10-24 | RWSC-Fusion implemented from the paper: 12,000 iterations × batch 8 of 256² crops, Adam 1e-4 with cosine decay, w1 = w2 = 1; inference on a crop around the item; ablation = concat | Paper resolution and losses within the compute budget |
| D-019 | 2026-11-21 | Final deadline extended to 2026-12-01; GPU work done by 2026-11-29 12:00 | Extension granted by the professor |
| D-020 | 2026-11-21 | Fusion losses may gain pixel-level luminance, a log-gradient term, a masked or pointwise saturation term and the background term; chosen on train-split image gates only | The v2 losses let the network dither and over-saturate items (L-017) |
| D-021 | 2026-11-21 | Item calibration: per-class, per-channel exponents fitted on train-split statistics, applied to the item before blending or fusion (B+, C3, D3); w1 = w2 = 1 on the calibrated item | Real PIDray metal is near-black, lab metal mid-blue (L-003) |
| D-022 | 2026-11-21 | Calibrated multiplicative control B+ | Separates the calibration (B vs B+) from the network (B+ vs C3) |
| D-023 | 2026-11-21 | Seeds 0, 1, 2 for A, B, B+, C3, D3; a difference is supported only if the seed ranges do not overlap | Single-seed gaps were within run-to-run variation |
| D-024 | 2026-11-21 | v3 loss: 30·L_LL (windows 1, 3, 7) + pointwise saturation + L_recon + 10·log-gradient + 10·background, on calibrated items | The only tested variant family that passes gates G1, G2, G3 (first condition) and G5; fewest changes among them |

## Pending decisions (not yet confirmed by the team)

- **RWSC loss weight (L-016).** C and D used λ_LL = 30 instead of the paper's 1. The v3 losses keep λ_LL = 30 and add the terms of D-024; per-channel exponents are applied to the item image (D-021). Still a deviation from the paper for the team to confirm in the report.
- **Item zoom limit.** Raise the 1.5× cap (for example to 2.0×) so synthetic scissors reach the real size (currently a median of 150 vs 168 px). Then check whether test_hidden scissors still fall below A.
- **PIDray images containing other classes.** Implemented as proposed: the images are kept and the other labels dropped. This has not been formally confirmed.
- **Development OS:** WSL2, Linux or Windows. Everything so far has run on Windows.
- **Rescans:** whether to rescan the wrenches from scans 57 and 58 without the pliers, and the overlapping items separately.
- **Scan 7** bottom-edge artifact: keep the scan or drop it. It is currently used.
- **PIDray expanded release** (with benign images): still not obtained.
