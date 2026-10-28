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

```bash
python scripts/make_synthetic.py pairings
python scripts/make_synthetic.py render multiplicative
python scripts/train_rwsc.py --name rwsc
python scripts/train_rwsc.py --name concat --fusion concat
python scripts/make_synthetic.py render rwsc --weights runs/rwsc/rwsc/weights/last.pt
python scripts/make_synthetic.py render concat --weights runs/rwsc/concat/weights/last.pt
```

- `pairings` writes `data/synth/pairings.csv`, which is already in git.
- The two training runs take about 50 and 40 min.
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

This writes all figures, tables and example images to `report_assets/`. It needs the runs and synthetic sets above.

## Other reproductions

**L-016 loss-variant tests** (1,500 iterations each):

```bash
python scripts/train_rwsc.py --name rwsc_v1_paperloss --lambda-ll 1
python scripts/train_rwsc.py --name t_ll30 --iterations 1500 --lambda-ll 30
```

The first command trains the generator with the paper's losses, which recolours the images. The other variants are `t_ll10` (`--lambda-ll 10`), `t_bg1` (`--lambda-ll 1 --lambda-bg 1`) and `t_ll10_bg1` (`--lambda-ll 10 --lambda-bg 1`).

**Pairing file v1 (with the flip bug).** `data/synth/pairings_v1_flipbug.csv` is kept in git. To render from it, point `pairings:` in a copy of `configs/synthesis.yaml` to that file and pass `--config`.
