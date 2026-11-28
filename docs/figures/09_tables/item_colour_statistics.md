# Item-pixel HSV statistics: lab vs real vs synthetic

| class    | group                     | pixels   | hue_mean   | sat_mean   | value_mean   |
|:---------|:--------------------------|:---------|:-----------|:-----------|:-------------|
| knife    | lab items (our scanner)   | 96417    | 80.1       | 76.9       | 213.8        |
| knife    | real PIDray items         | 613056   | 68.0       | 162.0      | 117.8        |
| knife    | synthetic: multiplicative | 529422   | 64.6       | 116.5      | 142.9        |
| knife    | synthetic: rwsc           | 529422   | 62.6       | 186.9      | 176.3        |
| knife    | synthetic: concat         | 529422   | 64.1       | 170.7      | 159.6        |
| wrench   | lab items (our scanner)   | 22993    | 81.9       | 123.0      | 141.0        |
| wrench   | real PIDray items         | 364508   | 34.8       | 112.9      | 55.1         |
| wrench   | synthetic: multiplicative | 437043   | 67.7       | 140.7      | 95.6         |
| wrench   | synthetic: rwsc           | 437043   | 66.2       | 207.7      | 124.0        |
| wrench   | synthetic: concat         | 437043   | 70.6       | 206.1      | 115.0        |
| scissors | lab items (our scanner)   | 64509    | 53.6       | 44.7       | 223.7        |
| scissors | real PIDray items         | 393455   | 49.4       | 125.8      | 164.8        |
| scissors | synthetic: multiplicative | 641080   | 51.8       | 111.2      | 161.6        |
| scissors | synthetic: rwsc           | 641080   | 54.3       | 165.2      | 188.4        |
| scissors | synthetic: concat         | 641080   | 52.6       | 149.2      | 172.0        |
