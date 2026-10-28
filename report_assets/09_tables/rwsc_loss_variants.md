# RWSC-Fusion loss variants (colour check, 48 held-out triplets)

| variant                  | outMAE   | inMAE_vs_mult   | R_ratio   | G_ratio   | B_ratio   |
|:-------------------------|:---------|:----------------|:----------|:----------|:----------|
| paper weights (v1)       | 18.8     | 39.5            | 1.12      | 1.21      | 0.77      |
| lambda_bg 1              | 11.4     | 48.7            | 1.11      | 1.51      | 0.47      |
| lambda_LL 10             | 12.3     | 30.9            | 0.96      | 1.22      | 0.91      |
| lambda_LL 10 + bg 1      | 9.0      | 28.9            | 0.92      | 1.22      | 0.88      |
| lambda_LL 30 (1.5k it)   | 11.7     | 19.2            | 0.95      | 1.11      | 0.95      |
| lambda_LL 30, final (C)  | 6.2      | 31.2            | 0.97      | 1.05      | 0.96      |
| concat, lambda_LL 30 (D) | 12.2     | 23.9            | 0.97      | 1.05      | 0.98      |
