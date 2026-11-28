# RWSC-Fusion reimplementation settings

| RWSC-Fusion setting   | value                                                                  |
|:----------------------|:-----------------------------------------------------------------------|
| architecture          | shared encoder (Conv-EA-Dense-Conv), RWSC module or concat, 2 decoders |
| parameters            | 0.67M (RWSC), 0.41M (concat)                                           |
| channels              | 64 (32 into EA-Dense, growth 16)                                       |
| training data         | 96,000 random 256x256 triplets (44 items x PIDray backgrounds)         |
| iterations / batch    | 12,000 / 8                                                             |
| optimiser             | Adam 1e-4, cosine decay, grad clip 1.0                                 |
| precision             | bf16 autocast, losses fp32                                             |
| losses                | 30 x L_LL + L_CSD + L_recon (w1 = w2 = 1)                              |
| training time         | 50.5 min (RWSC), 40.4 min (concat), RTX 5070                           |
| inference             | native resolution crop around item, pasted back                        |
