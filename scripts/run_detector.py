"""Run one detector experiment end to end with the shared settings (D-006, D-013).

Train -> evaluate on val + the three real PIDray test sets -> error galleries -> summary.md.
Same code path as notebooks/exp_A_real_only.ipynb, so experiments are directly comparable.

Usage (from the repo root):
    python scripts/run_detector.py --name expB_multiplicative --data data/synth/multiplicative/data.yaml \
        --notes "Experiment B: real PIDray + 3,000 multiplicative-TIP composites"
    python scripts/run_detector.py --name expB_multiplicative_s1 --seed 1 --data ...   # repeated seed (D-023)
If runs/detect/<name> exists, the run goes to <name>2, <name>3, ...: check the printed run dir.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xray_tip.detector import (TEST_SETS, check_cuda, error_gallery, evaluate, load_config,  # noqa: E402
                               new_run_dir, snapshot, train, write_summary)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--data", required=True, help="training data.yaml (real + synthetic)")
    ap.add_argument("--notes", default="")
    ap.add_argument("--config", default=str(ROOT / "configs" / "detector.yaml"))
    ap.add_argument("--seed", type=int, help="detector seed; overrides `seed` in the config (D-023). "
                                             "Every other setting stays as in the config file.")
    a = ap.parse_args()

    print(check_cuda(), flush=True)
    cfg = load_config(a.config)
    overrides = {}
    if a.seed is not None:
        overrides["seed"] = a.seed
        cfg["seed"] = a.seed
    real_dir = ROOT / cfg["data"]["out_dir"]
    run_dir = new_run_dir(a.name)
    (run_dir / "status.txt").write_text("training\n")
    snapshot(run_dir, Path(a.config), real_dir, overrides)
    shutil.copy2(a.data, run_dir / "snapshot" / "train_data.yaml")
    synth_meta = Path(a.data).parent / "meta.csv"
    if synth_meta.exists():
        shutil.copy2(synth_meta, run_dir / "snapshot" / "synthetic_meta.csv")
    print("run dir:", run_dir, flush=True)

    train(cfg, a.data, run_dir)
    (run_dir / "status.txt").write_text("evaluating\n")
    evaluate(run_dir, real_dir, cfg)
    for split in TEST_SETS:
        error_gallery(run_dir, real_dir, split, cfg)
    write_summary(run_dir, a.name, a.notes)
    (run_dir / "status.txt").write_text("done\n")
    print("done:", run_dir / "summary.md", flush=True)


if __name__ == "__main__":
    main()
