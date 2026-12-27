# When a less accurate material gives a better forecast image score

Which material better reproduces the analytic surface at the frost level it receives? **The lookup table won all 24 forecast comparisons.** Which material better predicts the shaded response at the replay frost level? **The network won 16 of those same comparisons.** Its approximation error canceled more of the error from the supplied frost forecast. Both methods received the same frost values. On [generated inputs](LightingBoundary.md), changing only the excluded scoring labels changed the errors while the predictions stayed fixed.

![Changing the target and the assignment affects which material wins. The two panels use different scales.](offset_figure.svg)

These are means over the same 512 synthetic nights under two replay steps, two forecast inputs, two lighting groups and three weightings of the same surfaces. The 24 comparisons reuse observations. No camera images or observers entered the test.

## Following one reversal

Take the [two-second replay under lights in the viewing plane](FullCross.md). The forecast knows the weather and event order but receives no frost reading. Each entry below is in millionths of signal. Positive gaps favor the table. The replay gap equals the supplied-state gap minus the neural offset plus the table offset.

| Surfaces per night | Supplied-state gap | Neural offset | Table offset | Replay gap |
|---|---:|---:|---:|---:|
| Original assignment | 245.26 | 770.94 | 530.08 | 4.40 |
| Four original pairs | 244.07 | 777.43 | 531.71 | −1.65 |
| All 16 combinations | 300.81 | 795.34 | 481.63 | −12.90 |

Moving from the original assignment to all combinations increased the table’s advantage at the supplied state by 55.55 millionths. The net offset moved the replay comparison by 72.85 millionths in the opposite direction. The network won on replay despite falling further behind at reproducing the supplied state. The ten-second replay gave the same reversal. No supplied-state ranking reversed when we changed from assigned to fully crossed weights.

## How much does the choice of target matter?

At a registered site under one lamp, the score starts from a signed difference in the effect of defrost between two weather orders. Let the forecast change this analytic difference by s and let the fitted material introduce an additional change r. Opposite signs reduce the sum of absolute errors by twice the smaller magnitude. Equal signs give no reduction. We compute that reduction before averaging over sites, lamps and nights. With replay states both offsets were zero throughout and the table won every comparison.

As a sensitivity check, weight the replay-target loss by w and the supplied-state loss by 1−w. In the last table row, a tie occurs at w = 0.958884. Across the 16 differing preferences the tie weights range from 0.935181 to 0.995394. These are mixtures of scores. They do not tell us how often a forecast is correct or what a player would prefer. A [separate test](CrossReference.md) exchanged the numerical replay used for scoring while holding both predictions fixed.

[Fixed calculation](CrossOffsetPlan.md) · [All scores](cross_offset.txt) · [Original lighting definition](../sensitivity/Transfer.md)

Run `python -B availability/test_cross_offset.py` and `python -B availability/cross_offset_score.py`. In the output A, D and F are the three table rows in order. A positive sign favors lookup. A dash indicates no strict preference reversal between targets. Each change row subtracts the assigned score from the fully crossed score. This retrospective calculation explains an absolute error on synthetic illumination. It cannot validate real materials.
