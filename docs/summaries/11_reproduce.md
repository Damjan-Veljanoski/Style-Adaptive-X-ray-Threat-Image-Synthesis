# 11. Reproducing everything

All commands run from the repository root with the `xray-tip` environment active. Each step is deterministic for a given seed. GPU runs on a different GPU or driver can differ slightly.

## 0. Environment

```bash
conda env create -f environment.yml
conda activate xray-tip
python -c "import torch; print(torch.cuda.is_available(), torch.version.cuda)"
```

The environment pins torch 2.11.0+cu128. An unpinned torch installs a CPU-only wheel on Windows.

## 1. Data

1. Put the original PIDray release in `pidray/`. It is `pidray.zip` from Google Drive, file id `1UMq0CP20lKcraOTvsFMjiLjPfDam9jAp`, and contains `annotations/`, `train/`, `easy/`, `hard/` and `hidden/`.
2. Build the lab item library from the hand-drawn labels. It takes seconds.

   ```bash
   python scripts/build_lab_library.py
   ```
3. Build the PIDray YOLO dataset by running the first cells of `notebooks/exp_A_real_only.ipynb` (about 20 s). It calls `xray_tip.pidray.build_yolo_dataset` with the settings in `configs/detector.yaml`.

## 2. Experiment A

Run `notebooks/exp_A_real_only.ipynb` in full, with the kernel "Python (xray-tip)". It takes about 80 min and writes `runs/detect/expA_real_only`. To regenerate the notebook itself:

```bash
python scripts/make_exp_a_notebook.py
```

## 3. Synthetic sets

Sections 3 to 6 reproduce the first round (experiments B, C v2 and D v2, midterm). The final experiments are in section 7.

```bash
python scripts/make_synthetic.py pairings
python scripts/make_synthetic.py render multiplicative
python scripts/train_rwsc.py --name rwsc --config configs/rwsc_v2.yaml
python scripts/train_rwsc.py --name concat --fusion concat --config configs/rwsc_v2.yaml
python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc/weights/last.pt
python scripts/make_synthetic.py render concat --weights runs/rwsc/concat/weights/last.pt
```

- `pairings` writes `data/synth/pairings.csv`, which is already in git.
- The two training runs take about 50 and 40 min. They used the settings now kept in `configs/rwsc_v2.yaml`; `configs/rwsc.yaml` holds the v3 settings since 2026-11-21 (D-024).
- `train_rwsc.py` refuses to replace an existing `runs/rwsc/<name>` unless `--overwrite` is given, and `render` writes into `data/synth/<method>` unless `--out` names another folder.
- Optional, for figures:

  ```bash
  python scripts/make_synthetic.py render alpha --limit 200
  python scripts/preview_synthetic.py data/synth/multiplicative 24 preview.jpg
  ```

## 4. Experiments B, C, D

Each run takes about 95 min.

```bash
python scripts/run_detector.py --name expB_multiplicative --data data/synth/multiplicative/data.yaml --notes "Experiment B"
python scripts/run_detector.py --name expC_rwsc --data data/synth/rwsc/data.yaml --notes "Experiment C"
python scripts/run_detector.py --name expD_concat --data data/synth/concat/data.yaml --notes "Experiment D"
```

## 5. Analysis

Detection comparison and knife confusion:

```bash
python scripts/compare_runs.py expA_real_only expB_multiplicative expC_rwsc expD_concat
python scripts/knife_confusion.py expA_real_only expB_multiplicative expC_rwsc expD_concat
```

Synthesis quality:

```bash
python scripts/analyze_synthesis.py style multiplicative rwsc concat
python scripts/analyze_synthesis.py fid multiplicative rwsc concat
python scripts/analyze_synthesis.py background --weights runs/rwsc/rwsc/weights/last.pt --name rwsc_v2
python scripts/analyze_synthesis.py background --weights runs/rwsc/concat/weights/last.pt --name concat
python scripts/analyze_synthesis.py panel --weights runs/rwsc/rwsc/weights/last.pt --concat runs/rwsc/concat/weights/last.pt
python scripts/eval_rwsc_colour.py runs/rwsc/rwsc/weights/last.pt runs/rwsc/concat/weights/last.pt
```

The `background` command appends to `runs/analysis/background_preservation.csv`, so delete that file first if you are starting fresh.

## 6. Report figures

```bash
python scripts/make_report_assets.py
```

This writes all figures, tables and example images to `docs/figures/`. It needs the runs and synthetic sets above.

## 7. Final experiments (2026-11-21 onward): calibration, B+, v3 generators, seeds

Every command in order, from the calibration fit to the final comparison table. All of sections 1 to 4 must exist first (`data/synth/multiplicative`, `expA_real_only`, `expB_multiplicative`). After each job, `scripts/check_run.py` checks it and returns exit code 1 if something is off.

**7.1 Item calibration and the B+ set (CPU, about 3 min)**

```bash
python scripts/fit_item_calibration.py                         # -> configs/calibration.yaml, runs/analysis/calibration_fit.*
python scripts/make_synthetic.py render multiplicative --calibration configs/calibration.yaml --out multiplicative_cal
python scripts/check_run.py rendered multiplicative_cal
python scripts/check_synth_quality.py multiplicative multiplicative_cal rwsc concat \
    --reference multiplicative_cal --baseline multiplicative --tag phase1
```

Side checks: `python scripts/fit_item_calibration.py --grid 0.5 0.75 0.9 1.0 1.1 1.25 --tag below1` (scissors exponent, L-018); `python scripts/check_synth_quality.py multiplicative rwsc concat --official-train --tag review` (reproduces the 2026-11-21 review table).

**7.2 Fusion-loss checks and tests (CPU check; 6,000-iteration tests about 25 min each on the GPU)**

```bash
python scripts/check_rwsc_losses.py
# one test (the chosen configuration); the other variants differ only in the options, see runs/analysis/loss_tests.md
python scripts/train_rwsc.py --name t3L_point_bg10 --iterations 6000 --calibration configs/calibration.yaml \
    --ll-windows 1 3 7 --lambda-grad 10 --csd pointwise --lambda-bg 10 --config configs/rwsc_v2.yaml
python scripts/eval_rwsc_colour.py runs/rwsc/t3L_point_bg10/weights/last.pt --csv runs/analysis/t3/colour_t3L_point_bg10.csv
python scripts/check_synth_quality.py multiplicative multiplicative_cal \
    t3L_point_bg10=runs/rwsc/t3L_point_bg10/weights/last.pt --reference multiplicative_cal \
    --baseline multiplicative --tag t3L_point_bg10 --out-dir runs/analysis/t3
python scripts/summarise_loss_tests.py                         # -> runs/analysis/loss_tests.md
```

The tests were run from the v2 settings plus command-line options; with today's `configs/rwsc.yaml` (v3) the same run is `python scripts/train_rwsc.py --name <name> --iterations 6000`. Options of the other variants: `t3L_base` (none besides `--calibration`), `t3L_ms` (`--ll-windows 1 3 7`), `t3L_ms_grad` (+ `--lambda-grad 10`), `t3L_ms_grad_csdmask` (+ `--csd masked --lambda-bg 1`), `t3L_ms_grad_csdpoint` (+ `--csd pointwise --lambda-bg 1`), `t3L_ms_grad_eps6` (windows + gradient + `--ll-eps 1e-6`), `t3L_point_eps6_bg10`, `t3L_point_eps6_bg30` (pointwise, `--lambda-bg 10` or `30`, `--ll-eps 1e-6`), `t3L_noamp2` (`--amp false`).

**7.3 Final generators and their sets (about 50 + 40 min training, then renders)**

```bash
python scripts/train_rwsc.py --name rwsc_v3                    # settings of configs/rwsc.yaml (D-024)
python scripts/check_run.py generator rwsc_v3
python scripts/train_rwsc.py --name concat_v3 --fusion concat
python scripts/check_run.py generator concat_v3
python scripts/eval_rwsc_colour.py runs/rwsc/rwsc/weights/last.pt runs/rwsc/concat/weights/last.pt \
    runs/rwsc/rwsc_v3/weights/last.pt runs/rwsc/concat_v3/weights/last.pt --csv runs/analysis/colour_check_v3.csv
python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc_v3/weights/last.pt \
    --calibration configs/calibration.yaml --out rwsc_v3
python scripts/make_synthetic.py render concat --weights runs/rwsc/concat_v3/weights/last.pt \
    --calibration configs/calibration.yaml --out concat_v3
python scripts/check_run.py rendered rwsc_v3
python scripts/check_run.py rendered concat_v3
python scripts/check_synth_quality.py multiplicative multiplicative_cal rwsc concat rwsc_v3 concat_v3 \
    --reference multiplicative_cal --baseline multiplicative --tag v3
python scripts/analyze_synthesis.py fid real_vs_real multiplicative multiplicative_cal rwsc concat rwsc_v3 concat_v3 --tag _v3
```

**7.4 Detector runs (about 97 min each)**

```bash
python scripts/run_detector.py --name expBp_multcal --data data/synth/multiplicative_cal/data.yaml \
    --notes "Experiment B+: real + 3,000 calibrated multiplicative composites"
python scripts/run_detector.py --name expC_rwsc_v3 --data data/synth/rwsc_v3/data.yaml --notes "Experiment C3"
python scripts/run_detector.py --name expD_concat_v3 --data data/synth/concat_v3/data.yaml --notes "Experiment D3"
python scripts/check_run.py detector expBp_multcal             # same for the other runs
```

Seeds 1 and 2 (D-023), for each of `expA_real_only` (data `data/pidray_yolo/data.yaml`), `expB_multiplicative`, `expBp_multcal`, `expC_rwsc_v3`, `expD_concat_v3`:

```bash
python scripts/run_detector.py --name expB_multiplicative_s1 --seed 1 --data data/synth/multiplicative/data.yaml --notes "Experiment B, seed 1"
python scripts/check_run.py detector expB_multiplicative_s1 --seed0 expB_multiplicative      # add --real-only for A
```

**7.5 Final comparison and analyses**

```bash
python scripts/compare_seeds.py                                # run lists in configs/final_runs.yaml -> runs/analysis/seeds_*
python scripts/compare_runs.py expA_real_only expB_multiplicative expBp_multcal expC_rwsc expD_concat expC_rwsc_v3 expD_concat_v3
python scripts/knife_confusion.py expA_real_only expB_multiplicative expBp_multcal expC_rwsc expD_concat expC_rwsc_v3 expD_concat_v3
python scripts/analyze_synthesis.py style multiplicative multiplicative_cal rwsc concat rwsc_v3 concat_v3 --tag _v3
python scripts/analyze_synthesis.py background --weights runs/rwsc/rwsc_v3/weights/last.pt --name rwsc_v3 --tag _v3
python scripts/analyze_synthesis.py background --weights runs/rwsc/concat_v3/weights/last.pt --name concat_v3 --tag _v3
python scripts/analyze_synthesis.py background --weights runs/rwsc/rwsc/weights/last.pt --name rwsc_v2 --tag _v3
python scripts/analyze_synthesis.py background --weights runs/rwsc/concat/weights/last.pt --name concat_v2 --tag _v3
python scripts/analyze_synthesis.py panel --weights runs/rwsc/rwsc/weights/last.pt --tag _v3 \
    --calibration configs/calibration.yaml --more "RWSC v3 (C3)=runs/rwsc/rwsc_v3/weights/last.pt" "concat v3 (D3)=runs/rwsc/concat_v3/weights/last.pt"
python scripts/analyze_fusion_metrics.py "B=multiplicative" "B+=multiplicative_cal" "C v2=rwsc" "D v2=concat" "C3=rwsc_v3" "D3=concat_v3"
python scripts/analyze_hidden_scissors.py expA_real_only expB_multiplicative expBp_multcal expC_rwsc_v3 expD_concat_v3
python scripts/analyze_item_stats_by_split.py multiplicative multiplicative_cal    # reporting only: reads test images
python scripts/make_report_assets.py
python scripts/make_team_notebooks.py --check
```

`--tag _v3` writes new files next to the first-round results instead of replacing them. The first-round files of 2026-10-25 are also copied in `runs/analysis/archive_midterm_v2/`.

**7.6 Optional items (brief Phase 7)**

```bash
# no-edge-attention ablation (condition E)
python scripts/train_rwsc.py --name rwsc_v3_noea --no-edge-attention
python scripts/check_run.py generator rwsc_v3_noea
python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc_v3_noea/weights/last.pt \
    --calibration configs/calibration.yaml --out rwsc_v3_noea
python scripts/analyze_synthesis.py background --weights runs/rwsc/rwsc_v3_noea/weights/last.pt --name rwsc_v3_noea --tag _v3
# noise-matched calibrated composite (condition F)
python scripts/make_synthetic.py render multiplicative_noise --calibration configs/calibration.yaml --out multnoise_cal
# checks, gates and FID for both
python scripts/check_run.py rendered rwsc_v3_noea
python scripts/check_run.py rendered multnoise_cal
python scripts/eval_rwsc_colour.py runs/rwsc/rwsc_v3/weights/last.pt runs/rwsc/rwsc_v3_noea/weights/last.pt --csv runs/analysis/colour_check_noea.csv
python scripts/check_synth_quality.py multiplicative multiplicative_cal rwsc_v3 rwsc_v3_noea multnoise_cal \
    --reference multiplicative_cal --baseline multiplicative --tag phase7
python scripts/analyze_synthesis.py fid multiplicative_cal rwsc_v3 rwsc_v3_noea multnoise_cal --tag _phase7
# detector runs
python scripts/run_detector.py --name expE_rwsc_v3_noea --data data/synth/rwsc_v3_noea/data.yaml --notes "Optional: C3 without edge attention"
python scripts/run_detector.py --name expF_multnoise_cal --data data/synth/multnoise_cal/data.yaml --notes "Optional: noise-matched calibrated composites"
```

Seeds 1 and 2 of E and F use the same commands with `--seed`, as in 7.4:

```bash
python scripts/run_detector.py --name expE_rwsc_v3_noea_s1 --seed 1 --data data/synth/rwsc_v3_noea/data.yaml --notes "Optional E, seed 1"
python scripts/run_detector.py --name expF_multnoise_cal_s1 --seed 1 --data data/synth/multnoise_cal/data.yaml --notes "Optional F, seed 1"
python scripts/check_run.py detector expF_multnoise_cal_s1 --seed0 expF_multnoise_cal
```

**7.7 Second instance of the RWSC v3 generator (condition C3-g1, generator-to-generator variation)**

```bash
python scripts/train_rwsc.py --name rwsc_v3_g1 --seed 1          # same settings; other initialisation and triplet order
python scripts/check_run.py generator rwsc_v3_g1
python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc_v3_g1/weights/last.pt \
    --calibration configs/calibration.yaml --out rwsc_v3_g1
python scripts/check_run.py rendered rwsc_v3_g1
python scripts/run_detector.py --name expC_rwsc_v3_g1 --data data/synth/rwsc_v3_g1/data.yaml --notes "C3, second generator instance"
python scripts/run_detector.py --name expC_rwsc_v3_g1_s1 --seed 1 --data data/synth/rwsc_v3_g1/data.yaml --notes "C3-g1, seed 1"
python scripts/run_detector.py --name expC_rwsc_v3_g1_s2 --seed 2 --data data/synth/rwsc_v3_g1/data.yaml --notes "C3-g1, seed 2"
```

**7.8 Adversarial style term (two attempts, both failed the image gates; dropped, L-022)**

```bash
python scripts/train_rwsc.py --name rwsc_v3_adv1 --lambda-adv 1.0 --adv-start 2000
python scripts/train_rwsc.py --name rwsc_v3_adv2 --lambda-adv 0.2 --adv-start 2000
python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc_v3_adv1/weights/last.pt \
    --calibration configs/calibration.yaml --out rwsc_v3_adv1
python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc_v3_adv2/weights/last.pt \
    --calibration configs/calibration.yaml --out rwsc_v3_adv2
python scripts/check_synth_quality.py multiplicative multiplicative_cal rwsc_v3 rwsc_v3_adv1 rwsc_v3_adv2 \
    --reference multiplicative_cal --baseline multiplicative --tag adv
```

No detector was trained on these sets. The exact times and results of every optional run are in `docs/progress.md` and the run ledger of `docs/plans/final_push_agent_brief.md`.

## Other reproductions

**L-016 loss-variant tests** (1,500 iterations each):

```bash
python scripts/train_rwsc.py --name rwsc_v1_paperloss --lambda-ll 1 --config configs/rwsc_v2.yaml
python scripts/train_rwsc.py --name t_ll30 --iterations 1500 --lambda-ll 30 --config configs/rwsc_v2.yaml
```

The first command trains the generator with the paper's losses, which recolours the images. The other variants are `t_ll10` (`--lambda-ll 10`), `t_bg1` (`--lambda-ll 1 --lambda-bg 1`) and `t_ll10_bg1` (`--lambda-ll 10 --lambda-bg 1`), all with `--config configs/rwsc_v2.yaml`. Tests this short cannot show the dot pattern of the full-length v2 model (L-017).

**Pairing file v1 (with the flip bug).** `data/synth/pairings_v1_flipbug.csv` is kept in git. To render from it, point `pairings:` in a copy of `configs/synthesis.yaml` to that file and pass `--config`.
