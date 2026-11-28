# expD_concat

Run directory: `runs/detect/expD_concat`  
Created: 2026-10-25T00:55:58

Experiment D (ablation): real PIDray training images + 3,000 concatenation-fusion composites (runs/rwsc/concat, lambda_ll 30). Pairings v2 (L-015).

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

- train: 91.8 min (ok)
- eval: 2.5 min (ok)

## Training

- epochs run: 50
- best epoch (val mAP50-95): 42 (mAP50-95 0.8912, mAP50 0.9746)
- last epoch val mAP50-95: 0.8911

## mAP50-95

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.8908 |  0.8934 |   0.9421 |     0.8367 |
| test_easy   | 0.7524 |  0.4207 |   0.9495 |     0.8870 |
| test_hard   | 0.7755 |  0.5798 |   0.9197 |     0.8270 |
| test_hidden | 0.6110 |  0.3348 |   0.9464 |     0.5518 |

## mAP50

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9746 |  0.9605 |   0.9896 |     0.9735 |
| test_easy   | 0.8635 |  0.6312 |   0.9833 |     0.9760 |
| test_hard   | 0.8949 |  0.7389 |   0.9822 |     0.9636 |
| test_hidden | 0.7498 |  0.4333 |   0.9912 |     0.8250 |

## precision

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9570 |  0.9213 |   0.9804 |     0.9694 |
| test_easy   | 0.8308 |  0.7996 |   0.7722 |     0.9206 |
| test_hard   | 0.9391 |  0.8808 |   0.9657 |     0.9708 |
| test_hidden | 0.8808 |  0.9566 |   0.9796 |     0.7063 |

## recall

| split       |    all |   knife |   wrench |   scissors |
|:------------|-------:|--------:|---------:|-----------:|
| val         | 0.9392 |  0.9184 |   0.9837 |     0.9154 |
| test_easy   | 0.8195 |  0.4988 |   0.9930 |     0.9667 |
| test_hard   | 0.8324 |  0.6043 |   0.9771 |     0.9157 |
| test_hidden | 0.7035 |  0.3076 |   0.9621 |     0.8410 |

## Files

- `plots/training_curves.png`, `results.png`: losses, metrics, learning rate per epoch
- `plots/gpu_train.png`, `logs/gpu_train.csv`: GPU utilization (low = data-loading bottleneck)
- `logs/train_log.txt`, `logs/eval_log.txt`: full logs; `logs/error_*.txt` if a stage crashed
- `eval/<split>/`: confusion matrices, PR/F1 curves, predictions.json per test set
- `eval/errors_<split>.jpg/.csv`: images with the most misses and false alarms
- `snapshot/`: settings, split info, versions, pip freeze, git commit
