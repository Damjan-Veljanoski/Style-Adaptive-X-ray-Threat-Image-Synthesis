"""Checks after every job of the final experiments (docs/plans/final_push_agent_brief.md, section 6).

Exit code 0 = all checks passed, 1 = at least one failed (so a chain of jobs stops there). A failed
"canary" means a bug until shown otherwise; a merely low test number is a finding, not a failure.

Usage (from the repo root):
    python scripts/check_run.py detector expBp_multcal                      # a seed-0 run
    python scripts/check_run.py detector expB_multiplicative_s1 --seed0 expB_multiplicative
    python scripts/check_run.py detector expA_real_only_s1 --seed0 expA_real_only --real-only
    python scripts/check_run.py generator rwsc_v3                           # runs/rwsc/<name>
    python scripts/check_run.py rendered rwsc_v3                            # data/synth/<name>

detector   status done, no error_*.txt, no traceback / NaN / out-of-memory in the logs; 50 epochs; 14,650
           training images (11,650 with --real-only); duration within 1.5x of 97 min; canaries: validation
           mAP50-95 in 0.87-0.90, wrench mAP50-95 >= 0.90 on test_easy and test_hard, every overall test
           number within 0.04 of the seed-0 run (--seed0); and, for a synthetic condition, knife not more
           than 0.04 below Experiment A on two test sets.
generator  status done; losses.csv complete to the last iteration and finite; reconstruction loss below
           0.05 at the end; no loss term rising steadily over the last third.
rendered   3,000 images, labels and meta rows; labels byte-identical to data/synth/multiplicative; image
           sizes equal the backgrounds'; pixels more than 16 px from the item identical to the background
           (on --n-pixel-check sampled images, default 300).
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
TESTS = ["test_easy", "test_hard", "test_hidden"]


class Report:
    """Collects check results and prints them as they come."""

    def __init__(self, title: str):
        self.failed = []
        print(f"== {title}")

    def check(self, ok: bool, text: str) -> None:
        print(f"  [{'ok' if ok else 'FAIL'}] {text}")
        if not ok:
            self.failed.append(text)

    def done(self) -> int:
        print("  => " + ("all checks passed" if not self.failed else f"{len(self.failed)} check(s) FAILED"))
        return 1 if self.failed else 0


def log_problems(paths: list[Path]) -> list[str]:
    """Lines that indicate a crash in the given log files."""
    bad = []
    for p in paths:
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            low = line.lower()
            if "traceback (most recent call last)" in low or "out of memory" in low or " nan " in f" {low} ".replace(",", " "):
                bad.append(f"{p.name}: {line.strip()[:160]}")
    return bad


def metric(run: str, split: str, cls: str = "all", name: str = "mAP50-95") -> float:
    df = pd.read_csv(ROOT / "runs" / "detect" / run / "test_metrics.csv")
    return float(df[(df.split == split) & (df["class"] == cls)][name].iloc[0])


def check_detector(run: str, seed0: str | None, real_only: bool, baseline: str = "expA_real_only") -> int:
    d = ROOT / "runs" / "detect" / run
    r = Report(f"detector run {run}")
    r.check(d.is_dir(), f"run directory exists under the intended name ({d.relative_to(ROOT).as_posix()})")
    if not d.is_dir():
        return r.done()
    status = (d / "status.txt").read_text().strip() if (d / "status.txt").exists() else "missing"
    r.check(status == "done", f"status.txt = {status}")
    errors = sorted(p.name for p in (d / "logs").glob("error_*.txt"))
    r.check(not errors, f"no error_*.txt in logs ({errors or 'none'})")
    bad = log_problems([d / "logs" / "train_log.txt", d / "logs" / "eval_log.txt"])
    r.check(not bad, f"no traceback / NaN / out-of-memory in the logs ({bad[:3] or 'none'})")
    res = pd.read_csv(d / "results.csv") if (d / "results.csv").exists() else pd.DataFrame()
    r.check(len(res) == 50, f"{len(res)} epochs in results.csv (expected 50)")
    log = (d / "logs" / "train_log.txt").read_text(encoding="utf-8", errors="replace") if (d / "logs" / "train_log.txt").exists() else ""
    want = 11650 if real_only else 14650
    r.check(f"Using {want} train" in log, f"training log reports {want} training images")
    cfg = yaml.safe_load((d / "snapshot" / "detector.yaml").read_text())
    over = json.loads((d / "snapshot" / "overrides.json").read_text()) if (d / "snapshot" / "overrides.json").exists() else {}
    base_cfg = yaml.safe_load((ROOT / "configs" / "detector.yaml").read_text())
    r.check(cfg == base_cfg, "snapshot/detector.yaml equals configs/detector.yaml (settings unchanged)")
    r.check(set(over) <= {"seed"}, f"only the seed is overridden (overrides: {over or 'none'})")
    args = yaml.safe_load((d / "args.yaml").read_text()) if (d / "args.yaml").exists() else {}
    r.check(args.get("seed") == over.get("seed", cfg["seed"]), f"Ultralytics args.yaml seed = {args.get('seed')}")
    t = json.loads((d / "logs" / "timings.json").read_text()) if (d / "logs" / "timings.json").exists() else {}
    minutes = sum(v["seconds"] for v in t.values()) / 60
    r.check(0 < minutes <= 1.5 * 97, f"train + eval took {minutes:.0f} min (limit {1.5 * 97:.0f})")
    if not (d / "test_metrics.csv").exists():
        r.check(False, "test_metrics.csv exists")
        return r.done()
    val = metric(run, "val")
    r.check(0.87 <= val <= 0.90, f"canary: validation mAP50-95 {val:.4f} in 0.87-0.90")
    for split in ["test_easy", "test_hard"]:
        w = metric(run, split, "wrench")
        r.check(w >= 0.90, f"canary: wrench mAP50-95 on {split} {w:.4f} >= 0.90")
    if seed0:
        for split in TESTS:
            a, b = metric(run, split), metric(seed0, split)
            r.check(abs(a - b) <= 0.04, f"canary: overall {split} {a:.4f} within 0.04 of seed-0 run {seed0} ({b:.4f})")
    if not real_only:
        below = [s for s in TESTS if metric(run, s, "knife") < metric(baseline, s, "knife") - 0.04]
        r.check(len(below) < 2, f"knife not more than 0.04 below {baseline} on two test sets (below on: {below or 'none'})")
    print("  mAP50-95 all / knife: " + "; ".join(f"{s} {metric(run, s):.3f} / {metric(run, s, 'knife'):.3f}" for s in TESTS))
    return r.done()


def check_generator(name: str) -> int:
    d = ROOT / "runs" / "rwsc" / name
    r = Report(f"generator run {name}")
    status = (d / "status.txt").read_text().strip() if (d / "status.txt").exists() else "missing"
    r.check(status == "done", f"status.txt = {status}")
    cfg = yaml.safe_load((d / "config.yaml").read_text())
    df = pd.read_csv(d / "losses.csv")
    r.check(int(df.iteration.iloc[-1]) == cfg["iterations"], f"losses.csv ends at iteration {int(df.iteration.iloc[-1])} of {cfg['iterations']}")
    terms = [c for c in ["total", "ll", "csd", "recon", "bg", "grad"] if c in df]
    r.check(bool(np.isfinite(df[terms].to_numpy()).all()), "every loss term finite")
    tail = df[df.iteration > 0.9 * cfg["iterations"]]
    r.check(tail.recon.mean() < 0.05, f"reconstruction loss {tail.recon.mean():.4f} < 0.05 (mean of the last 10%)")
    last = df[df.iteration > cfg["iterations"] * 2 / 3]
    for c in terms:
        if last[c].abs().max() == 0:
            continue
        a, b = np.array_split(last[c].to_numpy(), 2)  # first and second half of the last third
        rise = (b.mean() - a.mean()) / max(abs(a.mean()), 1e-9)
        r.check(rise < 0.05, f"{c} not rising over the last third ({a.mean():.4f} -> {b.mean():.4f}, {rise:+.1%})")
    t = json.loads((d / "timings.json").read_text()) if (d / "timings.json").exists() else {}
    expected = 50 * 60 * cfg["iterations"] / 12000 * (1 if cfg.get("amp") else 1.9)
    r.check(0 < t.get("seconds", 0) <= 1.5 * expected + 120, f"took {t.get('seconds', 0) / 60:.1f} min (expected about {expected / 60:.0f})")
    print(f"  final (mean of the last 10%): " + ", ".join(f"{c} {tail[c].mean():.4f}" for c in terms))
    return r.done()


def check_rendered(name: str, n_pixel: int, reference: str = "multiplicative") -> int:
    import cv2
    from xray_tip import synthesis as S

    d, ref = ROOT / "data" / "synth" / name, ROOT / "data" / "synth" / reference
    r = Report(f"rendered set {name}")
    imgs, labels = sorted((d / "images").glob("*.png")), sorted((d / "labels").glob("*.txt"))
    meta = pd.read_csv(d / "meta.csv")
    r.check(len(imgs) == 3000 and len(labels) == 3000 and len(meta) == 3000,
            f"{len(imgs)} images, {len(labels)} labels, {len(meta)} meta rows (expected 3,000 each)")
    diff = [p.name for p in labels if not (ref / "labels" / p.name).exists() or p.read_bytes() != (ref / "labels" / p.name).read_bytes()]
    r.check(not diff, f"labels byte-identical to data/synth/{reference}/labels ({len(diff)} differ)")
    items = {i.instance_id: i for i in S.load_items()}
    pairs = S.load_pairings(ROOT / "data" / "synth" / "pairings.csv")
    wrong_size, changed = [], []
    for p in random.Random(0).sample(pairs, min(n_pixel, len(pairs))):
        bag, _, alpha, _ = S.place(p, items)
        img = cv2.imread(str(d / "images" / f"{p['sample_id']}.png"))
        if img is None or img.shape != bag.shape:
            wrong_size.append(p["sample_id"])
            continue
        far = cv2.dilate((alpha > 0.01).astype(np.uint8), np.ones((33, 33), np.uint8)) == 0  # > 16 px from the item
        if (img[far] != bag[far]).any():
            changed.append(p["sample_id"])
    r.check(not wrong_size, f"image sizes equal the backgrounds' ({len(wrong_size)} differ of {n_pixel} checked)")
    r.check(not changed, f"pixels more than 16 px from the item identical to the background ({len(changed)} images differ of {n_pixel} checked)")
    return r.done()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["detector", "generator", "rendered"])
    ap.add_argument("name")
    ap.add_argument("--seed0", help="detector: seed-0 run of the same condition")
    ap.add_argument("--real-only", action="store_true", help="detector: Experiment A (11,650 training images)")
    ap.add_argument("--n-pixel-check", type=int, default=300)
    a = ap.parse_args()
    if a.kind == "detector":
        code = check_detector(a.name, a.seed0, a.real_only)
    elif a.kind == "generator":
        code = check_generator(a.name)
    else:
        code = check_rendered(a.name, a.n_pixel_check)
    sys.exit(code)


if __name__ == "__main__":
    main()
