# Exact synthetic values for the [visibility control](README.md)

The first block scores an obstruction followed by clearance. Its false-positive denominator is the first two clear observations. For clear and artifact the denominator is all six observations and there are no positive reference labels. A dash indicates no denominator. Equal weights use the name mean. The previous sample is half a second old. Reverse past changes only the order of the three earlier observations.

| Case | Flip probability | Rule | Brier | Miss | False positive |
|---|---:|---|---:|---:|---:|
| event | 0 | current | 0 | 0 | 0 |
| event | 0 | previous | 1/6 | 0 | 1/2 |
| event | 0 | mean | 5/48 | 0 | 1/2 |
| event | 0 | recent | 58/975 | 0 | 1/2 |
| event | 0 | reverse past | 68/975 | 0 | 1/2 |
| event | 1/8 | current | 1/8 | 1/8 | 1/8 |
| event | 1/8 | previous | 1/4 | 1/8 | 1/2 |
| event | 1/8 | mean | 17/128 | 29/4096 | 2573/4096 |
| event | 1/8 | recent | 27/260 | 11/256 | 107/256 |
| event | 1/8 | reverse past | 119/1040 | 11/256 | 107/256 |
| event | 1/4 | current | 1/4 | 1/4 | 1/4 |
| event | 1/4 | previous | 1/3 | 1/4 | 1/2 |
| event | 1/4 | mean | 17/96 | 13/256 | 173/256 |
| event | 1/4 | recent | 127/780 | 5/32 | 13/32 |
| event | 1/4 | reverse past | 67/390 | 5/32 | 13/32 |
| event | 1/2 | current | 1/2 | 1/2 | 1/2 |
| event | 1/2 | previous | 1/2 | 1/2 | 1/2 |
| event | 1/2 | mean | 5/16 | 5/16 | 11/16 |
| event | 1/2 | recent | 211/650 | 1/2 | 1/2 |
| event | 1/2 | reverse past | 211/650 | 1/2 | 1/2 |
| clear | 0 | current | 0 | — | 0 |
| clear | 0 | previous | 0 | — | 0 |
| clear | 0 | mean | 0 | — | 0 |
| clear | 0 | recent | 0 | — | 0 |
| clear | 0 | reverse past | 0 | — | 0 |
| clear | 1/8 | current | 1/8 | — | 1/8 |
| clear | 1/8 | previous | 1/8 | — | 1/8 |
| clear | 1/8 | mean | 11/256 | — | 323/4096 |
| clear | 1/8 | recent | 251/5200 | — | 11/256 |
| clear | 1/8 | reverse past | 251/5200 | — | 11/256 |
| clear | 1/4 | current | 1/4 | — | 1/4 |
| clear | 1/4 | previous | 1/4 | — | 1/4 |
| clear | 1/4 | mean | 7/64 | — | 67/256 |
| clear | 1/4 | recent | 77/650 | — | 5/32 |
| clear | 1/4 | reverse past | 77/650 | — | 5/32 |
| clear | 1/2 | current | 1/2 | — | 1/2 |
| clear | 1/2 | previous | 1/2 | — | 1/2 |
| clear | 1/2 | mean | 5/16 | — | 11/16 |
| clear | 1/2 | recent | 211/650 | — | 1/2 |
| clear | 1/2 | reverse past | 211/650 | — | 1/2 |
| artifact | 0 | current | 1/6 | — | 1/6 |
| artifact | 0 | previous | 0 | — | 0 |
| artifact | 0 | mean | 1/48 | — | 0 |
| artifact | 0 | recent | 291/8450 | — | 0 |
| artifact | 0 | reverse past | 291/8450 | — | 0 |
| artifact | 1/8 | current | 1/4 | — | 1/4 |
| artifact | 1/8 | previous | 1/8 | — | 1/8 |
| artifact | 1/8 | mean | 9/128 | — | 617/4096 |
| artifact | 1/8 | recent | 73/845 | — | 25/256 |
| artifact | 1/8 | reverse past | 73/845 | — | 25/256 |
| artifact | 1/4 | current | 1/3 | — | 1/3 |
| artifact | 1/4 | previous | 1/4 | — | 1/4 |
| artifact | 1/4 | mean | 13/96 | — | 85/256 |
| artifact | 1/4 | recent | 257/1690 | — | 7/32 |
| artifact | 1/4 | reverse past | 257/1690 | — | 7/32 |
| artifact | 1/2 | current | 1/2 | — | 1/2 |
| artifact | 1/2 | previous | 1/2 | — | 1/2 |
| artifact | 1/2 | mean | 5/16 | — | 11/16 |
| artifact | 1/2 | recent | 211/650 | — | 1/2 |
| artifact | 1/2 | reverse past | 211/650 | — | 1/2 |
