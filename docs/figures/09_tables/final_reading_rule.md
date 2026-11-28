# Reading rule per pair (mAP50-95): supported only if the seed ranges do not overlap

| pair        | split       | class    | diff_of_means   | range_a     | range_b     | verdict                  |
|:------------|:------------|:---------|:----------------|:------------|:------------|:-------------------------|
| A vs B      | test_easy   | all      | +0.063          | 0.693-0.713 | 0.753-0.778 | supported (B higher)     |
| A vs B      | test_easy   | knife    | +0.183          | 0.281-0.339 | 0.463-0.521 | supported (B higher)     |
| A vs B      | test_easy   | wrench   | -0.013          | 0.942-0.949 | 0.918-0.945 | inconclusive             |
| A vs B      | test_easy   | scissors | +0.020          | 0.848-0.867 | 0.875-0.881 | supported (B higher)     |
| A vs B      | test_hard   | all      | +0.021          | 0.751-0.757 | 0.771-0.780 | supported (B higher)     |
| A vs B      | test_hard   | knife    | +0.041          | 0.528-0.538 | 0.560-0.588 | supported (B higher)     |
| A vs B      | test_hard   | wrench   | +0.009          | 0.905-0.910 | 0.914-0.920 | supported (B higher)     |
| A vs B      | test_hard   | scissors | +0.014          | 0.811-0.822 | 0.831-0.834 | supported (B higher)     |
| A vs B      | test_hidden | all      | +0.018          | 0.598-0.630 | 0.616-0.646 | inconclusive             |
| A vs B      | test_hidden | knife    | +0.034          | 0.288-0.361 | 0.336-0.392 | inconclusive             |
| A vs B      | test_hidden | wrench   | +0.004          | 0.938-0.947 | 0.943-0.948 | inconclusive             |
| A vs B      | test_hidden | scissors | +0.015          | 0.541-0.584 | 0.562-0.598 | inconclusive             |
| A vs B+     | test_easy   | all      | +0.048          | 0.693-0.713 | 0.746-0.756 | supported (B+ higher)    |
| A vs B+     | test_easy   | knife    | +0.136          | 0.281-0.339 | 0.414-0.458 | supported (B+ higher)    |
| A vs B+     | test_easy   | wrench   | -0.005          | 0.942-0.949 | 0.927-0.951 | inconclusive             |
| A vs B+     | test_easy   | scissors | +0.013          | 0.848-0.867 | 0.864-0.875 | inconclusive             |
| A vs B+     | test_hard   | all      | +0.016          | 0.751-0.757 | 0.766-0.774 | supported (B+ higher)    |
| A vs B+     | test_hard   | knife    | +0.028          | 0.528-0.538 | 0.555-0.573 | supported (B+ higher)    |
| A vs B+     | test_hard   | wrench   | +0.008          | 0.905-0.910 | 0.917-0.917 | supported (B+ higher)    |
| A vs B+     | test_hard   | scissors | +0.013          | 0.811-0.822 | 0.825-0.836 | supported (B+ higher)    |
| A vs B+     | test_hidden | all      | +0.003          | 0.598-0.630 | 0.602-0.623 | inconclusive             |
| A vs B+     | test_hidden | knife    | +0.020          | 0.288-0.361 | 0.312-0.364 | inconclusive             |
| A vs B+     | test_hidden | wrench   | -0.001          | 0.938-0.947 | 0.935-0.945 | inconclusive             |
| A vs B+     | test_hidden | scissors | -0.010          | 0.541-0.584 | 0.541-0.563 | inconclusive             |
| A vs C3     | test_easy   | all      | +0.065          | 0.693-0.713 | 0.764-0.779 | supported (C3 higher)    |
| A vs C3     | test_easy   | knife    | +0.181          | 0.281-0.339 | 0.465-0.506 | supported (C3 higher)    |
| A vs C3     | test_easy   | wrench   | -0.009          | 0.942-0.949 | 0.922-0.946 | inconclusive             |
| A vs C3     | test_easy   | scissors | +0.025          | 0.848-0.867 | 0.875-0.886 | supported (C3 higher)    |
| A vs C3     | test_hard   | all      | +0.023          | 0.751-0.757 | 0.771-0.783 | supported (C3 higher)    |
| A vs C3     | test_hard   | knife    | +0.046          | 0.528-0.538 | 0.570-0.598 | supported (C3 higher)    |
| A vs C3     | test_hard   | wrench   | +0.010          | 0.905-0.910 | 0.917-0.922 | supported (C3 higher)    |
| A vs C3     | test_hard   | scissors | +0.014          | 0.811-0.822 | 0.827-0.835 | supported (C3 higher)    |
| A vs C3     | test_hidden | all      | +0.009          | 0.598-0.630 | 0.610-0.623 | inconclusive             |
| A vs C3     | test_hidden | knife    | +0.026          | 0.288-0.361 | 0.336-0.355 | inconclusive             |
| A vs C3     | test_hidden | wrench   | -0.006          | 0.938-0.947 | 0.930-0.944 | inconclusive             |
| A vs C3     | test_hidden | scissors | +0.007          | 0.541-0.584 | 0.546-0.588 | inconclusive             |
| A vs D3     | test_easy   | all      | +0.047          | 0.693-0.713 | 0.740-0.758 | supported (D3 higher)    |
| A vs D3     | test_easy   | knife    | +0.129          | 0.281-0.339 | 0.397-0.464 | supported (D3 higher)    |
| A vs D3     | test_easy   | wrench   | -0.008          | 0.942-0.949 | 0.932-0.944 | inconclusive             |
| A vs D3     | test_easy   | scissors | +0.021          | 0.848-0.867 | 0.878-0.879 | supported (D3 higher)    |
| A vs D3     | test_hard   | all      | +0.014          | 0.751-0.757 | 0.760-0.772 | supported (D3 higher)    |
| A vs D3     | test_hard   | knife    | +0.021          | 0.528-0.538 | 0.530-0.570 | inconclusive             |
| A vs D3     | test_hard   | wrench   | +0.008          | 0.905-0.910 | 0.915-0.918 | supported (D3 higher)    |
| A vs D3     | test_hard   | scissors | +0.013          | 0.811-0.822 | 0.830-0.832 | supported (D3 higher)    |
| A vs D3     | test_hidden | all      | +0.001          | 0.598-0.630 | 0.608-0.616 | inconclusive             |
| A vs D3     | test_hidden | knife    | +0.013          | 0.288-0.361 | 0.314-0.346 | inconclusive             |
| A vs D3     | test_hidden | wrench   | -0.002          | 0.938-0.947 | 0.933-0.943 | inconclusive             |
| A vs D3     | test_hidden | scissors | -0.007          | 0.541-0.584 | 0.534-0.570 | inconclusive             |
| B vs B+     | test_easy   | all      | -0.016          | 0.753-0.778 | 0.746-0.756 | inconclusive             |
| B vs B+     | test_easy   | knife    | -0.047          | 0.463-0.521 | 0.414-0.458 | supported (B higher)     |
| B vs B+     | test_easy   | wrench   | +0.008          | 0.918-0.945 | 0.927-0.951 | inconclusive             |
| B vs B+     | test_easy   | scissors | -0.008          | 0.875-0.881 | 0.864-0.875 | supported (B higher)     |
| B vs B+     | test_hard   | all      | -0.005          | 0.771-0.780 | 0.766-0.774 | inconclusive             |
| B vs B+     | test_hard   | knife    | -0.014          | 0.560-0.588 | 0.555-0.573 | inconclusive             |
| B vs B+     | test_hard   | wrench   | -0.000          | 0.914-0.920 | 0.917-0.917 | inconclusive             |
| B vs B+     | test_hard   | scissors | -0.001          | 0.831-0.834 | 0.825-0.836 | inconclusive             |
| B vs B+     | test_hidden | all      | -0.014          | 0.616-0.646 | 0.602-0.623 | inconclusive             |
| B vs B+     | test_hidden | knife    | -0.014          | 0.336-0.392 | 0.312-0.364 | inconclusive             |
| B vs B+     | test_hidden | wrench   | -0.005          | 0.943-0.948 | 0.935-0.945 | inconclusive             |
| B vs B+     | test_hidden | scissors | -0.025          | 0.562-0.598 | 0.541-0.563 | inconclusive             |
| B+ vs C3    | test_easy   | all      | +0.018          | 0.746-0.756 | 0.764-0.779 | supported (C3 higher)    |
| B+ vs C3    | test_easy   | knife    | +0.046          | 0.414-0.458 | 0.465-0.506 | supported (C3 higher)    |
| B+ vs C3    | test_easy   | wrench   | -0.004          | 0.927-0.951 | 0.922-0.946 | inconclusive             |
| B+ vs C3    | test_easy   | scissors | +0.012          | 0.864-0.875 | 0.875-0.886 | supported (C3 higher)    |
| B+ vs C3    | test_hard   | all      | +0.007          | 0.766-0.774 | 0.771-0.783 | inconclusive             |
| B+ vs C3    | test_hard   | knife    | +0.019          | 0.555-0.573 | 0.570-0.598 | inconclusive             |
| B+ vs C3    | test_hard   | wrench   | +0.002          | 0.917-0.917 | 0.917-0.922 | inconclusive             |
| B+ vs C3    | test_hard   | scissors | +0.000          | 0.825-0.836 | 0.827-0.835 | inconclusive             |
| B+ vs C3    | test_hidden | all      | +0.006          | 0.602-0.623 | 0.610-0.623 | inconclusive             |
| B+ vs C3    | test_hidden | knife    | +0.006          | 0.312-0.364 | 0.336-0.355 | inconclusive             |
| B+ vs C3    | test_hidden | wrench   | -0.005          | 0.935-0.945 | 0.930-0.944 | inconclusive             |
| B+ vs C3    | test_hidden | scissors | +0.017          | 0.541-0.563 | 0.546-0.588 | inconclusive             |
| C3 vs D3    | test_easy   | all      | -0.018          | 0.764-0.779 | 0.740-0.758 | supported (C3 higher)    |
| C3 vs D3    | test_easy   | knife    | -0.052          | 0.465-0.506 | 0.397-0.464 | supported (C3 higher)    |
| C3 vs D3    | test_easy   | wrench   | +0.001          | 0.922-0.946 | 0.932-0.944 | inconclusive             |
| C3 vs D3    | test_easy   | scissors | -0.003          | 0.875-0.886 | 0.878-0.879 | inconclusive             |
| C3 vs D3    | test_hard   | all      | -0.009          | 0.771-0.783 | 0.760-0.772 | inconclusive             |
| C3 vs D3    | test_hard   | knife    | -0.025          | 0.570-0.598 | 0.530-0.570 | supported (C3 higher)    |
| C3 vs D3    | test_hard   | wrench   | -0.002          | 0.917-0.922 | 0.915-0.918 | inconclusive             |
| C3 vs D3    | test_hard   | scissors | -0.001          | 0.827-0.835 | 0.830-0.832 | inconclusive             |
| C3 vs D3    | test_hidden | all      | -0.008          | 0.610-0.623 | 0.608-0.616 | inconclusive             |
| C3 vs D3    | test_hidden | knife    | -0.013          | 0.336-0.355 | 0.314-0.346 | inconclusive             |
| C3 vs D3    | test_hidden | wrench   | +0.004          | 0.930-0.944 | 0.933-0.943 | inconclusive             |
| C3 vs D3    | test_hidden | scissors | -0.013          | 0.546-0.588 | 0.534-0.570 | inconclusive             |
| B vs C3     | test_easy   | all      | +0.002          | 0.753-0.778 | 0.764-0.779 | inconclusive             |
| B vs C3     | test_easy   | knife    | -0.002          | 0.463-0.521 | 0.465-0.506 | inconclusive             |
| B vs C3     | test_easy   | wrench   | +0.004          | 0.918-0.945 | 0.922-0.946 | inconclusive             |
| B vs C3     | test_easy   | scissors | +0.004          | 0.875-0.881 | 0.875-0.886 | inconclusive             |
| B vs C3     | test_hard   | all      | +0.002          | 0.771-0.780 | 0.771-0.783 | inconclusive             |
| B vs C3     | test_hard   | knife    | +0.005          | 0.560-0.588 | 0.570-0.598 | inconclusive             |
| B vs C3     | test_hard   | wrench   | +0.001          | 0.914-0.920 | 0.917-0.922 | inconclusive             |
| B vs C3     | test_hard   | scissors | -0.001          | 0.831-0.834 | 0.827-0.835 | inconclusive             |
| B vs C3     | test_hidden | all      | -0.009          | 0.616-0.646 | 0.610-0.623 | inconclusive             |
| B vs C3     | test_hidden | knife    | -0.008          | 0.336-0.392 | 0.336-0.355 | inconclusive             |
| B vs C3     | test_hidden | wrench   | -0.010          | 0.943-0.948 | 0.930-0.944 | inconclusive             |
| B vs C3     | test_hidden | scissors | -0.008          | 0.562-0.598 | 0.546-0.588 | inconclusive             |
| C3 vs C3-g1 | test_easy   | all      | -0.012          | 0.764-0.779 | 0.754-0.761 | supported (C3 higher)    |
| C3 vs C3-g1 | test_easy   | knife    | -0.021          | 0.465-0.506 | 0.437-0.488 | inconclusive             |
| C3 vs C3-g1 | test_easy   | wrench   | -0.013          | 0.922-0.946 | 0.904-0.945 | inconclusive             |
| C3 vs C3-g1 | test_easy   | scissors | -0.003          | 0.875-0.886 | 0.875-0.882 | inconclusive             |
| C3 vs C3-g1 | test_hard   | all      | -0.003          | 0.771-0.783 | 0.768-0.777 | inconclusive             |
| C3 vs C3-g1 | test_hard   | knife    | -0.007          | 0.570-0.598 | 0.549-0.588 | inconclusive             |
| C3 vs C3-g1 | test_hard   | wrench   | -0.001          | 0.917-0.922 | 0.915-0.922 | inconclusive             |
| C3 vs C3-g1 | test_hard   | scissors | -0.002          | 0.827-0.835 | 0.825-0.833 | inconclusive             |
| C3 vs C3-g1 | test_hidden | all      | -0.003          | 0.610-0.623 | 0.609-0.620 | inconclusive             |
| C3 vs C3-g1 | test_hidden | knife    | -0.017          | 0.336-0.355 | 0.323-0.339 | inconclusive             |
| C3 vs C3-g1 | test_hidden | wrench   | +0.006          | 0.930-0.944 | 0.940-0.943 | inconclusive             |
| C3 vs C3-g1 | test_hidden | scissors | +0.003          | 0.546-0.588 | 0.560-0.582 | inconclusive             |
| B+ vs C3-g1 | test_easy   | all      | +0.005          | 0.746-0.756 | 0.754-0.761 | inconclusive             |
| B+ vs C3-g1 | test_easy   | knife    | +0.025          | 0.414-0.458 | 0.437-0.488 | inconclusive             |
| B+ vs C3-g1 | test_easy   | wrench   | -0.018          | 0.927-0.951 | 0.904-0.945 | inconclusive             |
| B+ vs C3-g1 | test_easy   | scissors | +0.009          | 0.864-0.875 | 0.875-0.882 | supported (C3-g1 higher) |
| B+ vs C3-g1 | test_hard   | all      | +0.004          | 0.766-0.774 | 0.768-0.777 | inconclusive             |
| B+ vs C3-g1 | test_hard   | knife    | +0.011          | 0.555-0.573 | 0.549-0.588 | inconclusive             |
| B+ vs C3-g1 | test_hard   | wrench   | +0.001          | 0.917-0.917 | 0.915-0.922 | inconclusive             |
| B+ vs C3-g1 | test_hard   | scissors | -0.001          | 0.825-0.836 | 0.825-0.833 | inconclusive             |
| B+ vs C3-g1 | test_hidden | all      | +0.003          | 0.602-0.623 | 0.609-0.620 | inconclusive             |
| B+ vs C3-g1 | test_hidden | knife    | -0.010          | 0.312-0.364 | 0.323-0.339 | inconclusive             |
| B+ vs C3-g1 | test_hidden | wrench   | +0.001          | 0.935-0.945 | 0.940-0.943 | inconclusive             |
| B+ vs C3-g1 | test_hidden | scissors | +0.019          | 0.541-0.563 | 0.560-0.582 | inconclusive             |
| C3-g1 vs D3 | test_easy   | all      | -0.006          | 0.754-0.761 | 0.740-0.758 | inconclusive             |
| C3-g1 vs D3 | test_easy   | knife    | -0.031          | 0.437-0.488 | 0.397-0.464 | inconclusive             |
| C3-g1 vs D3 | test_easy   | wrench   | +0.014          | 0.904-0.945 | 0.932-0.944 | inconclusive             |
| C3-g1 vs D3 | test_easy   | scissors | -0.000          | 0.875-0.882 | 0.878-0.879 | inconclusive             |
| C3-g1 vs D3 | test_hard   | all      | -0.006          | 0.768-0.777 | 0.760-0.772 | inconclusive             |
| C3-g1 vs D3 | test_hard   | knife    | -0.018          | 0.549-0.588 | 0.530-0.570 | inconclusive             |
| C3-g1 vs D3 | test_hard   | wrench   | -0.001          | 0.915-0.922 | 0.915-0.918 | inconclusive             |
| C3-g1 vs D3 | test_hard   | scissors | +0.001          | 0.825-0.833 | 0.830-0.832 | inconclusive             |
| C3-g1 vs D3 | test_hidden | all      | -0.005          | 0.609-0.620 | 0.608-0.616 | inconclusive             |
| C3-g1 vs D3 | test_hidden | knife    | +0.004          | 0.323-0.339 | 0.314-0.346 | inconclusive             |
| C3-g1 vs D3 | test_hidden | wrench   | -0.003          | 0.940-0.943 | 0.933-0.943 | inconclusive             |
| C3-g1 vs D3 | test_hidden | scissors | -0.016          | 0.560-0.582 | 0.534-0.570 | inconclusive             |
| C3 vs E     | test_easy   | all      | -0.013          | 0.764-0.779 | 0.752-0.759 | supported (C3 higher)    |
| C3 vs E     | test_easy   | knife    | -0.026          | 0.465-0.506 | 0.452-0.479 | inconclusive             |
| C3 vs E     | test_easy   | wrench   | -0.007          | 0.922-0.946 | 0.916-0.940 | inconclusive             |
| C3 vs E     | test_easy   | scissors | -0.005          | 0.875-0.886 | 0.864-0.885 | inconclusive             |
| C3 vs E     | test_hard   | all      | -0.006          | 0.771-0.783 | 0.768-0.773 | inconclusive             |
| C3 vs E     | test_hard   | knife    | -0.011          | 0.570-0.598 | 0.565-0.575 | inconclusive             |
| C3 vs E     | test_hard   | wrench   | +0.001          | 0.917-0.922 | 0.917-0.922 | inconclusive             |
| C3 vs E     | test_hard   | scissors | -0.007          | 0.827-0.835 | 0.822-0.827 | supported (C3 higher)    |
| C3 vs E     | test_hidden | all      | -0.007          | 0.610-0.623 | 0.597-0.619 | inconclusive             |
| C3 vs E     | test_hidden | knife    | -0.022          | 0.336-0.355 | 0.302-0.355 | inconclusive             |
| C3 vs E     | test_hidden | wrench   | -0.004          | 0.930-0.944 | 0.925-0.938 | inconclusive             |
| C3 vs E     | test_hidden | scissors | +0.004          | 0.546-0.588 | 0.563-0.590 | inconclusive             |
| B+ vs F     | test_easy   | all      | +0.012          | 0.746-0.756 | 0.745-0.783 | inconclusive             |
| B+ vs F     | test_easy   | knife    | +0.036          | 0.414-0.458 | 0.419-0.527 | inconclusive             |
| B+ vs F     | test_easy   | wrench   | -0.005          | 0.927-0.951 | 0.932-0.940 | inconclusive             |
| B+ vs F     | test_easy   | scissors | +0.004          | 0.864-0.875 | 0.863-0.883 | inconclusive             |
| B+ vs F     | test_hard   | all      | +0.004          | 0.766-0.774 | 0.769-0.778 | inconclusive             |
| B+ vs F     | test_hard   | knife    | +0.014          | 0.555-0.573 | 0.571-0.585 | inconclusive             |
| B+ vs F     | test_hard   | wrench   | +0.000          | 0.917-0.917 | 0.912-0.923 | inconclusive             |
| B+ vs F     | test_hard   | scissors | -0.003          | 0.825-0.836 | 0.825-0.831 | inconclusive             |
| B+ vs F     | test_hidden | all      | +0.002          | 0.602-0.623 | 0.588-0.633 | inconclusive             |
| B+ vs F     | test_hidden | knife    | -0.012          | 0.312-0.364 | 0.291-0.354 | inconclusive             |
| B+ vs F     | test_hidden | wrench   | -0.008          | 0.935-0.945 | 0.932-0.935 | supported (B+ higher)    |
| B+ vs F     | test_hidden | scissors | +0.026          | 0.541-0.563 | 0.542-0.609 | inconclusive             |
