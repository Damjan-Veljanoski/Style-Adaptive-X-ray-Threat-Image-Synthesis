# Team notebooks

Every piece of project code, in pipeline order, with a markdown explanation before each function. For reading, onboarding and debugging. Short runnable versions for presenting are in `../demo/`.

**Do not edit these notebooks.** The code cells are copied from `src/xray_tip/*.py` and `scripts/*.py` by `scripts/make_team_notebooks.py`, so they always match the real code. To change code or text: edit the source file (or the explanation in the generator), then regenerate:

```bash
python scripts/make_team_notebooks.py           # rewrite the notebooks
python scripts/make_team_notebooks.py --check   # also run each one with its default settings
```

The generator fails if any function or class in `src/` or `scripts/` is missing from these notebooks.

Kernel: **Python (xray-tip)**. Each notebook starts with a settings cell. Slow or file-overwriting steps (training, rebuilding data, recomputing results) are `False` by default. With the defaults, a notebook reads the existing data and runs, and writes only to `runs/notebooks/` (git-ignored). The RWSC smoke test in 05 writes `runs/rwsc/nb_smoke/`, and the demo renders in 06 write `data/synth/nb_demo_*/` (both git-ignored).

| # | Notebook | Code it covers |
|---|---|---|
| 00 | overview and setup | project, pipeline, configs, CUDA check, what data is present |
| 01 | lab item library | `scripts/build_lab_library.py` |
| 02 | PIDray dataset | `src/xray_tip/pidray.py` |
| 03 | synthesis protocol | `src/xray_tip/synthesis.py`, `scripts/make_synthetic.py` (pairings) |
| 04 | RWSC-Fusion model | `src/xray_tip/rwsc.py` |
| 05 | RWSC-Fusion training | `scripts/train_rwsc.py`, `scripts/eval_rwsc_colour.py` |
| 06 | render synthetic sets | `scripts/make_synthetic.py` (render), `scripts/preview_synthetic.py` |
| 07 | synthesis quality | `scripts/analyze_synthesis.py` |
| 08 | detector + Experiment A | `src/xray_tip/detector.py`, the content of `notebooks/exp_A_real_only.ipynb` |
| 09 | Experiments B, C, D | `scripts/run_detector.py` |
| 10 | results comparison | `scripts/compare_runs.py`, `scripts/knife_confusion.py` |
| 11 | report figures | `scripts/make_report_assets.py` |
| 12 | midterm report | `scripts/make_midterm_report.py` |
| 13 | archive | `src/xray_tip/lab_masks.py` (automatic masks, no longer used, D-016), notebook generators |
