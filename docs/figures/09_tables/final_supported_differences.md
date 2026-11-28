# Differences supported under the reading rule (mAP50-95)

| pair        | split       | class    | diff_of_means   | range_a     | range_b     | verdict                  |
|:------------|:------------|:---------|:----------------|:------------|:------------|:-------------------------|
| A vs B      | test_easy   | all      | +0.063          | 0.693-0.713 | 0.753-0.778 | supported (B higher)     |
| A vs B      | test_easy   | knife    | +0.183          | 0.281-0.339 | 0.463-0.521 | supported (B higher)     |
| A vs B      | test_easy   | scissors | +0.020          | 0.848-0.867 | 0.875-0.881 | supported (B higher)     |
| A vs B      | test_hard   | all      | +0.021          | 0.751-0.757 | 0.771-0.780 | supported (B higher)     |
| A vs B      | test_hard   | knife    | +0.041          | 0.528-0.538 | 0.560-0.588 | supported (B higher)     |
| A vs B      | test_hard   | wrench   | +0.009          | 0.905-0.910 | 0.914-0.920 | supported (B higher)     |
| A vs B      | test_hard   | scissors | +0.014          | 0.811-0.822 | 0.831-0.834 | supported (B higher)     |
| A vs B+     | test_easy   | all      | +0.048          | 0.693-0.713 | 0.746-0.756 | supported (B+ higher)    |
| A vs B+     | test_easy   | knife    | +0.136          | 0.281-0.339 | 0.414-0.458 | supported (B+ higher)    |
| A vs B+     | test_hard   | all      | +0.016          | 0.751-0.757 | 0.766-0.774 | supported (B+ higher)    |
| A vs B+     | test_hard   | knife    | +0.028          | 0.528-0.538 | 0.555-0.573 | supported (B+ higher)    |
| A vs B+     | test_hard   | wrench   | +0.008          | 0.905-0.910 | 0.917-0.917 | supported (B+ higher)    |
| A vs B+     | test_hard   | scissors | +0.013          | 0.811-0.822 | 0.825-0.836 | supported (B+ higher)    |
| A vs C3     | test_easy   | all      | +0.065          | 0.693-0.713 | 0.764-0.779 | supported (C3 higher)    |
| A vs C3     | test_easy   | knife    | +0.181          | 0.281-0.339 | 0.465-0.506 | supported (C3 higher)    |
| A vs C3     | test_easy   | scissors | +0.025          | 0.848-0.867 | 0.875-0.886 | supported (C3 higher)    |
| A vs C3     | test_hard   | all      | +0.023          | 0.751-0.757 | 0.771-0.783 | supported (C3 higher)    |
| A vs C3     | test_hard   | knife    | +0.046          | 0.528-0.538 | 0.570-0.598 | supported (C3 higher)    |
| A vs C3     | test_hard   | wrench   | +0.010          | 0.905-0.910 | 0.917-0.922 | supported (C3 higher)    |
| A vs C3     | test_hard   | scissors | +0.014          | 0.811-0.822 | 0.827-0.835 | supported (C3 higher)    |
| A vs D3     | test_easy   | all      | +0.047          | 0.693-0.713 | 0.740-0.758 | supported (D3 higher)    |
| A vs D3     | test_easy   | knife    | +0.129          | 0.281-0.339 | 0.397-0.464 | supported (D3 higher)    |
| A vs D3     | test_easy   | scissors | +0.021          | 0.848-0.867 | 0.878-0.879 | supported (D3 higher)    |
| A vs D3     | test_hard   | all      | +0.014          | 0.751-0.757 | 0.760-0.772 | supported (D3 higher)    |
| A vs D3     | test_hard   | wrench   | +0.008          | 0.905-0.910 | 0.915-0.918 | supported (D3 higher)    |
| A vs D3     | test_hard   | scissors | +0.013          | 0.811-0.822 | 0.830-0.832 | supported (D3 higher)    |
| B vs B+     | test_easy   | knife    | -0.047          | 0.463-0.521 | 0.414-0.458 | supported (B higher)     |
| B vs B+     | test_easy   | scissors | -0.008          | 0.875-0.881 | 0.864-0.875 | supported (B higher)     |
| B+ vs C3    | test_easy   | all      | +0.018          | 0.746-0.756 | 0.764-0.779 | supported (C3 higher)    |
| B+ vs C3    | test_easy   | knife    | +0.046          | 0.414-0.458 | 0.465-0.506 | supported (C3 higher)    |
| B+ vs C3    | test_easy   | scissors | +0.012          | 0.864-0.875 | 0.875-0.886 | supported (C3 higher)    |
| C3 vs D3    | test_easy   | all      | -0.018          | 0.764-0.779 | 0.740-0.758 | supported (C3 higher)    |
| C3 vs D3    | test_easy   | knife    | -0.052          | 0.465-0.506 | 0.397-0.464 | supported (C3 higher)    |
| C3 vs D3    | test_hard   | knife    | -0.025          | 0.570-0.598 | 0.530-0.570 | supported (C3 higher)    |
| C3 vs C3-g1 | test_easy   | all      | -0.012          | 0.764-0.779 | 0.754-0.761 | supported (C3 higher)    |
| B+ vs C3-g1 | test_easy   | scissors | +0.009          | 0.864-0.875 | 0.875-0.882 | supported (C3-g1 higher) |
| C3 vs E     | test_easy   | all      | -0.013          | 0.764-0.779 | 0.752-0.759 | supported (C3 higher)    |
| C3 vs E     | test_hard   | scissors | -0.007          | 0.827-0.835 | 0.822-0.827 | supported (C3 higher)    |
| B+ vs F     | test_hidden | wrench   | -0.008          | 0.935-0.945 | 0.932-0.935 | supported (B+ higher)    |
