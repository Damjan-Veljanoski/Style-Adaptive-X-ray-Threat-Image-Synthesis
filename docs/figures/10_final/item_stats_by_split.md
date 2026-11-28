# Real item statistics per split, next to synthetic sets (reporting only, D-005)

Up to 200 real instances per class and split (seed 0); item masks from the PIDray annotations. S, V = mean saturation / value; bright = share V > 200; dark = share V < 40; HF = high-frequency energy.

## knife

| group                        |   n |     S |     V |   dark |   bright |    HF |   long_side_median |
|:-----------------------------|----:|------:|------:|-------:|---------:|------:|-------------------:|
| real train (ours)            | 200 | 161.8 | 118.5 |  0.191 |    0.133 | 12.33 |                172 |
| real test_easy               | 200 | 123.6 | 181.6 |  0.038 |    0.455 | 12.64 |                174 |
| real test_hard               | 200 | 158.2 | 133.0 |  0.143 |    0.211 | 13.25 |                167 |
| real test_hidden             | 200 | 191.5 |  82.7 |  0.143 |    0.044 |  4.68 |                174 |
| synthetic multiplicative     | 120 | 116.6 | 141.5 |  0.076 |    0.214 |  7.27 |                166 |
| synthetic multiplicative_cal | 120 | 165.8 | 107.6 |  0.153 |    0.061 |  5.05 |                166 |
| synthetic rwsc_v3            | 120 | 170.6 | 109.7 |  0.138 |    0.050 |  5.37 |                166 |

## wrench

| group                        |   n |     S |    V |   dark |   bright |    HF |   long_side_median |
|:-----------------------------|----:|------:|-----:|-------:|---------:|------:|-------------------:|
| real train (ours)            | 200 | 119.4 | 58.3 |  0.625 |    0.106 | 10.15 |                196 |
| real test_easy               | 200 |  75.8 | 80.0 |  0.529 |    0.191 | 15.55 |                212 |
| real test_hard               | 200 | 165.4 | 55.0 |  0.662 |    0.087 |  8.68 |                190 |
| real test_hidden             | 200 | 216.1 | 42.8 |  0.686 |    0.017 |  3.91 |                187 |
| synthetic multiplicative     | 120 | 137.5 | 98.3 |  0.140 |    0.078 |  6.30 |                172 |
| synthetic multiplicative_cal | 120 | 194.3 | 49.1 |  0.645 |    0.037 |  4.55 |                172 |
| synthetic rwsc_v3            | 120 | 189.7 | 49.4 |  0.636 |    0.035 |  4.55 |                172 |

## scissors

| group                        |   n |     S |     V |   dark |   bright |    HF |   long_side_median |
|:-----------------------------|----:|------:|------:|-------:|---------:|------:|-------------------:|
| real train (ours)            | 200 | 127.7 | 163.4 |  0.117 |    0.433 | 11.75 |                168 |
| real test_easy               | 200 |  94.9 | 143.8 |  0.255 |    0.398 | 19.93 |                198 |
| real test_hard               | 200 | 142.0 | 145.7 |  0.155 |    0.342 | 13.71 |                184 |
| real test_hidden             | 200 | 170.2 | 115.5 |  0.120 |    0.135 |  7.04 |                157 |
| synthetic multiplicative     | 120 | 111.7 | 160.3 |  0.069 |    0.335 |  9.43 |                160 |
| synthetic multiplicative_cal | 120 | 111.7 | 160.3 |  0.069 |    0.335 |  9.43 |                160 |
| synthetic rwsc_v3            | 120 | 114.9 | 160.5 |  0.065 |    0.319 |  9.77 |                160 |
