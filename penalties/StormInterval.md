# On which storms did steadier thickness come with larger error?

**On 31 of 164 storm pairs, the higher weight reduced timing drift and raised error.** Another 36 pairs became both steadier and more accurate. On balance these 67 steadier pairs contributed a decrease in error. The 44 pairs with more drift contributed a larger increase. The remaining 53 tied on both measures.

This [retrospective breakdown](StormIntervalPlan.md) uses the same four folds and synthetic weather as the [original comparison](Plan.md). Each entry concerns the predicted difference in ice thickness between wet-first and dry-first histories. The two predictions for a pair place an intermediate update early or late during the same forcing. We count the pair once, regardless of the number of sites or predictions. Folds share training data.

## The interval between two predictions

Consider predictions of 2 and 6 µm. If the reference contrast is 3 µm, the two absolute errors average 2 µm. If it is 7 µm, the average rises to 3 µm. The predictions have the same separation in both examples.

Let D be their absolute separation, G the distance from the reference to their closed interval and A the mean of the two absolute errors. When the reference lies between the predictions, the errors sum to D. Outside, the nearer error is G and the farther one is D + G. In either case

    A = D/2 + G.

For the higher weight versus the lower, mean half-separation fell by 0.019450 µm and the mean gap rose by 0.020734 µm. The net increase was 0.001284 µm. This uses the arithmetic mean of separations. The original 7.9% reduction uses their root mean square. Neither change determines the other in general.

## Every pair, including ties

Each row compares the higher weight with a control. The three counts within each cell give **lower, tied, higher error** in that order. Columns group storms by change in drift. A difference within 10⁻⁹ mm counts as a tie.

| Control | Less drift | Tied drift | More drift |
|---|---|---|---|
| Lower weight | 36 / 0 / 31 | 0 / 53 / 0 | 14 / 0 / 30 |
| Scaled control | 38 / 0 / 29 | 0 / 53 / 0 | 12 / 0 / 32 |
| Coarse solver | 2 / 0 / 1 | 0 / 53 / 0 | 2 / 0 / 106 |

No pair changed cells when we replaced the ten-second reference with the two-second replay from the same starts. The two references reuse the same predictions. The scaled control changes the loss scale relative to the fixed ridge penalty. The coarse solver uses no fitted correction.

## Where the change in error came from

All entries are changes in µm, higher weight minus control. The last three columns sum each group's changes in A and divide by **164**, so they add to the change in mean A before rounding. They are contributions to the overall mean, not means within groups.

| Reference | Control | RMS D | Mean D/2 | Mean G | Mean A | Less drift | Tied drift | More drift |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 10s | Lower weight | -0.10079152 | -0.01944985 | 0.02073388 | 0.00128404 | -0.00261592 | 0.00000000 | 0.00389996 |
| 10s | Scaled control | -0.12325163 | -0.02386332 | 0.02351366 | -0.00034966 | -0.00527499 | 0.00000000 | 0.00492533 |
| 10s | Coarse solver | 0.76824122 | 0.24680652 | 1.06438668 | 1.31119320 | -0.02022805 | 0.00000000 | 1.33142125 |
| 2s | Lower weight | -0.10079152 | -0.01944985 | 0.02073388 | 0.00128404 | -0.00261592 | 0.00000000 | 0.00389996 |
| 2s | Scaled control | -0.12325163 | -0.02386332 | 0.02351366 | -0.00034966 | -0.00527499 | 0.00000000 | 0.00492533 |
| 2s | Coarse solver | 0.76824122 | 0.24680652 | 1.06363825 | 1.31044477 | -0.02050316 | 0.00000000 | 1.33094793 |

The result describes error in a simulated contrast. A small reference gap can coexist with a wide interval. The identity explains the arithmetic of the error change without isolating a causal effect of a fitted coefficient. It gives no estimate for new storms or visible shading.

From the repository root run `python -B penalties/storm_interval.py` for the [replay](storm_interval.py) and `python -B penalties/test_storm_interval.py` for [checks](test_storm_interval.py). The [archived output](storm_interval.txt) orders each nine-cell table by drift first and error second. L, T and H mean lower, tied and higher. D, G and A follow the definitions above.
