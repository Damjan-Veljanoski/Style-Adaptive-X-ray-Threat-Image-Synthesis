# expC_rwsc

Run directory: `runs/detect/expC_rwsc`  
Created: 2026-10-24T23:18:21

Experiment C: real PIDray training images + 3,000 RWSC-Fusion composites (runs/rwsc/rwsc, lambda_ll 30, L-016). Pairings v2 (L-015).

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

- train: 92.5 min (ok)
- eval: 2.5 min (ok)

## Training

- epochs run: 50
- best epoch (val mAP50-95): 49 (mAP50-95 0.8907, mAP50 0.9739)
- last epoch val mAP50-95: 0.8906

## mAP50-95

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.8908 |  0.8967 |   0.9435 |     0.8322 |
| test_easy   | 0.7306 |  0.3838 |   0.9185 |     0.8895 |
| test_hard   | 0.7595 |  0.5377 |   0.9153 |     0.8254 |
| test_hidden | 0.5986 |  0.3185 |   0.9405 |     0.5368 |

## mAP50

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9737 |  0.9562 |   0.9893 |     0.9757 |
| test_easy   | 0.8391 |  0.5877 |   0.9510 |     0.9786 |
| test_hard   | 0.8760 |  0.6875 |   0.9818 |     0.9587 |
| test_hidden | 0.7212 |  0.4011 |   0.9875 |     0.7749 |

## precision

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9653 |  0.9394 |   0.9803 |     0.9761 |
| test_easy   | 0.8125 |  0.7583 |   0.7489 |     0.9302 |
| test_hard   | 0.9288 |  0.8546 |   0.9637 |     0.9682 |
| test_hidden | 0.8710 |  0.9199 |   0.9791 |     0.7141 |

## recall

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9376 |  0.9183 |   0.9789 |     0.9155 |
| test_easy   | 0.8096 |  0.4741 |   0.9916 |     0.9631 |
| test_hard   | 0.8167 |  0.5669 |   0.9748 |     0.9083 |
| test_hidden | 0.6615 |  0.2829 |   0.9342 |     0.7674 |

## Files

- `plots/training_curves.png`, `results.png`: losses, metrics, learning rate per epoch
- `plots/gpu_train.png`, `logs/gpu_train.csv`: GPU utilization (low = data-loading bottleneck)
- `logs/train_log.txt`, `logs/eval_log.txt`: full logs; `logs/error_*.txt` if a stage crashed
- `eval/<split>/`: confusion matrices, PR/F1 curves, predictions.json per test set
- `eval/errors_<split>.jpg/.csv`: images with the most misses and false alarms
- `snapshot/`: settings, split info, versions, pip freeze, git commit
