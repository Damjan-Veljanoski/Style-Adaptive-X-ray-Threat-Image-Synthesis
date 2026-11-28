# Main result: mAP50-95 on the real PIDray sets (single seed)

| experiment             | val   | test_easy   | test_hard   | test_hidden   | knife test_easy   |
|:-----------------------|:------|:------------|:------------|:--------------|:------------------|
| A real only            | 0.879 | 0.713       | 0.752       | 0.598         | 0.339             |
| B + multiplicative TIP | 0.894 | 0.778       | 0.780       | 0.616         | 0.521             |
| C + RWSC-Fusion        | 0.891 | 0.731       | 0.760       | 0.599         | 0.384             |
| D + concat ablation    | 0.891 | 0.752       | 0.776       | 0.611         | 0.421             |
