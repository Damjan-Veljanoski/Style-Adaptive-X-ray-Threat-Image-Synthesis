# Raw network output against the bag more than 8 px outside the item (300 pairings)

| model        | n   | MAE_outside_item   | PSNR_outside_item_dB   | SSIM_outside_item   |
|:-------------|:----|:-------------------|:-----------------------|:--------------------|
| rwsc_v2      | 300 | 6.11               | 28.54                  | 0.8284              |
| concat_v2    | 300 | 12.18              | 21.3                   | 0.754               |
| rwsc_v3      | 300 | 2.02               | 37.17                  | 0.9883              |
| concat_v3    | 300 | 3.009              | 34.33                  | 0.9756              |
| rwsc_v3_noea | 300 | 1.97               | 37.32                  | 0.9892              |
| rwsc_v3_adv1 | 300 | 2.267              | 37.11                  | 0.99                |
| rwsc_v3_adv2 | 300 | 1.946              | 37.64                  | 0.9887              |
| rwsc_v3_g1   | 300 | 2.305              | 36.32                  | 0.9844              |
