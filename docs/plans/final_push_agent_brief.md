# Agent brief: fix the fusion model, rerun the experiments, verify everything

Written 2026-11-21. Final deliverables are due **2026-12-01** (extended by the professor from 2026-11-25, D-019). Hand this file to a coding agent working in this repository.

You work autonomously. Launch each job, wait for it to finish, check its results, and if something is off find the cause, fix it and rerun. You stop only when the stop conditions in section 9 are met. Do not stop to ask whether to continue; ask the user only for the things section 2 says need the user.

Tick the checkboxes in this file as you go and keep the run ledger in section 10 current. If you lose context, this file and `docs/progress.md` are how you find your place again.

---

## 1. Background: what is wrong and why

Read first: `AGENTS.md`, `docs/project_overview.md`, `docs/decisions.md`, `docs/limitations.md` (especially L-003, L-012, L-013, L-016, L-017), and the 2026-11-21 entry in `docs/progress.md`. The paper is `docs/RWSC-Fusion_*.pdf`.

Detection results so far (mAP50-95 all classes, knife in brackets; single seed, `runs/analysis/comparison.md`):

| exp | test_easy | test_hard | test_hidden |
|---|---|---|---|
| A real only | 0.713 (0.339) | 0.752 (0.535) | 0.598 (0.288) |
| B + multiplicative TIP | 0.778 (0.521) | 0.780 (0.588) | 0.616 (0.341) |
| C + RWSC-Fusion v2 | 0.731 (0.384) | 0.760 (0.538) | 0.599 (0.319) |
| D + concat ablation v2 | 0.752 (0.421) | 0.776 (0.580) | 0.611 (0.335) |

The learned fusion (C, D) helps less than the simple composite (B). The review of 2026-11-21 found three causes (evidence in `runs/analysis/review_2026-11-21/`):

1. **The loss target is the simple composite.** With `w1 = w2 = 1` the luminance loss is minimised when the output equals `bag × item`, so C can at best tie B.
2. **The losses see only local averages (L-017).** `L_LL` compares 7×7 means; `L_CSD` is a scale-invariant correlation over the whole crop; nothing constrains pixel-level texture or edges. RWSC-Fusion fills the item with a dot/stripe pattern (45% of knife pixels have V > 200, against 20% for B and 13% for real PIDray knives; high-frequency energy 19.4 against 6.9 and 12.8). The concat model draws coloured outlines. This mechanism is inferred, not yet confirmed by retraining: **confirm it in Phase 2 before building on it.**
3. **No style adaptation to PIDray (L-003).** Real PIDray metal is near-black; lab metal is mid-blue. Raising the item to a power k before multiplying (the paper's `w1`, Eq. 12) matches real knife statistics at k ≈ 2–3 and wrenches at k ≈ 2.5; scissors match at k = 1 on average, but real scissors have both more dark and more bright pixels than ours, so check the scissors fit with care. The paper estimates `w1`, `w2` per R/G/B channel; our code fixes them at 1.

The plan: add a calibrated simple baseline (B+), fix the fusion losses, give the network the calibrated target, retrain C and D, then repeat everything over three seeds and fill the gaps against the course brief.

## 2. Rules

**Fixed project facts.** Everything under "Fixed project facts" in `AGENTS.md` still holds. In particular:

- Detector settings in `configs/detector.yaml` are identical for every run; only the seed and the training images change (D-006, D-013).
- All B/B+/C/D sets are rendered from the existing `data/synth/pairings.csv` (v2). Do not regenerate the pairing file.
- Synthesis, calibration and generator training use PIDray **train-split** data only (D-005).
- The network architecture stays as in D-018 (encoder, RWSC module or concat, decoders). You may change losses, loss weights, exponents, training length and AMP. An architecture change needs the user.

**Approved by the user with this brief.** When you start, move these from Pending decisions to numbered D-entries in `docs/decisions.md`, dated the day you start and citing this file:

- Fusion-loss changes of Phase 2 (pixel-level luminance, log-gradient term, masked or pointwise saturation term, background term).
- Per-class, per-channel item exponents fitted on PIDray train statistics and applied to the item image before blending or fusion, identically for B+, C3 and D3. The loss keeps `w1 = w2 = 1` on the calibrated item (the paper instead estimates `w1`, `w2` inside the loss with `w1 + w2 = 2`).
- Calibrated multiplicative control run "B+".
- Seeds 0, 1, 2 for the final comparison.

**Test-set discipline.** This is the rule most likely to be broken by an "iterate until it looks good" loop, so follow it exactly:

- Choose and tune the generator **only** on the train-split image gates in section 5. Never pick a loss setting because of a test mAP.
- Detector results on the test sets are for reporting and for catching bugs. A result that is merely disappointing is a finding, not a defect.
- If a detector result leads you to a real defect (a bug, a failed gate you missed, corrupted images or labels), fix it and rerun.
- If you change the generator design after seeing test results without a defect behind it, that is a test-informed change: allowed **at most twice** in total, each one logged as an L-entry saying exactly what was seen and what was changed.

**Never destroy existing work.**

- `data/lab/raw/`, `pidray/` and `data/lab/manual/` are read-only. Do not draw, edit or add item masks: labels are hand-drawn by the team (D-012, D-016).
- `scripts/train_rwsc.py --name X` **deletes `runs/rwsc/X` if it exists**, and `make_synthetic.py render` writes into `data/synth/<method>` unless `--out` is given. Always use new names (`rwsc_v3`, `--out rwsc_v3`, …). Never reuse `rwsc`, `concat`, `multiplicative` or any existing run name.
- `new_run_dir` silently appends `2`, `3`, … if a detector run name exists. After starting a run, check that the directory has the name you intended.
- Do not delete or overwrite anything in `runs/` or `data/synth/` from before 2026-11-21.
- Do not commit or push unless the user tells you to. Never commit datasets, weights or `runs/`.

**Logging (required by `AGENTS.md`).** Update `docs/progress.md`, `docs/limitations.md` and `docs/decisions.md` in the same step each event happens, with numbers and paths. Failed attempts are logged too. Never invent a number: if it was not measured, say so.

**Reproducibility.** Every result needs a script in `scripts/` or `src/`, settings in `configs/`, a fixed seed and a command. After changing or adding code, update `scripts/make_team_notebooks.py` so every new top-level function is covered, regenerate, and run `python scripts/make_team_notebooks.py --check` (it fails on uncovered functions).

**Needs the user (do not do these yourself):** labelling more lab scans, architecture changes, changing detector settings, regenerating the pairing file, committing or pushing, writing the final report, slides and video.

## 3. Environment and job handling

- Repo root: `C:\Users\mepix\coding\fall2026\Style-Adaptive-X-ray-Threat-Image-Synthesis` (Windows 11). Python: `C:\Users\mepix\anaconda3\envs\xray-tip\python.exe`. Run all commands from the repo root.
- One RTX 5070 (12 GB). **One GPU job at a time.** A detector run takes about 97 min including evaluation; a 12,000-iteration RWSC training about 50 min (bf16); a 1,500-iteration test about 7 min; rendering 3,000 images 1–10 min.
- Run long jobs in the background with output redirected to a log file, and wait for the process to exit. Do not poll in a tight loop and do not sit idle while the GPU is free: the GPU hours are the scarce resource. You may chain several runs in one background job, provided the chain stops at the first failure.
- While a GPU job runs, do CPU work: code for the next phase, analysis scripts, log entries.
- Make sure the machine does not sleep during runs (use the app's keep-awake setting if you have it; otherwise tell the user once at the start).
- Check the clock (`date`) at the start and before every phase. **All GPU work must be finished by 2026-11-29 12:00 local time**, which leaves two days for the report, slides and video. If the remaining queue does not fit, cut from the bottom of the priority list in section 8 and say so in the ledger.

After **every** job, before starting the next one, run the checks in section 6.

## 4. Phases

### Phase 0: start-up

- [x] Read the documents listed in section 1 and this whole file.
- [x] `python -c "import torch; print(torch.__version__, torch.cuda.is_available())"`; `nvidia-smi` shows the GPU idle.
- [x] `git status`: note uncommitted changes that are not yours and leave them alone.
- [x] Record the approved decisions as D-entries (section 2).
- [x] Confirm that `runs/detect/expA_real_only`, `expB_multiplicative`, `expC_rwsc`, `expD_concat` and `runs/rwsc/rwsc`, `runs/rwsc/concat` exist with `status.txt` = done. These are the seed-0 A and B results and the v2 generators.

### Phase 1: tooling, calibration and the B+ run

Goal: get the first GPU job (B+) running as early as possible.

- [x] **Quality-check script** `scripts/check_synth_quality.py`, ported from `runs/analysis/review_2026-11-21/diag.py`. For a list of synthetic sets it computes, per class, on a fixed sample of 120 pairings per class (seed 0), inside the item mask: mean saturation, mean value, share of pixels with V > 200, share with V < 40, high-frequency energy (mean |grey − Gaussian blur σ = 1| in the mask eroded by 5×5). It computes the same for 200 real PIDray train instances per class (instance masks from `pidray/annotations/xray_train.json`). Output: a CSV, a markdown table and a panel image per class (bag, each method, real examples) in `runs/analysis/`. Check: it reproduces the table in the 2026-11-21 progress entry for `multiplicative`, `rwsc`, `concat` to within rounding.
- [x] **`--seed` for the detector**: add `--seed` to `scripts/run_detector.py`, overriding `seed` from `configs/detector.yaml`, and make sure the value used is written to `snapshot/` and `summary.md`. Without the flag the behaviour must be unchanged.
- [x] **Calibration fit** `scripts/fit_item_calibration.py` → `configs/calibration.yaml`. For each class and each of R, G, B, choose the exponent k on the grid 1.0, 1.25, …, 4.0 that minimises the 1-D Wasserstein distance between (a) that channel's values on composite item pixels `bag × (item/255)^k` for 300 pairings of the class and (b) the same channel on real PIDray train item-mask pixels (300 instances). Channels are independent, so this is nine 1-D searches. Save the exponents, the distance before and after, and a plot. Sanity: expect knife and wrench around 2–3 and scissors around 1–1.5. If an exponent sits on the grid boundary or is below 1, find out why before using it.
- [x] **Apply the exponents in one place**: a function in `src/xray_tip/synthesis.py` that raises an item image to its class's per-channel exponents (white stays white), switched on by a calibration option so that `place` returns the calibrated item canvas. B+ is then the ordinary multiplicative blend of the calibrated item. Add the render option to `scripts/make_synthetic.py` (for example `--calibration configs/calibration.yaml`) and render `python scripts/make_synthetic.py render multiplicative --calibration configs/calibration.yaml --out multiplicative_cal`. Without the option the output must be byte-identical to the existing `data/synth/multiplicative` (check on 50 images).
- [x] Check the render: `check_synth_quality.py` shows the item statistics moved toward real for knives and wrenches; view the panel images; `scripts/preview_synthetic.py` shows boxes on the items. Labels must be byte-identical to `data/synth/multiplicative/labels/` (same pairings).
- [x] **Run B+ seed 0**: `python scripts/run_detector.py --name expBp_multcal --data data/synth/multiplicative_cal/data.yaml --notes "Experiment B+: real + 3,000 calibrated multiplicative composites"`.
- [x] Section 6 checks; `python scripts/compare_runs.py expA_real_only expB_multiplicative expBp_multcal expC_rwsc expD_concat`; log the result.

### Phase 2: fusion losses v3 (code while B+ trains, short tests after)

Implement in `src/xray_tip/rwsc.py`, switchable from `configs/rwsc.yaml` so the v2 settings stay reproducible:

- [x] **Calibrated items as network input.** `TripletDataset` applies the same calibration function to the item before building the triplet, so the network receives the calibrated item `I_f'` and the loss keeps `w1 = w2 = 1`. The luminance optimum is then `μ_fb = μ_f' · μ_b`, the B+ composite. Do not put class-specific exponents inside the loss with the raw item as input: the network has no class input and cannot tell a knife blade from a scissor blade, so its target would be ambiguous.
- [x] **Multi-scale luminance loss**: average `L_LL` over windows 1, 3 and 7 (window 1 is per pixel).
- [x] **Log-gradient term** (from the paper's Eq. 3–4, `log I_fb = log I_f' + log I_b`): L1 between the spatial gradients of `log(fused + ε)` and of `log(I_f' + ε) + log(I_b + ε)` on the item mask dilated by about 7 px. Choose ε so dark-pixel noise does not dominate (start at 0.02). Weight `lambda_grad`.
- [x] **Saturation term**: (a) the paper's correlation form computed only on the dilated item region, and (b) a pointwise form `|(1 − S_fb) − (1 − S_f')(1 − S_b)|` on the same region, where `S_f'` is the saturation of the calibrated item `I_f'`. Selectable by config.
- [x] **Background term**: `lambda_bg > 0` (already implemented).
- [x] **Colour check**: extend `scripts/eval_rwsc_colour.py` so its triplets use the calibrated items (the reference composite is then `I_f' · I_b`) and it also prints the high-frequency energy and the V > 200 share inside the item for the network output and for the reference.
- [x] Unit-level checks on CPU: with the calibrated composite as the "fused" image every new term is at or near its minimum and lower than for the alpha paste and for the plain bag; with all new options off, the loss values equal the old implementation on the same batch.

Short tests (1,500 iterations each, names `t3_*`, one at a time). Evaluate each with the extended colour check and judge it on the gates in section 5:

- [x] `t3_base`: v2 losses on calibrated items, nothing else changed. Confirms or refutes cause 2: does the dot pattern persist?
- [x] `t3_noamp`: same as `t3_base` with `amp: false`. Rules bf16 in or out as a source of the pattern.
- [x] `t3_ms`: + multi-scale luminance.
- [x] `t3_ms_grad`: + log-gradient term.
- [x] `t3_ms_grad_csdmask`: + masked correlation saturation term, + background term.
- [x] `t3_ms_grad_csdpoint`: the same with the pointwise saturation term.
- [x] If none passes the gates, vary one thing at a time: `lambda_grad`, `lambda_ll`, `lambda_bg`, ε, the dilation radius. Keep a table of every variant with its numbers; it goes into the report.
- [x] Pick the configuration by the gates. Prefer the one closest to the paper (correlation form over pointwise, fewer extra terms) among those that pass. Write the chosen settings to `configs/rwsc.yaml`, record a D-entry and update L-016 and L-017.

### Phase 3: final generators, renders, detector runs C3 and D3

- [x] `python scripts/train_rwsc.py --name rwsc_v3` and `python scripts/train_rwsc.py --name concat_v3 --fusion concat`, 12,000 iterations, identical settings apart from the fusion module.
- [x] Section 6 checks for generator runs; view `samples/iter_012000.jpg`.
- [x] Render: `python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc_v3/weights/last.pt --out rwsc_v3`, and the same for `concat` → `concat_v3`, both with the calibration option on so the network sees the same calibrated items as in training.
- [x] Gates (section 5) on the rendered sets; panel images viewed; labels byte-identical to the multiplicative set.
- [x] If the full-length model fails a gate that the short test passed, investigate (training length, cosine schedule, instability late in training) and retrain under a new name (`rwsc_v3b`, …). At most three full-length attempts per model; after that take the best by the gates and log an L-entry.
- [x] Detector runs seed 0: `expC_rwsc_v3`, `expD_concat_v3`.
- [x] Section 6 checks; `compare_runs.py` over A, B, B+, C v2, D v2, C3, D3; `scripts/knife_confusion.py` for the same runs; log everything.

### Phase 4: seeds

- [x] Seeds 1 and 2 for A, B, B+, C3, D3 (10 runs, about 16 h): names `<run>_s1`, `<run>_s2`. A uses `data/pidray_yolo/data.yaml`. Order: C3, B, A first, then B+, D3.
- [x] Extend `scripts/compare_runs.py` (or add a script) to report mean ± standard deviation over seeds per split and class, and the per-seed values.
- [x] Reading rule for the write-up: call a difference between two conditions supported only if the three-seed ranges do not overlap; otherwise call it inconclusive. State this rule wherever the comparison is reported.
- [x] C v2 and D v2 stay as single-seed historical results, labelled as the first version.

### Phase 5: analyses the course brief still requires

All on existing or new synthetic sets; CPU or short GPU jobs.

- [x] **FID/KID** for `multiplicative_cal`, `rwsc_v3`, `concat_v3` (`scripts/analyze_synthesis.py fid`), plus a **real-vs-real reference**: two disjoint sets of real PIDray train crops, 1,000 per class each, to give the values a scale.
- [x] **PSNR and SSIM** of the raw network output against the bag outside the item (more than 8 px away), for v2 and v3 generators. The paper's Table 1 reports MAE 1.938 and PSNR 39.08 dB there.
- [x] **Edge-based fusion metrics** as in the paper's Table 2: Q^AB/F (Xydeas–Petrović) and edge intensity, for B, B+, C v2, D v2, C3, D3, computed on the crop around the item with the item canvas and the bag as the two sources.
- [x] **Analysis by class, location, scale and overlap**: bin the 3,000 samples using `meta.csv` (class; overlap-density terciles; item long-side terciles; item centre in the inner or outer half of the bag region) and report per bin and per method the item-region statistics from the quality check and the edge metric. One table and one figure with example images per bin.
- [x] **Style comparison** regenerated with the new sets (`analyze_synthesis.py style`), and the side-by-side panel with B, B+, C v2, C3, D3.
- [x] If time allows: why scissors on test_hidden drop below A (recall fell for B, C and D; compare sizes and occlusion of missed scissors).

### Phase 6: documentation and assets

- [x] `docs/progress.md` milestone table for the final; `docs/project_overview.md` results table (mean ± std over seeds); `docs/summaries/07_results.md`, `08_interpretation.md`, `11_reproduce.md`, `12_open_items.md`.
- [x] `docs/figures/` regenerated with `scripts/make_report_assets.py` after adding the new runs and figures; captions in `docs/figures/README.md`.
- [x] `notebooks/team/` regenerated and `--check` passes.
- [x] `AGENTS.md` "Where things are" table lists the new scripts and configs.
- [x] A clean reproduction list: every command from calibration fit to the final comparison table, in order, in `docs/summaries/11_reproduce.md`.

### Phase 7: optional, only if every phase above is finished and time remains

In this order. Each is one generator training plus one detector run unless noted.

- [x] **No edge-attention ablation** (D-006 lists it): `rwsc_v3` settings with the EA module replaced by identity.
- [x] **Sharpness and noise match**: lab items are smoother than real PIDray items (high-frequency energy 6.9 against 12.8 for knives). Test adding noise matched to the local bag noise to the calibrated composite; judge by the gates and FID before any detector run.
- [x] **Adversarial style term** (tried twice, gates failed, dropped: L-022): a small patch discriminator on item regions, real PIDray train item crops against fused crops, added to the v3 losses with a small weight. This is the only option here that could take C beyond B+. Cap: two training attempts; drop it if the gates fail.

## 5. Gates for synthetic images (train-split only)

Computed by `check_synth_quality.py` and the extended colour check. Thresholds are fixed before any new detector result is seen. Do not relax them afterwards; if one cannot be met, record that and proceed with the best candidate.

| # | Gate | Threshold | v2 RWSC value |
|---|---|---|---|
| G1 | High-frequency energy inside the item, per class | ≤ 1.3 × the real PIDray value | knife 19.4 (real 12.8): fail |
| G2 | Share of item pixels with V > 200, per class | ≤ calibrated composite + 0.05 | knife 0.45 (composite 0.20): fail |
| G3 | Mean saturation and mean value inside the item, per class | within 15 grey levels of the calibrated composite, and no further from real than set B is | knife saturation 188, value 174: fail |
| G4 | Raw network output against the bag more than 3 px outside the item | MAE ≤ 3 grey levels | 6.2: fail |
| G5 | Per-channel mean ratio to the calibrated composite inside the item | 0.93–1.07 for R, G and B | 0.97 / 1.05 / 0.96: pass |
| G6 | Visual check of sample grids and class panels | no dot or stripe pattern, no coloured outlines, no hue swaps, item shape fully visible | fail |
| G7 | FID against real train crops | ≤ FID of the calibrated composite + 1.5 | not applicable |

For G6, open the images and look. Describe what you see in the progress entry.

## 6. Checks after every job

**Any job**

- Exit code 0; `status.txt` says done; no `error_*.txt` in `logs/`; the log has no traceback, NaN or out-of-memory message.
- Duration within about 1.5× the expected time. Much longer means GPU contention or a data-loading problem.

**Generator training**

- `losses.csv` complete to the last iteration, every term finite; reconstruction loss below about 0.05 at the end; no term rising steadily over the last third.
- Sample grid viewed; colour check run.

**Rendered set**

- 3,000 images and 3,000 label files; `meta.csv` has 3,000 rows; labels byte-identical to `data/synth/multiplicative/labels/`; image sizes equal the backgrounds'.
- Pixels more than 16 px from the item identical to the background image.

**Detector run**

- 50 epochs in `results.csv`; the training log reports 14,650 training images for synthetic runs and 11,650 for A.
- **Canaries.** Every earlier run satisfied these; a violation means a bug until shown otherwise:
  - validation mAP50-95 between 0.87 and 0.90;
  - wrench mAP50-95 ≥ 0.90 on test_easy and test_hard;
  - a seed-1 or seed-2 run within about 0.04 of the seed-0 run of the same condition on every overall test number (v1 to v2 moved single numbers by up to 0.03).
- A synthetic condition clearly below A on knife (more than 0.04 on two test sets) is "off": investigate before continuing.

**When something is off**

1. Reproduce and narrow it down with the smallest test that shows it. Look at the images and the logs before changing code.
2. State the cause in one sentence, with the evidence. If you cannot, keep investigating; do not patch symptoms.
3. Fix it, rerun the affected job under a new name, keep the failed run, and log the failure, the cause and the fix in `docs/progress.md` (and an L-entry if it is a limitation).
4. Check whether earlier results were affected by the same defect. If so, rerun them.
5. If after three attempts on the same problem there is no progress, log what was tried, mark it open in `docs/limitations.md`, and move on to the next item.

## 7. Expected outcomes, stated honestly

- B+ may improve on B, tie it or fall below it. Any of these is a result. If B+ is clearly worse than B on knives, check the calibration (exponent sanity, darkness of the items, labels) before concluding.
- C3 is trained toward the calibrated composite plus the paper's saturation model, so C3 ≈ B+ is the expected outcome if the fixes work. C3 clearly above B+ would need the saturation model or the network to add something; C3 below B+ points to remaining artifacts. Report whichever happens.
- The comparison the report needs: B against B+ isolates the calibration; B+ against C3 isolates the network; C3 against D3 isolates the RWSC module.

## 8. Priority order if time runs short

1. B+ seed 0.
2. Loss fixes, C3 and D3 seed 0.
3. Seeds 1 and 2 for C3, B, A.
4. Seeds 1 and 2 for B+, D3.
5. Phase 5 analyses (they need little GPU; do them alongside).
6. Phase 6 documentation. Never skip the log entries, whatever else is cut.
7. Phase 7 options.

## 9. Stop conditions

Stop when all of these hold:

- Every job in phases 1–4 has finished and passed the section 6 checks, or is recorded as cut for time or as an open problem after three attempts.
- The v3 generators pass the gates, or the best candidate and the failed gates are recorded.
- Phases 5 and 6 are done, or what remains is listed.
- No job is running and nothing fixable is left on the list, or the GPU deadline (2026-11-29 12:00) has passed.

Then write the final message to the user:

- the results table over seeds (mean ± std) for A, B, B+, C3, D3 with C v2 and D v2 for reference;
- which differences are supported under the reading rule and which are inconclusive;
- the gates table for every generator;
- every defect found, its cause and its fix;
- any test-informed change made (section 2);
- what was cut, what is still open, and where every output is.

## 10. Run ledger

Append one line per job: date and time started, name, command, duration, status, checks passed or what was off, follow-up.

| started | job | status | checks | notes |
|---|---|---|---|---|
| 2026-11-21 13:55 | `python scripts/fit_item_calibration.py` (CPU, 1 min) | done | exponents knife 3.5/2.5/2.0, wrench 3.25/2.5/3.0 as expected; scissors 1.0 on the grid boundary, investigated (L-018) | `configs/calibration.yaml` |
| 2026-11-21 13:58 | `python scripts/make_synthetic.py render multiplicative --calibration configs/calibration.yaml --out multiplicative_cal` (CPU, 1 min) | done | 3,000 images / labels / meta rows; labels byte-identical to `multiplicative`; no-calibration render byte-identical on 50 images; panels and preview viewed | `data/synth/multiplicative_cal` |
| 2026-11-21 14:01 | `python scripts/run_detector.py --name expBp_multcal --data data/synth/multiplicative_cal/data.yaml --notes "Experiment B+: real + 3,000 calibrated multiplicative composites"` | done 15:41 (97 min) | `check_run.py detector expBp_multcal`: all checks and canaries pass | all / knife mAP50-95: easy 0.753 / 0.458, hard 0.774 / 0.573, hidden 0.612 / 0.351. Below B on easy knives (−0.064); calibration checked, no defect (progress log) |
| 2026-11-21 15:42 | 1,500-iteration tests (`python scripts/train_rwsc.py --name <n> --iterations 1500 --calibration configs/calibration.yaml` + options) | `t3_base` done (6.7 min); chain stopped 15:54, `t3_ms` aborted | `t3_base`: no dot pattern, but neither has the v2 1,500-iteration test `t_ll30`: tests this short cannot show it (progress log) | replaced by the 6,000-iteration tests below |
| 2026-11-21 15:51 | 6,000-iteration tests `t3L_base`, `t3L_ms`, `t3L_ms_grad`, `t3L_ms_grad_csdmask`, `t3L_ms_grad_csdpoint`, `t3L_ms_grad_eps6` (same command with `--iterations 6000`), each followed by `eval_rwsc_colour.py` and `check_synth_quality.py` on the fly | done 18:23 (25 min each, exit 0) | gates in `runs/analysis/loss_tests.md`; cause 2 confirmed; pointwise variant best; G4 fails for all | `t3L_noamp` stopped after 1 min (aborted) to run the background variants first |
| 2026-11-21 18:24 | `t3L_point_eps6_bg10`, `t3L_point_bg10`, `t3L_point_eps6_bg30` (pointwise + λ_bg 10 / 30, ε 10⁻⁶ or 10⁻⁴), then fp32 control `t3L_noamp2` | done 20:29 (25 min each, fp32 control 48.9 min; exit 0) | the three pointwise variants pass G1, G2, G3 (first condition), G5; outMAE 3.06–3.27 (G4 fails); fp32 control equals the bf16 base, so bf16 is not a cause | configuration chosen: `t3L_point_bg10` settings → `configs/rwsc.yaml` (D-024) |
| 2026-11-21 20:30 | Phase 3 generator chain: `train_rwsc.py --name rwsc_v3`; `--name concat_v3 --fusion concat`; `check_run.py generator`; `eval_rwsc_colour.py`; `make_synthetic.py render rwsc/concat --weights ... --calibration configs/calibration.yaml --out rwsc_v3/concat_v3`; `check_run.py rendered`; `check_synth_quality.py ... --tag v3`; `analyze_synthesis.py fid real_vs_real ... --tag _v3` | done 22:06 (training 49.6 and 39.6 min; all steps exit 0) | generator and render checks pass; gates: RWSC v3 passes all but G3b wrench / scissors; concat v3 also misses G4 (3.15) (L-020) | `runs/rwsc/rwsc_v3`, `concat_v3`; `data/synth/rwsc_v3`, `concat_v3` |
| 2026-11-21 22:07 | `run_detector.py --name expC_rwsc_v3 --data data/synth/rwsc_v3/data.yaml`; `--name expD_concat_v3 --data data/synth/concat_v3/data.yaml` (seed 0), `check_run.py detector` after each | done 23:51 (105 min) and 01:29 (98 min) | all checks and canaries pass | all / knife mAP50-95: C3 0.765 / 0.465, 0.776 / 0.572, 0.610 / 0.354; D3 0.755 / 0.450, 0.772 / 0.570, 0.616 / 0.346 |
| 2026-11-22 01:29 | `expC_rwsc_v3_s1` (first seed run of the same queue) | **failed after 6 s** | `FileNotFoundError: 1/rwsc_v3/data.yaml`: my queue script, PowerShell variable clash (`$s` / `$S`); nothing trained; no earlier job affected | stub kept as `expC_rwsc_v3_s1_failed_launch`; queue restarted |
| 2026-11-22 01:30 | Seed queue: `run_detector.py --name <run>_s<k> --seed <k> --data ...` for k = 1, 2 and C3, B, A, B+, D3 in that order; `check_run.py detector <run>_s<k> --seed0 <run>` after each (`--real-only` for A) | done 17:04 (10 runs, 77–104 min each, all exit 0) | every run passes all checks and canaries; largest move from seed 0: 0.032 (A seed 2, test_hidden) | final table `runs/analysis/seeds_comparison.md` (`python scripts/compare_seeds.py`) |
| 2026-11-22 17:05 | Phase 7 (optional), first item: `train_rwsc.py --name rwsc_v3_noea --no-edge-attention`, then check, colour check, render `rwsc_v3_noea`, gates, FID (also for `multnoise_cal`), background | done 17:52 (training 44.3 min; all steps exit 0) | generator and render checks pass; gates as RWSC v3; images indistinguishable from `rwsc_v3` by every measure; `multnoise_cal` FID 22.02 (B+ 23.00) | logs `runs/joblogs/noea_*.log`, `phase7_fid.log` |
| 2026-11-22 17:53 | `run_detector.py --name expE_rwsc_v3_noea --data data/synth/rwsc_v3_noea/data.yaml`; `--name expF_multnoise_cal --data data/synth/multnoise_cal/data.yaml` (seed 0), `check_run.py detector` after each | done 19:30 and 21:07 (96.9 and 97.0 min) | all checks and canaries pass | all / knife mAP50-95: E 0.752 / 0.457, 0.771 / 0.565, 0.619 / 0.354; F 0.762 / 0.492, 0.774 / 0.571, 0.588 / 0.291 (one seed each) |
| 2026-11-22 21:08 | Adversarial style term, attempt 1 of at most 2: `train_rwsc.py --name rwsc_v3_adv1 --lambda-adv 1.0 --adv-start 2000`, then check, colour check, render, gates, FID, background | done 22:03 (training 51.6 min; all steps exit 0) | generator and render checks pass; **gates G2, G3 (scissors), G5, G6 fail** (items 9–14% too bright, handles recoloured); FID 22.61 | not used for a detector run |
| 2026-11-22 22:04 | Adversarial style term, attempt 2 (last): `train_rwsc.py --name rwsc_v3_adv2 --lambda-adv 0.2 --adv-start 2000`, then the same checks | done 22:59 (all steps exit 0) | generator and render checks pass; G5 fails by 0.005 (green ratio 1.075), other gates pass; FID 22.88 (v3 22.97) | **term dropped after two attempts** (L-022); no detector run |
| 2026-11-22 23:00 | Follow-up queue (beyond the brief's list): `train_rwsc.py --name rwsc_v3_g1 --seed 1` (second generator instance), check, render, gates, FID; `expC_rwsc_v3_g1` with detector seeds 0, 1, 2; seeds 1 and 2 for `expE_rwsc_v3_noea` and `expF_multnoise_cal` | done 2026-11-23 11:10 (generator 49.4 min; 7 detector runs 96–97 min each) | all checks pass except one canary: `expF_multnoise_cal_s2` on test_hidden is 0.044 from seed 0 (limit 0.04); investigated, re-evaluation reproduces both numbers, cause is seed variation on test_hidden, no defect (progress log) | second instance 0.757 ± 0.004 on test_easy against 0.769 ± 0.009 for the first: C3's lead over B+ and D3 is within generator variation; E and F inconclusive against C3-g1 and B+ |
| 2026-11-23 11:20 | `python scripts/make_team_notebooks.py --check` (all 15 notebooks executed) | done 11:30 (exit 0); repeated after the rounding fix, done 11:39 (exit 0) | 15 of 15 "ran ok" both times | logs `runs/joblogs/team_notebooks_check.log`, `team_notebooks_check_2.log` |
| 2026-11-23 11:32 | `python scripts/compare_seeds.py`; `python scripts/make_report_assets.py` (CPU) | done (exit 0; 71 s); rerun after the rounding fix (exit 0) | tables and charts disagreed by 0.001 in four cells (double rounding): fixed in `compare_seeds.py` and the chart labels; no verdict changed | `runs/joblogs/docs/figures_final.log`; progress entry of 2026-11-23 |
| 2026-11-21 22:08 | Phase 5 on the CPU: `analyze_synthesis.py background` (4 generators), `panel`, `style` (`--tag _v3`), `analyze_fusion_metrics.py` on the six sets | done 22:20 (exit 0) | v2 rows reproduce the first-round values; panel and bin examples viewed | `runs/analysis/*_v3.*`, `fusion_metrics_*` |
