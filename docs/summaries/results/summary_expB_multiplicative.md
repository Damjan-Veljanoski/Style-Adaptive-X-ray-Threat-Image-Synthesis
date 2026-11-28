# expB_multiplicative

Run directory: `runs/detect/expB_multiplicative`  
Created: 2026-10-24T21:38:16

Experiment B: real PIDray training images + 3,000 multiplicative-TIP composites (1,000 per class). Pairings v2 (flip-aware item size, L-015), data/synth/pairings.csv.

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

- train: 94.4 min (ok)
- eval: 2.5 min (ok)

## Training

- epochs run: 50
- best epoch (val mAP50-95): 50 (mAP50-95 0.8942, mAP50 0.9771)
- last epoch val mAP50-95: 0.8942

## mAP50-95

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.8937 |  0.8961 |   0.9441 |     0.8411 |
| test_easy   | 0.7781 |  0.5214 |   0.9377 |     0.8751 |
| test_hard   | 0.7799 |  0.5882 |   0.9200 |     0.8313 |
| test_hidden | 0.6159 |  0.3408 |   0.9447 |     0.5621 |

## mAP50

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9771 |  0.9665 |   0.9895 |     0.9755 |
| test_easy   | 0.8984 |  0.7535 |   0.9664 |     0.9752 |
| test_hard   | 0.9008 |  0.7486 |   0.9831 |     0.9708 |
| test_hidden | 0.7434 |  0.4323 |   0.9901 |     0.8077 |

## precision

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9755 |  0.9579 |   0.9868 |     0.9818 |
| test_easy   | 0.8626 |  0.8657 |   0.7905 |     0.9316 |
| test_hard   | 0.9353 |  0.8641 |   0.9744 |     0.9673 |
| test_hidden | 0.8695 |  0.9175 |   0.9829 |     0.7082 |

## recall

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9424 |  0.9248 |   0.9845 |     0.9179 |
| test_easy   | 0.8544 |  0.6164 |   0.9916 |     0.9552 |
| test_hard   | 0.8462 |  0.6357 |   0.9805 |     0.9223 |
| test_hidden | 0.6991 |  0.3321 |   0.9621 |     0.8032 |

## Files

- `plots/training_curves.png`, `results.png`: losses, metrics, learning rate per epoch
- `plots/gpu_train.png`, `logs/gpu_train.csv`: GPU utilization (low = data-loading bottleneck)
- `logs/train_log.txt`, `logs/eval_log.txt`: full logs; `logs/error_*.txt` if a stage crashed
- `eval/<split>/`: confusion matrices, PR/F1 curves, predictions.json per test set
- `eval/errors_<split>.jpg/.csv`: images with the most misses and false alarms
- `snapshot/`: settings, split info, versions, pip freeze, git commit
