# Synthesis quality: FID/KID of item crops; network background preservation

| method               | FID   | KID x1000    | bg MAE       | bg PSNR dB   |
|:---------------------|:------|:-------------|:-------------|:-------------|
| B multiplicative TIP | 22.69 | 3.84 +- 0.55 | 0 (bag kept) | inf          |
| C RWSC-Fusion        | 23.6  | 4.72 +- 0.58 | 6.11         | 28.54        |
| D concat ablation    | 24.69 | 6.35 +- 0.70 | 12.181       | 21.3         |
