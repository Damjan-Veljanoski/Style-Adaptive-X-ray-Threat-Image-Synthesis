# Final comparison over detector seeds

Mean ± sample standard deviation over the seeds available for each condition (seeds 0, 1, 2; D-023). Reading rule: a difference between two conditions is called supported only if their seed ranges (minimum to maximum) do not overlap; otherwise it is inconclusive.

Runs: **A** = expA_real_only, expA_real_only_s1, expA_real_only_s2; **B** = expB_multiplicative, expB_multiplicative_s1, expB_multiplicative_s2; **B+** = expBp_multcal, expBp_multcal_s1, expBp_multcal_s2; **C3** = expC_rwsc_v3, expC_rwsc_v3_s1, expC_rwsc_v3_s2; **D3** = expD_concat_v3, expD_concat_v3_s1, expD_concat_v3_s2; **C v2** = expC_rwsc; **D v2** = expD_concat; **C3-g1** = expC_rwsc_v3_g1, expC_rwsc_v3_g1_s1, expC_rwsc_v3_g1_s2; **E** = expE_rwsc_v3_noea, expE_rwsc_v3_noea_s1, expE_rwsc_v3_noea_s2; **F** = expF_multnoise_cal, expF_multnoise_cal_s1, expF_multnoise_cal_s2

## mAP50-95

**val**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.881 ± 0.003  | 0.883 ± 0.002  | 0.939 ± 0.002  | 0.820 ± 0.007  |
| B + multiplicative TIP                                               | 0.892 ± 0.002  | 0.895 ± 0.003  | 0.944 ± 0.001  | 0.836 ± 0.004  |
| B+ + calibrated multiplicative                                       | 0.891 ± 0.001  | 0.893 ± 0.002  | 0.945 ± 0.000  | 0.836 ± 0.004  |
| C3 + RWSC-Fusion v3                                                  | 0.892 ± 0.004  | 0.895 ± 0.008  | 0.945 ± 0.002  | 0.836 ± 0.004  |
| D3 + concat ablation v3                                              | 0.892 ± 0.002  | 0.894 ± 0.002  | 0.946 ± 0.002  | 0.835 ± 0.005  |
| C v2 + RWSC-Fusion (first version)                                   | 0.891 (1 seed) | 0.897 (1 seed) | 0.944 (1 seed) | 0.832 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.891 (1 seed) | 0.893 (1 seed) | 0.942 (1 seed) | 0.837 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.892 ± 0.000  | 0.893 ± 0.001  | 0.947 ± 0.003  | 0.838 ± 0.003  |
| E + RWSC-Fusion v3 without edge attention                            | 0.889 ± 0.003  | 0.893 ± 0.002  | 0.943 ± 0.003  | 0.830 ± 0.004  |
| F + noise-matched calibrated multiplicative                          | 0.891 ± 0.001  | 0.891 ± 0.008  | 0.946 ± 0.002  | 0.835 ± 0.006  |

**test_easy**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.704 ± 0.010  | 0.308 ± 0.029  | 0.946 ± 0.004  | 0.857 ± 0.010  |
| B + multiplicative TIP                                               | 0.767 ± 0.013  | 0.490 ± 0.029  | 0.933 ± 0.014  | 0.878 ± 0.003  |
| B+ + calibrated multiplicative                                       | 0.752 ± 0.005  | 0.443 ± 0.026  | 0.941 ± 0.013  | 0.870 ± 0.005  |
| C3 + RWSC-Fusion v3                                                  | 0.769 ± 0.009  | 0.489 ± 0.021  | 0.937 ± 0.013  | 0.882 ± 0.006  |
| D3 + concat ablation v3                                              | 0.751 ± 0.010  | 0.437 ± 0.035  | 0.938 ± 0.006  | 0.879 ± 0.000  |
| C v2 + RWSC-Fusion (first version)                                   | 0.731 (1 seed) | 0.384 (1 seed) | 0.919 (1 seed) | 0.890 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.752 (1 seed) | 0.421 (1 seed) | 0.950 (1 seed) | 0.887 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.757 ± 0.004  | 0.468 ± 0.027  | 0.924 ± 0.021  | 0.879 ± 0.003  |
| E + RWSC-Fusion v3 without edge attention                            | 0.756 ± 0.003  | 0.462 ± 0.014  | 0.930 ± 0.013  | 0.877 ± 0.012  |
| F + noise-matched calibrated multiplicative                          | 0.763 ± 0.019  | 0.479 ± 0.055  | 0.936 ± 0.004  | 0.875 ± 0.011  |

**test_hard**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.753 ± 0.003  | 0.534 ± 0.005  | 0.909 ± 0.003  | 0.818 ± 0.006  |
| B + multiplicative TIP                                               | 0.775 ± 0.005  | 0.575 ± 0.014  | 0.917 ± 0.003  | 0.832 ± 0.002  |
| B+ + calibrated multiplicative                                       | 0.770 ± 0.004  | 0.561 ± 0.010  | 0.917 ± 0.000  | 0.831 ± 0.005  |
| C3 + RWSC-Fusion v3                                                  | 0.777 ± 0.006  | 0.580 ± 0.015  | 0.919 ± 0.003  | 0.832 ± 0.004  |
| D3 + concat ablation v3                                              | 0.768 ± 0.007  | 0.555 ± 0.021  | 0.917 ± 0.001  | 0.831 ± 0.001  |
| C v2 + RWSC-Fusion (first version)                                   | 0.760 (1 seed) | 0.538 (1 seed) | 0.915 (1 seed) | 0.825 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.776 (1 seed) | 0.580 (1 seed) | 0.920 (1 seed) | 0.827 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.774 ± 0.005  | 0.573 ± 0.021  | 0.918 ± 0.003  | 0.830 ± 0.004  |
| E + RWSC-Fusion v3 without edge attention                            | 0.771 ± 0.003  | 0.569 ± 0.005  | 0.920 ± 0.002  | 0.824 ± 0.002  |
| F + noise-matched calibrated multiplicative                          | 0.774 ± 0.004  | 0.576 ± 0.008  | 0.917 ± 0.006  | 0.828 ± 0.003  |

**test_hidden**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.609 ± 0.018  | 0.322 ± 0.036  | 0.941 ± 0.005  | 0.564 ± 0.022  |
| B + multiplicative TIP                                               | 0.627 ± 0.017  | 0.356 ± 0.031  | 0.945 ± 0.002  | 0.579 ± 0.018  |
| B+ + calibrated multiplicative                                       | 0.612 ± 0.011  | 0.342 ± 0.027  | 0.941 ± 0.005  | 0.554 ± 0.012  |
| C3 + RWSC-Fusion v3                                                  | 0.618 ± 0.007  | 0.348 ± 0.011  | 0.935 ± 0.008  | 0.571 ± 0.022  |
| D3 + concat ablation v3                                              | 0.611 ± 0.005  | 0.335 ± 0.019  | 0.939 ± 0.005  | 0.557 ± 0.020  |
| C v2 + RWSC-Fusion (first version)                                   | 0.599 (1 seed) | 0.319 (1 seed) | 0.941 (1 seed) | 0.537 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.611 (1 seed) | 0.335 (1 seed) | 0.946 (1 seed) | 0.552 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.616 ± 0.006  | 0.332 ± 0.008  | 0.942 ± 0.002  | 0.574 ± 0.012  |
| E + RWSC-Fusion v3 without edge attention                            | 0.611 ± 0.012  | 0.326 ± 0.027  | 0.932 ± 0.007  | 0.575 ± 0.013  |
| F + noise-matched calibrated multiplicative                          | 0.614 ± 0.023  | 0.330 ± 0.034  | 0.933 ± 0.001  | 0.580 ± 0.035  |

## mAP50

**val**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.973 ± 0.002  | 0.955 ± 0.002  | 0.989 ± 0.001  | 0.974 ± 0.004  |
| B + multiplicative TIP                                               | 0.975 ± 0.002  | 0.962 ± 0.004  | 0.989 ± 0.000  | 0.973 ± 0.005  |
| B+ + calibrated multiplicative                                       | 0.974 ± 0.001  | 0.961 ± 0.004  | 0.990 ± 0.000  | 0.970 ± 0.002  |
| C3 + RWSC-Fusion v3                                                  | 0.974 ± 0.002  | 0.960 ± 0.007  | 0.989 ± 0.002  | 0.973 ± 0.001  |
| D3 + concat ablation v3                                              | 0.974 ± 0.001  | 0.961 ± 0.003  | 0.990 ± 0.000  | 0.970 ± 0.003  |
| C v2 + RWSC-Fusion (first version)                                   | 0.974 (1 seed) | 0.956 (1 seed) | 0.989 (1 seed) | 0.976 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.975 (1 seed) | 0.961 (1 seed) | 0.990 (1 seed) | 0.974 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.974 ± 0.002  | 0.961 ± 0.001  | 0.990 ± 0.000  | 0.973 ± 0.006  |
| E + RWSC-Fusion v3 without edge attention                            | 0.974 ± 0.001  | 0.960 ± 0.002  | 0.989 ± 0.002  | 0.972 ± 0.002  |
| F + noise-matched calibrated multiplicative                          | 0.974 ± 0.002  | 0.961 ± 0.003  | 0.990 ± 0.001  | 0.971 ± 0.006  |

**test_easy**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.816 ± 0.011  | 0.493 ± 0.033  | 0.981 ± 0.004  | 0.972 ± 0.006  |
| B + multiplicative TIP                                               | 0.886 ± 0.013  | 0.714 ± 0.035  | 0.965 ± 0.015  | 0.977 ± 0.002  |
| B+ + calibrated multiplicative                                       | 0.872 ± 0.010  | 0.670 ± 0.037  | 0.975 ± 0.013  | 0.972 ± 0.003  |
| C3 + RWSC-Fusion v3                                                  | 0.887 ± 0.007  | 0.708 ± 0.014  | 0.974 ± 0.013  | 0.978 ± 0.003  |
| D3 + concat ablation v3                                              | 0.864 ± 0.012  | 0.645 ± 0.045  | 0.974 ± 0.008  | 0.972 ± 0.001  |
| C v2 + RWSC-Fusion (first version)                                   | 0.839 (1 seed) | 0.588 (1 seed) | 0.951 (1 seed) | 0.979 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.864 (1 seed) | 0.631 (1 seed) | 0.983 (1 seed) | 0.976 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.868 ± 0.002  | 0.670 ± 0.031  | 0.960 ± 0.023  | 0.973 ± 0.005  |
| E + RWSC-Fusion v3 without edge attention                            | 0.872 ± 0.006  | 0.677 ± 0.017  | 0.965 ± 0.014  | 0.974 ± 0.003  |
| F + noise-matched calibrated multiplicative                          | 0.881 ± 0.015  | 0.692 ± 0.044  | 0.974 ± 0.006  | 0.976 ± 0.005  |

**test_hard**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.876 ± 0.002  | 0.686 ± 0.008  | 0.981 ± 0.001  | 0.962 ± 0.004  |
| B + multiplicative TIP                                               | 0.896 ± 0.006  | 0.739 ± 0.013  | 0.982 ± 0.001  | 0.967 ± 0.003  |
| B+ + calibrated multiplicative                                       | 0.891 ± 0.005  | 0.723 ± 0.017  | 0.983 ± 0.001  | 0.967 ± 0.003  |
| C3 + RWSC-Fusion v3                                                  | 0.896 ± 0.007  | 0.739 ± 0.018  | 0.984 ± 0.002  | 0.966 ± 0.004  |
| D3 + concat ablation v3                                              | 0.887 ± 0.011  | 0.713 ± 0.032  | 0.983 ± 0.001  | 0.964 ± 0.000  |
| C v2 + RWSC-Fusion (first version)                                   | 0.876 (1 seed) | 0.688 (1 seed) | 0.982 (1 seed) | 0.959 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.895 (1 seed) | 0.739 (1 seed) | 0.982 (1 seed) | 0.964 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.893 ± 0.007  | 0.732 ± 0.024  | 0.984 ± 0.001  | 0.965 ± 0.003  |
| E + RWSC-Fusion v3 without edge attention                            | 0.891 ± 0.003  | 0.727 ± 0.010  | 0.983 ± 0.001  | 0.962 ± 0.001  |
| F + noise-matched calibrated multiplicative                          | 0.896 ± 0.002  | 0.741 ± 0.010  | 0.984 ± 0.003  | 0.964 ± 0.002  |

**test_hidden**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.737 ± 0.014  | 0.419 ± 0.031  | 0.988 ± 0.003  | 0.803 ± 0.013  |
| B + multiplicative TIP                                               | 0.749 ± 0.014  | 0.452 ± 0.031  | 0.990 ± 0.002  | 0.806 ± 0.013  |
| B+ + calibrated multiplicative                                       | 0.736 ± 0.006  | 0.430 ± 0.025  | 0.990 ± 0.003  | 0.787 ± 0.011  |
| C3 + RWSC-Fusion v3                                                  | 0.746 ± 0.011  | 0.440 ± 0.003  | 0.985 ± 0.005  | 0.814 ± 0.032  |
| D3 + concat ablation v3                                              | 0.736 ± 0.008  | 0.426 ± 0.020  | 0.987 ± 0.003  | 0.796 ± 0.019  |
| C v2 + RWSC-Fusion (first version)                                   | 0.721 (1 seed) | 0.401 (1 seed) | 0.988 (1 seed) | 0.775 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.750 (1 seed) | 0.433 (1 seed) | 0.991 (1 seed) | 0.825 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.742 ± 0.008  | 0.423 ± 0.014  | 0.987 ± 0.004  | 0.815 ± 0.013  |
| E + RWSC-Fusion v3 without edge attention                            | 0.740 ± 0.004  | 0.421 ± 0.017  | 0.983 ± 0.004  | 0.816 ± 0.006  |
| F + noise-matched calibrated multiplicative                          | 0.744 ± 0.023  | 0.422 ± 0.037  | 0.984 ± 0.004  | 0.825 ± 0.028  |

## precision

**val**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.956 ± 0.006  | 0.928 ± 0.010  | 0.980 ± 0.003  | 0.961 ± 0.010  |
| B + multiplicative TIP                                               | 0.970 ± 0.005  | 0.956 ± 0.003  | 0.982 ± 0.007  | 0.973 ± 0.008  |
| B+ + calibrated multiplicative                                       | 0.970 ± 0.006  | 0.966 ± 0.009  | 0.982 ± 0.004  | 0.963 ± 0.007  |
| C3 + RWSC-Fusion v3                                                  | 0.970 ± 0.005  | 0.961 ± 0.005  | 0.983 ± 0.005  | 0.966 ± 0.013  |
| D3 + concat ablation v3                                              | 0.970 ± 0.006  | 0.956 ± 0.011  | 0.985 ± 0.004  | 0.970 ± 0.003  |
| C v2 + RWSC-Fusion (first version)                                   | 0.965 (1 seed) | 0.939 (1 seed) | 0.980 (1 seed) | 0.976 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.957 (1 seed) | 0.921 (1 seed) | 0.980 (1 seed) | 0.969 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.965 ± 0.005  | 0.955 ± 0.013  | 0.978 ± 0.008  | 0.962 ± 0.000  |
| E + RWSC-Fusion v3 without edge attention                            | 0.968 ± 0.007  | 0.953 ± 0.016  | 0.982 ± 0.002  | 0.970 ± 0.004  |
| F + noise-matched calibrated multiplicative                          | 0.971 ± 0.011  | 0.960 ± 0.017  | 0.984 ± 0.004  | 0.969 ± 0.014  |

**test_easy**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.780 ± 0.024  | 0.659 ± 0.053  | 0.801 ± 0.012  | 0.881 ± 0.022  |
| B + multiplicative TIP                                               | 0.852 ± 0.013  | 0.833 ± 0.028  | 0.800 ± 0.031  | 0.921 ± 0.009  |
| B+ + calibrated multiplicative                                       | 0.842 ± 0.020  | 0.813 ± 0.012  | 0.797 ± 0.056  | 0.915 ± 0.018  |
| C3 + RWSC-Fusion v3                                                  | 0.860 ± 0.025  | 0.831 ± 0.023  | 0.820 ± 0.066  | 0.930 ± 0.003  |
| D3 + concat ablation v3                                              | 0.838 ± 0.027  | 0.780 ± 0.050  | 0.808 ± 0.032  | 0.925 ± 0.015  |
| C v2 + RWSC-Fusion (first version)                                   | 0.813 (1 seed) | 0.758 (1 seed) | 0.749 (1 seed) | 0.930 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.831 (1 seed) | 0.800 (1 seed) | 0.772 (1 seed) | 0.921 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.841 ± 0.033  | 0.816 ± 0.010  | 0.788 ± 0.090  | 0.920 ± 0.025  |
| E + RWSC-Fusion v3 without edge attention                            | 0.834 ± 0.006  | 0.820 ± 0.021  | 0.779 ± 0.012  | 0.903 ± 0.007  |
| F + noise-matched calibrated multiplicative                          | 0.838 ± 0.021  | 0.809 ± 0.052  | 0.790 ± 0.023  | 0.917 ± 0.011  |

**test_hard**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.903 ± 0.007  | 0.797 ± 0.007  | 0.960 ± 0.005  | 0.951 ± 0.013  |
| B + multiplicative TIP                                               | 0.929 ± 0.005  | 0.860 ± 0.010  | 0.969 ± 0.004  | 0.959 ± 0.008  |
| B+ + calibrated multiplicative                                       | 0.924 ± 0.008  | 0.846 ± 0.019  | 0.971 ± 0.005  | 0.957 ± 0.010  |
| C3 + RWSC-Fusion v3                                                  | 0.921 ± 0.006  | 0.848 ± 0.007  | 0.968 ± 0.005  | 0.947 ± 0.009  |
| D3 + concat ablation v3                                              | 0.922 ± 0.007  | 0.835 ± 0.028  | 0.974 ± 0.001  | 0.958 ± 0.007  |
| C v2 + RWSC-Fusion (first version)                                   | 0.929 (1 seed) | 0.855 (1 seed) | 0.964 (1 seed) | 0.968 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.939 (1 seed) | 0.881 (1 seed) | 0.966 (1 seed) | 0.971 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.924 ± 0.007  | 0.851 ± 0.002  | 0.970 ± 0.009  | 0.952 ± 0.014  |
| E + RWSC-Fusion v3 without edge attention                            | 0.917 ± 0.016  | 0.841 ± 0.032  | 0.967 ± 0.009  | 0.944 ± 0.009  |
| F + noise-matched calibrated multiplicative                          | 0.926 ± 0.007  | 0.854 ± 0.011  | 0.969 ± 0.003  | 0.955 ± 0.007  |

**test_hidden**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.835 ± 0.023  | 0.877 ± 0.041  | 0.967 ± 0.008  | 0.660 ± 0.045  |
| B + multiplicative TIP                                               | 0.873 ± 0.012  | 0.940 ± 0.022  | 0.979 ± 0.004  | 0.701 ± 0.049  |
| B+ + calibrated multiplicative                                       | 0.876 ± 0.005  | 0.975 ± 0.013  | 0.979 ± 0.005  | 0.675 ± 0.003  |
| C3 + RWSC-Fusion v3                                                  | 0.860 ± 0.011  | 0.938 ± 0.049  | 0.980 ± 0.002  | 0.662 ± 0.013  |
| D3 + concat ablation v3                                              | 0.879 ± 0.011  | 0.979 ± 0.007  | 0.981 ± 0.007  | 0.678 ± 0.032  |
| C v2 + RWSC-Fusion (first version)                                   | 0.871 (1 seed) | 0.920 (1 seed) | 0.979 (1 seed) | 0.714 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.881 (1 seed) | 0.957 (1 seed) | 0.980 (1 seed) | 0.706 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.881 ± 0.012  | 0.974 ± 0.022  | 0.980 ± 0.012  | 0.689 ± 0.050  |
| E + RWSC-Fusion v3 without edge attention                            | 0.857 ± 0.011  | 0.947 ± 0.022  | 0.981 ± 0.007  | 0.643 ± 0.036  |
| F + noise-matched calibrated multiplicative                          | 0.872 ± 0.005  | 0.949 ± 0.013  | 0.983 ± 0.010  | 0.686 ± 0.015  |

## recall

**val**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.941 ± 0.001  | 0.913 ± 0.002  | 0.984 ± 0.001  | 0.927 ± 0.003  |
| B + multiplicative TIP                                               | 0.945 ± 0.003  | 0.919 ± 0.009  | 0.985 ± 0.001  | 0.930 ± 0.011  |
| B+ + calibrated multiplicative                                       | 0.943 ± 0.003  | 0.919 ± 0.002  | 0.985 ± 0.003  | 0.925 ± 0.003  |
| C3 + RWSC-Fusion v3                                                  | 0.944 ± 0.011  | 0.915 ± 0.014  | 0.984 ± 0.004  | 0.933 ± 0.017  |
| D3 + concat ablation v3                                              | 0.942 ± 0.002  | 0.916 ± 0.005  | 0.981 ± 0.001  | 0.928 ± 0.007  |
| C v2 + RWSC-Fusion (first version)                                   | 0.938 (1 seed) | 0.918 (1 seed) | 0.979 (1 seed) | 0.916 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.939 (1 seed) | 0.918 (1 seed) | 0.984 (1 seed) | 0.915 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.946 ± 0.002  | 0.920 ± 0.005  | 0.985 ± 0.003  | 0.934 ± 0.005  |
| E + RWSC-Fusion v3 without edge attention                            | 0.944 ± 0.007  | 0.913 ± 0.009  | 0.982 ± 0.001  | 0.937 ± 0.017  |
| F + noise-matched calibrated multiplicative                          | 0.941 ± 0.004  | 0.917 ± 0.004  | 0.981 ± 0.005  | 0.927 ± 0.004  |

**test_easy**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.783 ± 0.005  | 0.387 ± 0.018  | 0.995 ± 0.001  | 0.967 ± 0.004  |
| B + multiplicative TIP                                               | 0.845 ± 0.008  | 0.578 ± 0.033  | 0.992 ± 0.001  | 0.965 ± 0.009  |
| B+ + calibrated multiplicative                                       | 0.834 ± 0.020  | 0.548 ± 0.052  | 0.993 ± 0.002  | 0.961 ± 0.007  |
| C3 + RWSC-Fusion v3                                                  | 0.850 ± 0.008  | 0.590 ± 0.018  | 0.992 ± 0.002  | 0.969 ± 0.005  |
| D3 + concat ablation v3                                              | 0.832 ± 0.010  | 0.544 ± 0.031  | 0.990 ± 0.002  | 0.960 ± 0.002  |
| C v2 + RWSC-Fusion (first version)                                   | 0.810 (1 seed) | 0.474 (1 seed) | 0.992 (1 seed) | 0.963 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.820 (1 seed) | 0.499 (1 seed) | 0.993 (1 seed) | 0.967 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.830 ± 0.009  | 0.541 ± 0.029  | 0.993 ± 0.002  | 0.958 ± 0.007  |
| E + RWSC-Fusion v3 without edge attention                            | 0.834 ± 0.010  | 0.542 ± 0.039  | 0.995 ± 0.001  | 0.966 ± 0.007  |
| F + noise-matched calibrated multiplicative                          | 0.846 ± 0.010  | 0.585 ± 0.030  | 0.992 ± 0.001  | 0.961 ± 0.011  |

**test_hard**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.819 ± 0.009  | 0.574 ± 0.025  | 0.968 ± 0.003  | 0.916 ± 0.002  |
| B + multiplicative TIP                                               | 0.840 ± 0.006  | 0.621 ± 0.015  | 0.976 ± 0.005  | 0.923 ± 0.002  |
| B+ + calibrated multiplicative                                       | 0.835 ± 0.013  | 0.604 ± 0.035  | 0.976 ± 0.002  | 0.926 ± 0.003  |
| C3 + RWSC-Fusion v3                                                  | 0.842 ± 0.007  | 0.618 ± 0.015  | 0.977 ± 0.005  | 0.930 ± 0.005  |
| D3 + concat ablation v3                                              | 0.833 ± 0.003  | 0.598 ± 0.014  | 0.977 ± 0.001  | 0.925 ± 0.005  |
| C v2 + RWSC-Fusion (first version)                                   | 0.817 (1 seed) | 0.567 (1 seed) | 0.975 (1 seed) | 0.908 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.832 (1 seed) | 0.604 (1 seed) | 0.977 (1 seed) | 0.916 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.842 ± 0.009  | 0.623 ± 0.028  | 0.976 ± 0.005  | 0.926 ± 0.001  |
| E + RWSC-Fusion v3 without edge attention                            | 0.838 ± 0.003  | 0.611 ± 0.012  | 0.976 ± 0.001  | 0.928 ± 0.002  |
| F + noise-matched calibrated multiplicative                          | 0.839 ± 0.006  | 0.620 ± 0.010  | 0.971 ± 0.007  | 0.926 ± 0.006  |

**test_hidden**

|                                                                      | all            | knife          | wrench         | scissors       |
|:---------------------------------------------------------------------|:---------------|:---------------|:---------------|:---------------|
| A real only                                                          | 0.698 ± 0.012  | 0.318 ± 0.042  | 0.963 ± 0.009  | 0.813 ± 0.017  |
| B + multiplicative TIP                                               | 0.701 ± 0.004  | 0.328 ± 0.027  | 0.965 ± 0.004  | 0.809 ± 0.012  |
| B+ + calibrated multiplicative                                       | 0.697 ± 0.007  | 0.321 ± 0.014  | 0.957 ± 0.009  | 0.813 ± 0.034  |
| C3 + RWSC-Fusion v3                                                  | 0.711 ± 0.009  | 0.337 ± 0.023  | 0.959 ± 0.018  | 0.836 ± 0.026  |
| D3 + concat ablation v3                                              | 0.687 ± 0.009  | 0.306 ± 0.004  | 0.944 ± 0.014  | 0.811 ± 0.035  |
| C v2 + RWSC-Fusion (first version)                                   | 0.662 (1 seed) | 0.283 (1 seed) | 0.934 (1 seed) | 0.767 (1 seed) |
| D v2 + concat ablation (first version)                               | 0.704 (1 seed) | 0.308 (1 seed) | 0.962 (1 seed) | 0.841 (1 seed) |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.695 ± 0.017  | 0.304 ± 0.034  | 0.956 ± 0.003  | 0.824 ± 0.025  |
| E + RWSC-Fusion v3 without edge attention                            | 0.697 ± 0.005  | 0.296 ± 0.028  | 0.944 ± 0.013  | 0.852 ± 0.012  |
| F + noise-matched calibrated multiplicative                          | 0.695 ± 0.017  | 0.302 ± 0.041  | 0.945 ± 0.008  | 0.839 ± 0.006  |

## Per-seed values, mAP50-95 (seed 0 / 1 / 2)

**test_easy**

|                                                                      | all                   | knife                 | wrench                | scissors              |
|:---------------------------------------------------------------------|:----------------------|:----------------------|:----------------------|:----------------------|
| A real only                                                          | 0.713 / 0.693 / 0.706 | 0.339 / 0.281 / 0.303 | 0.942 / 0.949 / 0.949 | 0.858 / 0.848 / 0.867 |
| B + multiplicative TIP                                               | 0.778 / 0.753 / 0.771 | 0.521 / 0.463 / 0.487 | 0.938 / 0.918 / 0.945 | 0.875 / 0.877 / 0.881 |
| B+ + calibrated multiplicative                                       | 0.753 / 0.756 / 0.746 | 0.458 / 0.458 / 0.414 | 0.927 / 0.946 / 0.951 | 0.875 / 0.864 / 0.872 |
| C3 + RWSC-Fusion v3                                                  | 0.765 / 0.764 / 0.779 | 0.465 / 0.496 / 0.506 | 0.943 / 0.922 / 0.946 | 0.886 / 0.875 / 0.886 |
| D3 + concat ablation v3                                              | 0.756 / 0.758 / 0.740 | 0.450 / 0.464 / 0.397 | 0.939 / 0.932 / 0.944 | 0.878 / 0.879 / 0.879 |
| C v2 + RWSC-Fusion (first version)                                   | 0.731                 | 0.384                 | 0.919                 | 0.890                 |
| D v2 + concat ablation (first version)                               | 0.752                 | 0.421                 | 0.950                 | 0.887                 |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.761 / 0.756 / 0.754 | 0.479 / 0.488 / 0.437 | 0.923 / 0.904 / 0.945 | 0.882 / 0.875 / 0.880 |
| E + RWSC-Fusion v3 without edge attention                            | 0.752 / 0.759 / 0.758 | 0.457 / 0.479 / 0.452 | 0.916 / 0.933 / 0.940 | 0.885 / 0.864 / 0.882 |
| F + noise-matched calibrated multiplicative                          | 0.762 / 0.783 / 0.745 | 0.492 / 0.527 / 0.419 | 0.932 / 0.940 / 0.937 | 0.863 / 0.883 / 0.878 |

**test_hard**

|                                                                      | all                   | knife                 | wrench                | scissors              |
|:---------------------------------------------------------------------|:----------------------|:----------------------|:----------------------|:----------------------|
| A real only                                                          | 0.752 / 0.757 / 0.751 | 0.535 / 0.538 / 0.528 | 0.910 / 0.910 / 0.905 | 0.811 / 0.822 / 0.821 |
| B + multiplicative TIP                                               | 0.780 / 0.771 / 0.774 | 0.588 / 0.560 / 0.577 | 0.920 / 0.918 / 0.914 | 0.831 / 0.834 / 0.831 |
| B+ + calibrated multiplicative                                       | 0.774 / 0.766 / 0.770 | 0.573 / 0.555 / 0.557 | 0.917 / 0.917 / 0.917 | 0.833 / 0.825 / 0.836 |
| C3 + RWSC-Fusion v3                                                  | 0.776 / 0.783 / 0.771 | 0.572 / 0.598 / 0.570 | 0.922 / 0.918 / 0.917 | 0.835 / 0.833 / 0.827 |
| D3 + concat ablation v3                                              | 0.772 / 0.771 / 0.760 | 0.570 / 0.563 / 0.530 | 0.915 / 0.918 / 0.918 | 0.830 / 0.832 / 0.831 |
| C v2 + RWSC-Fusion (first version)                                   | 0.760                 | 0.538                 | 0.915                 | 0.825                 |
| D v2 + concat ablation (first version)                               | 0.776                 | 0.580                 | 0.920                 | 0.827                 |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.777 / 0.776 / 0.768 | 0.582 / 0.588 / 0.549 | 0.917 / 0.915 / 0.922 | 0.832 / 0.825 / 0.833 |
| E + RWSC-Fusion v3 without edge attention                            | 0.771 / 0.773 / 0.768 | 0.565 / 0.575 / 0.566 | 0.922 / 0.921 / 0.917 | 0.827 / 0.824 / 0.822 |
| F + noise-matched calibrated multiplicative                          | 0.774 / 0.778 / 0.769 | 0.571 / 0.585 / 0.571 | 0.923 / 0.918 / 0.912 | 0.829 / 0.831 / 0.825 |

**test_hidden**

|                                                                      | all                   | knife                 | wrench                | scissors              |
|:---------------------------------------------------------------------|:----------------------|:----------------------|:----------------------|:----------------------|
| A real only                                                          | 0.598 / 0.599 / 0.630 | 0.288 / 0.318 / 0.361 | 0.938 / 0.939 / 0.947 | 0.568 / 0.541 / 0.584 |
| B + multiplicative TIP                                               | 0.616 / 0.618 / 0.646 | 0.341 / 0.336 / 0.392 | 0.945 / 0.943 / 0.948 | 0.562 / 0.576 / 0.598 |
| B+ + calibrated multiplicative                                       | 0.612 / 0.602 / 0.623 | 0.351 / 0.312 / 0.364 | 0.945 / 0.935 / 0.942 | 0.541 / 0.558 / 0.563 |
| C3 + RWSC-Fusion v3                                                  | 0.610 / 0.623 / 0.622 | 0.355 / 0.336 / 0.355 | 0.930 / 0.944 / 0.932 | 0.546 / 0.588 / 0.579 |
| D3 + concat ablation v3                                              | 0.616 / 0.608 / 0.608 | 0.346 / 0.314 / 0.346 | 0.933 / 0.941 / 0.943 | 0.570 / 0.568 / 0.534 |
| C v2 + RWSC-Fusion (first version)                                   | 0.599                 | 0.319                 | 0.941                 | 0.537                 |
| D v2 + concat ablation (first version)                               | 0.611                 | 0.335                 | 0.946                 | 0.552                 |
| C3-g1 + RWSC-Fusion v3, second generator instance (generator seed 1) | 0.620 / 0.618 / 0.609 | 0.339 / 0.333 / 0.323 | 0.940 / 0.942 / 0.943 | 0.582 / 0.579 / 0.560 |
| E + RWSC-Fusion v3 without edge attention                            | 0.619 / 0.597 / 0.616 | 0.355 / 0.302 / 0.322 | 0.932 / 0.925 / 0.938 | 0.571 / 0.563 / 0.590 |
| F + noise-matched calibrated multiplicative                          | 0.588 / 0.622 / 0.633 | 0.291 / 0.345 / 0.354 | 0.932 / 0.932 / 0.935 | 0.542 / 0.590 / 0.609 |

## Reading rule per pair (mAP50-95; difference = second minus first)

| pair        | split       | class    |   diff_of_means | range_a     | range_b     | verdict                  |
|:------------|:------------|:---------|----------------:|:------------|:------------|:-------------------------|
| A vs B      | test_easy   | all      |           0.063 | 0.693-0.713 | 0.753-0.778 | supported (B higher)     |
| A vs B      | test_easy   | knife    |           0.183 | 0.281-0.339 | 0.463-0.521 | supported (B higher)     |
| A vs B      | test_easy   | wrench   |          -0.013 | 0.942-0.949 | 0.918-0.945 | inconclusive             |
| A vs B      | test_easy   | scissors |           0.02  | 0.848-0.867 | 0.875-0.881 | supported (B higher)     |
| A vs B      | test_hard   | all      |           0.022 | 0.751-0.757 | 0.771-0.780 | supported (B higher)     |
| A vs B      | test_hard   | knife    |           0.041 | 0.528-0.538 | 0.560-0.588 | supported (B higher)     |
| A vs B      | test_hard   | wrench   |           0.009 | 0.905-0.910 | 0.914-0.920 | supported (B higher)     |
| A vs B      | test_hard   | scissors |           0.014 | 0.811-0.822 | 0.831-0.834 | supported (B higher)     |
| A vs B      | test_hidden | all      |           0.018 | 0.598-0.630 | 0.616-0.646 | inconclusive             |
| A vs B      | test_hidden | knife    |           0.034 | 0.288-0.361 | 0.336-0.392 | inconclusive             |
| A vs B      | test_hidden | wrench   |           0.004 | 0.938-0.947 | 0.943-0.948 | inconclusive             |
| A vs B      | test_hidden | scissors |           0.015 | 0.541-0.584 | 0.562-0.598 | inconclusive             |
| A vs B+     | test_easy   | all      |           0.048 | 0.693-0.713 | 0.746-0.756 | supported (B+ higher)    |
| A vs B+     | test_easy   | knife    |           0.136 | 0.281-0.339 | 0.414-0.458 | supported (B+ higher)    |
| A vs B+     | test_easy   | wrench   |          -0.005 | 0.942-0.949 | 0.927-0.951 | inconclusive             |
| A vs B+     | test_easy   | scissors |           0.013 | 0.848-0.867 | 0.864-0.875 | inconclusive             |
| A vs B+     | test_hard   | all      |           0.016 | 0.751-0.757 | 0.766-0.774 | supported (B+ higher)    |
| A vs B+     | test_hard   | knife    |           0.028 | 0.528-0.538 | 0.555-0.573 | supported (B+ higher)    |
| A vs B+     | test_hard   | wrench   |           0.008 | 0.905-0.910 | 0.917-0.917 | supported (B+ higher)    |
| A vs B+     | test_hard   | scissors |           0.013 | 0.811-0.822 | 0.825-0.836 | supported (B+ higher)    |
| A vs B+     | test_hidden | all      |           0.003 | 0.598-0.630 | 0.602-0.623 | inconclusive             |
| A vs B+     | test_hidden | knife    |           0.02  | 0.288-0.361 | 0.312-0.364 | inconclusive             |
| A vs B+     | test_hidden | wrench   |          -0.001 | 0.938-0.947 | 0.935-0.945 | inconclusive             |
| A vs B+     | test_hidden | scissors |          -0.01  | 0.541-0.584 | 0.541-0.563 | inconclusive             |
| A vs C3     | test_easy   | all      |           0.065 | 0.693-0.713 | 0.764-0.779 | supported (C3 higher)    |
| A vs C3     | test_easy   | knife    |           0.181 | 0.281-0.339 | 0.465-0.506 | supported (C3 higher)    |
| A vs C3     | test_easy   | wrench   |          -0.009 | 0.942-0.949 | 0.922-0.946 | inconclusive             |
| A vs C3     | test_easy   | scissors |           0.025 | 0.848-0.867 | 0.875-0.886 | supported (C3 higher)    |
| A vs C3     | test_hard   | all      |           0.023 | 0.751-0.757 | 0.771-0.783 | supported (C3 higher)    |
| A vs C3     | test_hard   | knife    |           0.046 | 0.528-0.538 | 0.570-0.598 | supported (C3 higher)    |
| A vs C3     | test_hard   | wrench   |           0.01  | 0.905-0.910 | 0.917-0.922 | supported (C3 higher)    |
| A vs C3     | test_hard   | scissors |           0.014 | 0.811-0.822 | 0.827-0.835 | supported (C3 higher)    |
| A vs C3     | test_hidden | all      |           0.009 | 0.598-0.630 | 0.610-0.623 | inconclusive             |
| A vs C3     | test_hidden | knife    |           0.026 | 0.288-0.361 | 0.336-0.355 | inconclusive             |
| A vs C3     | test_hidden | wrench   |          -0.006 | 0.938-0.947 | 0.930-0.944 | inconclusive             |
| A vs C3     | test_hidden | scissors |           0.007 | 0.541-0.584 | 0.546-0.588 | inconclusive             |
| A vs D3     | test_easy   | all      |           0.047 | 0.693-0.713 | 0.740-0.758 | supported (D3 higher)    |
| A vs D3     | test_easy   | knife    |           0.129 | 0.281-0.339 | 0.397-0.464 | supported (D3 higher)    |
| A vs D3     | test_easy   | wrench   |          -0.008 | 0.942-0.949 | 0.932-0.944 | inconclusive             |
| A vs D3     | test_easy   | scissors |           0.021 | 0.848-0.867 | 0.878-0.879 | supported (D3 higher)    |
| A vs D3     | test_hard   | all      |           0.014 | 0.751-0.757 | 0.760-0.772 | supported (D3 higher)    |
| A vs D3     | test_hard   | knife    |           0.021 | 0.528-0.538 | 0.530-0.570 | inconclusive             |
| A vs D3     | test_hard   | wrench   |           0.008 | 0.905-0.910 | 0.915-0.918 | supported (D3 higher)    |
| A vs D3     | test_hard   | scissors |           0.013 | 0.811-0.822 | 0.830-0.832 | supported (D3 higher)    |
| A vs D3     | test_hidden | all      |           0.001 | 0.598-0.630 | 0.608-0.616 | inconclusive             |
| A vs D3     | test_hidden | knife    |           0.013 | 0.288-0.361 | 0.314-0.346 | inconclusive             |
| A vs D3     | test_hidden | wrench   |          -0.002 | 0.938-0.947 | 0.933-0.943 | inconclusive             |
| A vs D3     | test_hidden | scissors |          -0.007 | 0.541-0.584 | 0.534-0.570 | inconclusive             |
| B vs B+     | test_easy   | all      |          -0.016 | 0.753-0.778 | 0.746-0.756 | inconclusive             |
| B vs B+     | test_easy   | knife    |          -0.047 | 0.463-0.521 | 0.414-0.458 | supported (B higher)     |
| B vs B+     | test_easy   | wrench   |           0.008 | 0.918-0.945 | 0.927-0.951 | inconclusive             |
| B vs B+     | test_easy   | scissors |          -0.008 | 0.875-0.881 | 0.864-0.875 | supported (B higher)     |
| B vs B+     | test_hard   | all      |          -0.005 | 0.771-0.780 | 0.766-0.774 | inconclusive             |
| B vs B+     | test_hard   | knife    |          -0.014 | 0.560-0.588 | 0.555-0.573 | inconclusive             |
| B vs B+     | test_hard   | wrench   |          -0     | 0.914-0.920 | 0.917-0.917 | inconclusive             |
| B vs B+     | test_hard   | scissors |          -0.001 | 0.831-0.834 | 0.825-0.836 | inconclusive             |
| B vs B+     | test_hidden | all      |          -0.014 | 0.616-0.646 | 0.602-0.623 | inconclusive             |
| B vs B+     | test_hidden | knife    |          -0.014 | 0.336-0.392 | 0.312-0.364 | inconclusive             |
| B vs B+     | test_hidden | wrench   |          -0.005 | 0.943-0.948 | 0.935-0.945 | inconclusive             |
| B vs B+     | test_hidden | scissors |          -0.025 | 0.562-0.598 | 0.541-0.563 | inconclusive             |
| B+ vs C3    | test_easy   | all      |           0.018 | 0.746-0.756 | 0.764-0.779 | supported (C3 higher)    |
| B+ vs C3    | test_easy   | knife    |           0.046 | 0.414-0.458 | 0.465-0.506 | supported (C3 higher)    |
| B+ vs C3    | test_easy   | wrench   |          -0.004 | 0.927-0.951 | 0.922-0.946 | inconclusive             |
| B+ vs C3    | test_easy   | scissors |           0.012 | 0.864-0.875 | 0.875-0.886 | supported (C3 higher)    |
| B+ vs C3    | test_hard   | all      |           0.007 | 0.766-0.774 | 0.771-0.783 | inconclusive             |
| B+ vs C3    | test_hard   | knife    |           0.019 | 0.555-0.573 | 0.570-0.598 | inconclusive             |
| B+ vs C3    | test_hard   | wrench   |           0.002 | 0.917-0.917 | 0.917-0.922 | inconclusive             |
| B+ vs C3    | test_hard   | scissors |           0     | 0.825-0.836 | 0.827-0.835 | inconclusive             |
| B+ vs C3    | test_hidden | all      |           0.006 | 0.602-0.623 | 0.610-0.623 | inconclusive             |
| B+ vs C3    | test_hidden | knife    |           0.006 | 0.312-0.364 | 0.336-0.355 | inconclusive             |
| B+ vs C3    | test_hidden | wrench   |          -0.005 | 0.935-0.945 | 0.930-0.944 | inconclusive             |
| B+ vs C3    | test_hidden | scissors |           0.017 | 0.541-0.563 | 0.546-0.588 | inconclusive             |
| C3 vs D3    | test_easy   | all      |          -0.018 | 0.764-0.779 | 0.740-0.758 | supported (C3 higher)    |
| C3 vs D3    | test_easy   | knife    |          -0.052 | 0.465-0.506 | 0.397-0.464 | supported (C3 higher)    |
| C3 vs D3    | test_easy   | wrench   |           0.001 | 0.922-0.946 | 0.932-0.944 | inconclusive             |
| C3 vs D3    | test_easy   | scissors |          -0.003 | 0.875-0.886 | 0.878-0.879 | inconclusive             |
| C3 vs D3    | test_hard   | all      |          -0.009 | 0.771-0.783 | 0.760-0.772 | inconclusive             |
| C3 vs D3    | test_hard   | knife    |          -0.025 | 0.570-0.598 | 0.530-0.570 | supported (C3 higher)    |
| C3 vs D3    | test_hard   | wrench   |          -0.002 | 0.917-0.922 | 0.915-0.918 | inconclusive             |
| C3 vs D3    | test_hard   | scissors |          -0.001 | 0.827-0.835 | 0.830-0.832 | inconclusive             |
| C3 vs D3    | test_hidden | all      |          -0.008 | 0.610-0.623 | 0.608-0.616 | inconclusive             |
| C3 vs D3    | test_hidden | knife    |          -0.013 | 0.336-0.355 | 0.314-0.346 | inconclusive             |
| C3 vs D3    | test_hidden | wrench   |           0.004 | 0.930-0.944 | 0.933-0.943 | inconclusive             |
| C3 vs D3    | test_hidden | scissors |          -0.013 | 0.546-0.588 | 0.534-0.570 | inconclusive             |
| B vs C3     | test_easy   | all      |           0.002 | 0.753-0.778 | 0.764-0.779 | inconclusive             |
| B vs C3     | test_easy   | knife    |          -0.002 | 0.463-0.521 | 0.465-0.506 | inconclusive             |
| B vs C3     | test_easy   | wrench   |           0.004 | 0.918-0.945 | 0.922-0.946 | inconclusive             |
| B vs C3     | test_easy   | scissors |           0.004 | 0.875-0.881 | 0.875-0.886 | inconclusive             |
| B vs C3     | test_hard   | all      |           0.002 | 0.771-0.780 | 0.771-0.783 | inconclusive             |
| B vs C3     | test_hard   | knife    |           0.005 | 0.560-0.588 | 0.570-0.598 | inconclusive             |
| B vs C3     | test_hard   | wrench   |           0.001 | 0.914-0.920 | 0.917-0.922 | inconclusive             |
| B vs C3     | test_hard   | scissors |          -0.001 | 0.831-0.834 | 0.827-0.835 | inconclusive             |
| B vs C3     | test_hidden | all      |          -0.009 | 0.616-0.646 | 0.610-0.623 | inconclusive             |
| B vs C3     | test_hidden | knife    |          -0.008 | 0.336-0.392 | 0.336-0.355 | inconclusive             |
| B vs C3     | test_hidden | wrench   |          -0.01  | 0.943-0.948 | 0.930-0.944 | inconclusive             |
| B vs C3     | test_hidden | scissors |          -0.008 | 0.562-0.598 | 0.546-0.588 | inconclusive             |
| C3 vs C3-g1 | test_easy   | all      |          -0.012 | 0.764-0.779 | 0.754-0.761 | supported (C3 higher)    |
| C3 vs C3-g1 | test_easy   | knife    |          -0.021 | 0.465-0.506 | 0.437-0.488 | inconclusive             |
| C3 vs C3-g1 | test_easy   | wrench   |          -0.013 | 0.922-0.946 | 0.904-0.945 | inconclusive             |
| C3 vs C3-g1 | test_easy   | scissors |          -0.003 | 0.875-0.886 | 0.875-0.882 | inconclusive             |
| C3 vs C3-g1 | test_hard   | all      |          -0.003 | 0.771-0.783 | 0.768-0.777 | inconclusive             |
| C3 vs C3-g1 | test_hard   | knife    |          -0.007 | 0.570-0.598 | 0.549-0.588 | inconclusive             |
| C3 vs C3-g1 | test_hard   | wrench   |          -0.001 | 0.917-0.922 | 0.915-0.922 | inconclusive             |
| C3 vs C3-g1 | test_hard   | scissors |          -0.002 | 0.827-0.835 | 0.825-0.833 | inconclusive             |
| C3 vs C3-g1 | test_hidden | all      |          -0.002 | 0.610-0.623 | 0.609-0.620 | inconclusive             |
| C3 vs C3-g1 | test_hidden | knife    |          -0.017 | 0.336-0.355 | 0.323-0.339 | inconclusive             |
| C3 vs C3-g1 | test_hidden | wrench   |           0.006 | 0.930-0.944 | 0.940-0.943 | inconclusive             |
| C3 vs C3-g1 | test_hidden | scissors |           0.003 | 0.546-0.588 | 0.560-0.582 | inconclusive             |
| B+ vs C3-g1 | test_easy   | all      |           0.005 | 0.746-0.756 | 0.754-0.761 | inconclusive             |
| B+ vs C3-g1 | test_easy   | knife    |           0.025 | 0.414-0.458 | 0.437-0.488 | inconclusive             |
| B+ vs C3-g1 | test_easy   | wrench   |          -0.018 | 0.927-0.951 | 0.904-0.945 | inconclusive             |
| B+ vs C3-g1 | test_easy   | scissors |           0.009 | 0.864-0.875 | 0.875-0.882 | supported (C3-g1 higher) |
| B+ vs C3-g1 | test_hard   | all      |           0.004 | 0.766-0.774 | 0.768-0.777 | inconclusive             |
| B+ vs C3-g1 | test_hard   | knife    |           0.011 | 0.555-0.573 | 0.549-0.588 | inconclusive             |
| B+ vs C3-g1 | test_hard   | wrench   |           0.001 | 0.917-0.917 | 0.915-0.922 | inconclusive             |
| B+ vs C3-g1 | test_hard   | scissors |          -0.001 | 0.825-0.836 | 0.825-0.833 | inconclusive             |
| B+ vs C3-g1 | test_hidden | all      |           0.003 | 0.602-0.623 | 0.609-0.620 | inconclusive             |
| B+ vs C3-g1 | test_hidden | knife    |          -0.01  | 0.312-0.364 | 0.323-0.339 | inconclusive             |
| B+ vs C3-g1 | test_hidden | wrench   |           0.001 | 0.935-0.945 | 0.940-0.943 | inconclusive             |
| B+ vs C3-g1 | test_hidden | scissors |           0.019 | 0.541-0.563 | 0.560-0.582 | inconclusive             |
| C3-g1 vs D3 | test_easy   | all      |          -0.006 | 0.754-0.761 | 0.740-0.758 | inconclusive             |
| C3-g1 vs D3 | test_easy   | knife    |          -0.031 | 0.437-0.488 | 0.397-0.464 | inconclusive             |
| C3-g1 vs D3 | test_easy   | wrench   |           0.014 | 0.904-0.945 | 0.932-0.944 | inconclusive             |
| C3-g1 vs D3 | test_easy   | scissors |          -0     | 0.875-0.882 | 0.878-0.879 | inconclusive             |
| C3-g1 vs D3 | test_hard   | all      |          -0.006 | 0.768-0.777 | 0.760-0.772 | inconclusive             |
| C3-g1 vs D3 | test_hard   | knife    |          -0.018 | 0.549-0.588 | 0.530-0.570 | inconclusive             |
| C3-g1 vs D3 | test_hard   | wrench   |          -0.001 | 0.915-0.922 | 0.915-0.918 | inconclusive             |
| C3-g1 vs D3 | test_hard   | scissors |           0.001 | 0.825-0.833 | 0.830-0.832 | inconclusive             |
| C3-g1 vs D3 | test_hidden | all      |          -0.005 | 0.609-0.620 | 0.608-0.616 | inconclusive             |
| C3-g1 vs D3 | test_hidden | knife    |           0.004 | 0.323-0.339 | 0.314-0.346 | inconclusive             |
| C3-g1 vs D3 | test_hidden | wrench   |          -0.003 | 0.940-0.943 | 0.933-0.943 | inconclusive             |
| C3-g1 vs D3 | test_hidden | scissors |          -0.016 | 0.560-0.582 | 0.534-0.570 | inconclusive             |
| C3 vs E     | test_easy   | all      |          -0.013 | 0.764-0.779 | 0.752-0.759 | supported (C3 higher)    |
| C3 vs E     | test_easy   | knife    |          -0.026 | 0.465-0.506 | 0.452-0.479 | inconclusive             |
| C3 vs E     | test_easy   | wrench   |          -0.007 | 0.922-0.946 | 0.916-0.940 | inconclusive             |
| C3 vs E     | test_easy   | scissors |          -0.005 | 0.875-0.886 | 0.864-0.885 | inconclusive             |
| C3 vs E     | test_hard   | all      |          -0.006 | 0.771-0.783 | 0.768-0.773 | inconclusive             |
| C3 vs E     | test_hard   | knife    |          -0.011 | 0.570-0.598 | 0.565-0.575 | inconclusive             |
| C3 vs E     | test_hard   | wrench   |           0.001 | 0.917-0.922 | 0.917-0.922 | inconclusive             |
| C3 vs E     | test_hard   | scissors |          -0.007 | 0.827-0.835 | 0.822-0.827 | supported (C3 higher)    |
| C3 vs E     | test_hidden | all      |          -0.007 | 0.610-0.623 | 0.597-0.619 | inconclusive             |
| C3 vs E     | test_hidden | knife    |          -0.022 | 0.336-0.355 | 0.302-0.355 | inconclusive             |
| C3 vs E     | test_hidden | wrench   |          -0.004 | 0.930-0.944 | 0.925-0.938 | inconclusive             |
| C3 vs E     | test_hidden | scissors |           0.004 | 0.546-0.588 | 0.563-0.590 | inconclusive             |
| B+ vs F     | test_easy   | all      |           0.012 | 0.746-0.756 | 0.745-0.783 | inconclusive             |
| B+ vs F     | test_easy   | knife    |           0.036 | 0.414-0.458 | 0.419-0.527 | inconclusive             |
| B+ vs F     | test_easy   | wrench   |          -0.005 | 0.927-0.951 | 0.932-0.940 | inconclusive             |
| B+ vs F     | test_easy   | scissors |           0.004 | 0.864-0.875 | 0.863-0.883 | inconclusive             |
| B+ vs F     | test_hard   | all      |           0.004 | 0.766-0.774 | 0.769-0.778 | inconclusive             |
| B+ vs F     | test_hard   | knife    |           0.014 | 0.555-0.573 | 0.571-0.585 | inconclusive             |
| B+ vs F     | test_hard   | wrench   |           0     | 0.917-0.917 | 0.912-0.923 | inconclusive             |
| B+ vs F     | test_hard   | scissors |          -0.003 | 0.825-0.836 | 0.825-0.831 | inconclusive             |
| B+ vs F     | test_hidden | all      |           0.002 | 0.602-0.623 | 0.588-0.633 | inconclusive             |
| B+ vs F     | test_hidden | knife    |          -0.012 | 0.312-0.364 | 0.291-0.354 | inconclusive             |
| B+ vs F     | test_hidden | wrench   |          -0.008 | 0.935-0.945 | 0.932-0.935 | supported (B+ higher)    |
| B+ vs F     | test_hidden | scissors |           0.026 | 0.541-0.563 | 0.542-0.609 | inconclusive             |
