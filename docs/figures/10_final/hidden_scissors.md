# Real scissors on test_hidden: found, lost and gained per run

503 ground-truth boxes. Outcome = class of the best prediction with IoU >= 0.5 and score >= 0.25, or missed. Lost / gained are relative to `expA_real_only`. Medians are long side / darkness of the box region (0 empty, 1 black) / labelled objects in the image.

| run | found | as knife | as wrench | missed | lost vs baseline | gained vs baseline | medians: all found | medians: lost | medians: gained |
|---|---|---|---|---|---|---|---|---|---|
| `expA_real_only` | 458 | 1 | 1 | 43 | 0 | 0 | 158 px / 0.49 / 1 | - | - |
| `expB_multiplicative` | 464 | 0 | 1 | 38 | 18 | 24 | 158 px / 0.49 / 1 | 153 px / 0.58 / 1 | 163 px / 0.57 / 1 |
| `expBp_multcal` | 454 | 3 | 1 | 45 | 25 | 21 | 158 px / 0.49 / 1 | 158 px / 0.56 / 1 | 164 px / 0.64 / 1 |
| `expC_rwsc_v3` | 442 | 3 | 1 | 57 | 35 | 19 | 159 px / 0.49 / 1 | 150 px / 0.57 / 1 | 171 px / 0.64 / 1 |
| `expD_concat_v3` | 455 | 0 | 0 | 48 | 25 | 22 | 160 px / 0.49 / 1 | 138 px / 0.55 / 1 | 171 px / 0.59 / 1 |

Never found by any run: 12 (medians 146 px / 0.56 / 1). All boxes: medians 158 px / 0.49 / 1.

## Size terciles: share found per run

| size_bin   |   n |   expA_real_only |   expB_multiplicative |   expBp_multcal |   expC_rwsc_v3 |   expD_concat_v3 |
|:-----------|----:|-----------------:|----------------------:|----------------:|---------------:|-----------------:|
| small      | 168 |            0.899 |                 0.911 |           0.875 |          0.827 |            0.839 |
| medium     | 167 |            0.922 |                 0.934 |           0.928 |          0.916 |            0.946 |
| large      | 168 |            0.911 |                 0.923 |           0.905 |          0.893 |            0.929 |

## Darkness terciles: share found per run

| dark_bin   |   n |   expA_real_only |   expB_multiplicative |   expBp_multcal |   expC_rwsc_v3 |   expD_concat_v3 |
|:-----------|----:|-----------------:|----------------------:|----------------:|---------------:|-----------------:|
| light      | 168 |            0.958 |                 0.964 |           0.958 |          0.929 |            0.946 |
| medium     | 167 |            0.94  |                 0.94  |           0.91  |          0.928 |            0.916 |
| dark       | 168 |            0.833 |                 0.863 |           0.839 |          0.78  |            0.851 |
