# Exact expectations for the [matched phase control](Phase.md)

Each expected loss covers six anchors. For event rows, the false-positive rate covers two recovery anchors. Both controls have six clear anchors and no missed-obstruction denominator. Joint win compares the three event metrics against calibrated current under the [prespecified rule](PhasePlan.md). A dash marks an inapplicable field.

| Case | Copy probability | Rule | Brier | Miss | False positive | Joint win |
|---|---:|---|---:|---:|---:|---|
| early | 0 | current | 1/4 | 1/4 | 1/4 | no |
| early | 0 | previous | 1/4 | 1/4 | 1/4 | no |
| early | 0 | mean | 9/64 | 13/256 | 127/256 | no |
| early | 0 | recent | 1714/12675 | 5/32 | 1/4 | yes |
| early | 0 | reverse past | 2477/16900 | 5/32 | 1/4 | yes |
| early | 0 | calibrated | 3/16 | 1/4 | 1/4 | — |
| late | 0 | current | 1/4 | 1/4 | 1/4 | no |
| late | 0 | previous | 1/3 | 1/4 | 1/2 | no |
| late | 0 | mean | 17/96 | 13/256 | 173/256 | no |
| late | 0 | recent | 127/780 | 5/32 | 13/32 | no |
| late | 0 | reverse past | 67/390 | 5/32 | 13/32 | no |
| late | 0 | calibrated | 3/16 | 1/4 | 1/4 | — |
| clear | 0 | current | 1/4 | — | 1/4 | — |
| clear | 0 | previous | 1/4 | — | 1/4 | — |
| clear | 0 | mean | 7/64 | — | 67/256 | — |
| clear | 0 | recent | 77/650 | — | 5/32 | — |
| clear | 0 | reverse past | 77/650 | — | 5/32 | — |
| clear | 0 | calibrated | 3/16 | — | 1/4 | — |
| artifact | 0 | current | 1/3 | — | 1/3 | — |
| artifact | 0 | previous | 1/4 | — | 1/4 | — |
| artifact | 0 | mean | 13/96 | — | 85/256 | — |
| artifact | 0 | recent | 257/1690 | — | 7/32 | — |
| artifact | 0 | reverse past | 257/1690 | — | 7/32 | — |
| artifact | 0 | calibrated | 11/48 | — | 1/3 | — |
| early | 1/2 | current | 1/4 | 1/4 | 1/4 | no |
| early | 1/2 | previous | 1/4 | 1/4 | 1/4 | no |
| early | 1/2 | mean | 93/512 | 305/2048 | 1121/2048 | no |
| early | 1/2 | recent | 17843/101400 | 55/256 | 125/512 | yes |
| early | 1/2 | reverse past | 12107/67600 | 55/256 | 125/512 | yes |
| early | 1/2 | calibrated | 3/16 | 1/4 | 1/4 | — |
| late | 1/2 | current | 1/4 | 1/4 | 1/4 | no |
| late | 1/2 | previous | 1/3 | 1/4 | 1/2 | no |
| late | 1/2 | mean | 655/3072 | 305/2048 | 1213/2048 | no |
| late | 1/2 | recent | 20011/101400 | 55/256 | 61/128 | no |
| late | 1/2 | reverse past | 80129/405600 | 55/256 | 61/128 | no |
| late | 1/2 | calibrated | 3/16 | 1/4 | 1/4 | — |
| clear | 1/2 | current | 1/4 | — | 1/4 | — |
| clear | 1/2 | previous | 1/4 | — | 1/4 | — |
| clear | 1/2 | mean | 163/1024 | — | 599/2048 | — |
| clear | 1/2 | recent | 5633/33800 | — | 55/256 | — |
| clear | 1/2 | reverse past | 21317/135200 | — | 55/256 | — |
| clear | 1/2 | calibrated | 3/16 | — | 1/4 | — |
| artifact | 1/2 | current | 1/3 | — | 1/3 | — |
| artifact | 1/2 | previous | 1/4 | — | 1/4 | — |
| artifact | 1/2 | mean | 259/1536 | — | 655/2048 | — |
| artifact | 1/2 | recent | 6181/33800 | — | 121/512 | — |
| artifact | 1/2 | reverse past | 11957/67600 | — | 121/512 | — |
| artifact | 1/2 | calibrated | 11/48 | — | 1/3 | — |
| early | 9/10 | current | 1/4 | 1/4 | 1/4 | no |
| early | 9/10 | previous | 1/4 | 1/4 | 1/4 | no |
| early | 9/10 | mean | 14949/64000 | 59089/256000 | 155377/256000 | no |
| early | 9/10 | recent | 2851483/12675000 | 7943/32000 | 15973/64000 | no |
| early | 9/10 | reverse past | 1939987/8450000 | 7943/32000 | 15973/64000 | no |
| early | 9/10 | calibrated | 3/16 | 1/4 | 1/4 | — |
| late | 9/10 | current | 1/4 | 1/4 | 1/4 | no |
| late | 9/10 | previous | 1/3 | 1/4 | 1/2 | no |
| late | 9/10 | mean | 98807/384000 | 59089/256000 | 132797/256000 | no |
| late | 9/10 | recent | 3018659/12675000 | 7943/32000 | 1597/3200 | no |
| late | 9/10 | reverse past | 11933881/50700000 | 7943/32000 | 1597/3200 | no |
| late | 9/10 | calibrated | 3/16 | 1/4 | 1/4 | — |
| clear | 9/10 | current | 1/4 | — | 1/4 | — |
| clear | 9/10 | previous | 1/4 | — | 1/4 | — |
| clear | 9/10 | mean | 29147/128000 | — | 13643/51200 | — |
| clear | 9/10 | recent | 971029/4225000 | — | 7943/32000 | — |
| clear | 9/10 | reverse past | 3814861/16900000 | — | 7943/32000 | — |
| clear | 9/10 | calibrated | 3/16 | — | 1/4 | — |
| artifact | 9/10 | current | 1/3 | — | 1/3 | — |
| artifact | 9/10 | previous | 1/4 | — | 1/4 | — |
| artifact | 9/10 | mean | 41147/192000 | — | 69151/256000 | — |
| artifact | 9/10 | recent | 937961/4225000 | — | 15953/64000 | — |
| artifact | 9/10 | reverse past | 1852837/8450000 | — | 15953/64000 | — |
| artifact | 9/10 | calibrated | 11/48 | — | 1/3 | — |
| early | 1 | current | 1/4 | 1/4 | 1/4 | no |
| early | 1 | previous | 1/4 | 1/4 | 1/4 | no |
| early | 1 | mean | 1/4 | 1/4 | 5/8 | no |
| early | 1 | recent | 487/2028 | 1/4 | 1/4 | no |
| early | 1 | reverse past | 167/676 | 1/4 | 1/4 | no |
| early | 1 | calibrated | 3/16 | 1/4 | 1/4 | — |
| late | 1 | current | 1/4 | 1/4 | 1/4 | no |
| late | 1 | previous | 1/3 | 1/4 | 1/2 | no |
| late | 1 | mean | 13/48 | 1/4 | 1/2 | no |
| late | 1 | recent | 977/3900 | 1/4 | 1/2 | no |
| late | 1 | reverse past | 967/3900 | 1/4 | 1/2 | no |
| late | 1 | calibrated | 3/16 | 1/4 | 1/4 | — |
| clear | 1 | current | 1/4 | — | 1/4 | — |
| clear | 1 | previous | 1/4 | — | 1/4 | — |
| clear | 1 | mean | 1/4 | — | 1/4 | — |
| clear | 1 | recent | 1/4 | — | 1/4 | — |
| clear | 1 | reverse past | 1/4 | — | 1/4 | — |
| clear | 1 | calibrated | 3/16 | — | 1/4 | — |
| artifact | 1 | current | 1/3 | — | 1/3 | — |
| artifact | 1 | previous | 1/4 | — | 1/4 | — |
| artifact | 1 | mean | 11/48 | — | 1/4 | — |
| artifact | 1 | recent | 1981/8450 | — | 1/4 | — |
| artifact | 1 | reverse past | 1981/8450 | — | 1/4 | — |
| artifact | 1 | calibrated | 11/48 | — | 1/3 | — |
