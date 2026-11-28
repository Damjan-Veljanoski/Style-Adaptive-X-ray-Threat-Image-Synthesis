# expA_real_only

Run directory: `runs/detect/expA_real_only`  
Created: 2026-10-11T17:05:22

Experiment A: real PIDray training data only (baseline for B-D).

## Settings (`snapshot/detector.yaml`)

```yaml
model: yolo26s.pt
imgsz: 640
epochs: 50
batch: 16
seed: 0
deterministic: true
workers: 8
patience: 100
cache: false
hsv_h: 0.0
hsv_s: 0.3
hsv_v: 0.4
jpeg_aug:
  quality_min: 60
  quality_max: 95
  p: 0.5
data:
  pidray_root: pidray
  out_dir: data/pidray_yolo
  val_fraction: 0.1
  neg_ratio: 0.25
  seed: 0
```

## Environment

- device: NVIDIA GeForce RTX 5070
- torch: 2.11.0+cu128
- cuda: 12.8
- ultralytics: 8.4.175
- albumentations: 2.0.8
- python: 3.11.17

## Timings

- train: 76.5 min (ok)
- eval: 2.6 min (ok)

## Training

- epochs run: 50
- best epoch (val mAP50-95): 48 (mAP50-95 0.8787, mAP50 0.9721)
- last epoch val mAP50-95: 0.8786

## mAP50-95

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.8787 |  0.8827 |   0.9369 |     0.8163 |
| test_easy   | 0.7127 |  0.3387 |   0.9419 |     0.8575 |
| test_hard   | 0.7521 |  0.5350 |   0.9100 |     0.8111 |
| test_hidden | 0.5981 |  0.2881 |   0.9383 |     0.5679 |

## mAP50

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9721 |  0.9546 |   0.9880 |     0.9736 |
| test_easy   | 0.8265 |  0.5286 |   0.9772 |     0.9736 |
| test_hard   | 0.8768 |  0.6916 |   0.9817 |     0.9569 |
| test_hidden | 0.7271 |  0.3909 |   0.9897 |     0.8006 |

## precision

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9541 |  0.9304 |   0.9803 |     0.9515 |
| test_easy   | 0.7988 |  0.7135 |   0.8096 |     0.8732 |
| test_hard   | 0.8956 |  0.7947 |   0.9549 |     0.9373 |
| test_hidden | 0.8078 |  0.8345 |   0.9692 |     0.6197 |

## recall

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9423 |  0.9118 |   0.9847 |     0.9303 |
| test_easy   | 0.7842 |  0.3933 |   0.9958 |     0.9634 |
| test_hard   | 0.8290 |  0.5976 |   0.9714 |     0.9179 |
| test_hidden | 0.6933 |  0.2813 |   0.9661 |     0.8324 |

## Files

- `plots/training_curves.png`, `results.png`: losses, metrics, learning rate per epoch
- `plots/gpu_train.png`, `logs/gpu_train.csv`: GPU utilization (low = data-loading bottleneck)
- `logs/train_log.txt`, `logs/eval_log.txt`: full logs; `logs/error_*.txt` if a stage crashed
- `eval/<split>/`: confusion matrices, PR/F1 curves, predictions.json per test set
- `eval/errors_<split>.jpg/.csv`: images with the most misses and false alarms
- `snapshot/`: settings, split info, versions, pip freeze, git commit
