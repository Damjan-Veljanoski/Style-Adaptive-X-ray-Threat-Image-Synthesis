# Fusion-loss tests on calibrated items (train-split image gates only)

Settings are the differences from the v2 losses (λ_LL 30, one 7×7 luminance window, ε 10⁻⁴, global L_CSD, no log-gradient or background term). Colour check on 48 random triplets; item statistics on 360 pairings rendered on the fly. Reference = calibrated multiplicative composite.

## Colour check and gates

| run                  |   it. | settings (vs v2)                                                                    |   outMAE | G4   | R / G / B          | G5   |   HF / ref | G1   | G2   | G3 near ref.   |
|:---------------------|------:|:------------------------------------------------------------------------------------|---------:|:-----|:-------------------|:-----|-----------:|:-----|:-----|:---------------|
| t3L_base             |  6000 | v2 losses                                                                           |     7.32 | FAIL | 0.97 / 1.06 / 1.02 | pass |       1.29 | pass | FAIL | FAIL           |
| t3L_ms               |  6000 | ll_windows=[1, 3, 7]                                                                |     5.52 | FAIL | 0.97 / 1.11 / 1.01 | FAIL |       0.95 | pass | FAIL | FAIL           |
| t3L_ms_grad          |  6000 | ll_windows=[1, 3, 7], lambda_grad=10.0                                              |     5.79 | FAIL | 0.93 / 1.08 / 1.01 | FAIL |       1.05 | pass | pass | pass           |
| t3L_ms_grad_csdmask  |  6000 | lambda_bg=1.0, ll_windows=[1, 3, 7], lambda_grad=10.0, csd=masked                   |     5.22 | FAIL | 0.92 / 1.11 / 1.01 | FAIL |       1.04 | pass | pass | FAIL           |
| t3L_ms_grad_csdpoint |  6000 | lambda_bg=1.0, ll_windows=[1, 3, 7], lambda_grad=10.0, csd=pointwise                |     4.66 | FAIL | 0.98 / 1.03 / 1.02 | pass |       1.03 | pass | pass | pass           |
| t3L_ms_grad_eps6     |  6000 | ll_windows=[1, 3, 7], ll_eps=1e-06, lambda_grad=10.0                                |     5.71 | FAIL | 0.91 / 1.06 / 0.99 | FAIL |       1    | pass | pass | FAIL           |
| t3L_point_eps6_bg10  |  6000 | lambda_bg=10.0, ll_windows=[1, 3, 7], ll_eps=1e-06, lambda_grad=10.0, csd=pointwise |     3.23 | FAIL | 0.96 / 1.02 / 1.00 | pass |       0.99 | pass | pass | pass           |
| t3L_point_bg10       |  6000 | lambda_bg=10.0, ll_windows=[1, 3, 7], lambda_grad=10.0, csd=pointwise               |     3.27 | FAIL | 0.98 / 1.03 / 1.02 | pass |       1.03 | pass | pass | pass           |
| t3L_point_eps6_bg30  |  6000 | lambda_bg=30.0, ll_windows=[1, 3, 7], ll_eps=1e-06, lambda_grad=10.0, csd=pointwise |     3.06 | FAIL | 0.94 / 1.01 / 0.99 | pass |       0.98 | pass | pass | pass           |
| t3L_noamp2           |  6000 | amp=False                                                                           |     7.68 | FAIL | 0.99 / 1.05 / 1.01 | pass |       1.31 | pass | FAIL | FAIL           |

## Item statistics per class

| run                  | knife S / V (Δ to ref.)   | wrench S / V (Δ to ref.)   | scissors S / V (Δ to ref.)   |   knife bright |   wrench bright |   scissors bright |   knife HF |   wrench HF |   scissors HF |
|:---------------------|:--------------------------|:---------------------------|:-----------------------------|---------------:|----------------:|------------------:|-----------:|------------:|--------------:|
| t3L_base             | 205 / 122 (+33 / +15)     | 225 / 62 (+26 / +14)       | 155 / 185 (+47 / +22)        |          0.122 |           0.042 |             0.539 |        7.7 |         5.3 |          12.1 |
| t3L_ms               | 196 / 117 (+24 / +10)     | 218 / 65 (+20 / +17)       | 140 / 176 (+32 / +12)        |          0.063 |           0.031 |             0.431 |        4.8 |         4   |           9.4 |
| t3L_ms_grad          | 186 / 112 (+14 / +4)      | 212 / 52 (+13 / +4)        | 121 / 162 (+13 / -2)         |          0.032 |           0.032 |             0.298 |        5.3 |         4.3 |           9.8 |
| t3L_ms_grad_csdmask  | 188 / 113 (+15 / +5)      | 216 / 54 (+18 / +6)        | 120 / 162 (+12 / -1)         |          0.028 |           0.03  |             0.287 |        5.3 |         4.4 |           9.7 |
| t3L_ms_grad_csdpoint | 175 / 109 (+3 / +1)       | 195 / 49 (-4 / +1)         | 111 / 161 (+3 / -2)          |          0.034 |           0.032 |             0.314 |        5.1 |         4.3 |           9.7 |
| t3L_ms_grad_eps6     | 188 / 109 (+15 / +1)      | 214 / 48 (+15 / -0)        | 122 / 159 (+15 / -4)         |          0.027 |           0.027 |             0.279 |        5   |         4.1 |           9.4 |
| t3L_point_eps6_bg10  | 177 / 107 (+5 / -1)       | 203 / 46 (+5 / -2)         | 111 / 159 (+3 / -5)          |          0.03  |           0.03  |             0.293 |        4.9 |         4   |           9.3 |
| t3L_point_bg10       | 175 / 110 (+2 / +2)       | 195 / 49 (-4 / +1)         | 111 / 162 (+4 / -2)          |          0.035 |           0.034 |             0.316 |        5   |         4.2 |           9.7 |
| t3L_point_eps6_bg30  | 177 / 107 (+5 / -1)       | 203 / 47 (+5 / -1)         | 112 / 157 (+4 / -6)          |          0.026 |           0.029 |             0.271 |        4.8 |         4   |           9.3 |
| t3L_noamp2           | 206 / 122 (+34 / +14)     | 225 / 62 (+26 / +14)       | 157 / 185 (+49 / +21)        |          0.125 |           0.037 |             0.537 |        7.7 |         5.5 |          12.1 |

## Gate G3, second condition (unattainable for wrench and nearly so for scissors, L-018)

| run                  | knife G3 not further from real than B   | wrench G3 not further from real than B   | scissors G3 not further from real than B   |
|:---------------------|:----------------------------------------|:-----------------------------------------|:-------------------------------------------|
| t3L_base             | FAIL                                    | FAIL                                     | FAIL                                       |
| t3L_ms               | pass                                    | FAIL                                     | FAIL                                       |
| t3L_ms_grad          | pass                                    | FAIL                                     | FAIL                                       |
| t3L_ms_grad_csdmask  | pass                                    | FAIL                                     | FAIL                                       |
| t3L_ms_grad_csdpoint | pass                                    | FAIL                                     | FAIL                                       |
| t3L_ms_grad_eps6     | pass                                    | FAIL                                     | FAIL                                       |
| t3L_point_eps6_bg10  | pass                                    | FAIL                                     | FAIL                                       |
| t3L_point_bg10       | pass                                    | FAIL                                     | FAIL                                       |
| t3L_point_eps6_bg30  | pass                                    | FAIL                                     | FAIL                                       |
| t3L_noamp2           | FAIL                                    | FAIL                                     | FAIL                                       |
