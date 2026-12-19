# How much of the improvement survives subtraction?

**Three readings reduced mean ice thickness error by 10.647 µm in wind. Of that reduction, 10.542 µm came from errors shared by the two weather orders.** The remaining 0.104 µm is half the improvement in the error of the signed weather effect. This calculation uses the published continuous-reference means. The same pattern holds with the two-second reference.

![Mean absolute thickness error falls from 15.803 to 5.156 micrometres. The shared part falls from 14.931 to 4.388. Half the effect error falls from 0.872 to 0.768.](shared.svg)

[Rules fixed after the original comparison](Interpretation.md) · [Input report](results.txt) · [Calculation](interpretation.py) · [Checked values](interpretation.txt) · [Figure and independent arithmetic](figure.py)

## Why the errors separate

At one site let a and b be predicted minus reference thickness under wet-first and dry-first weather. Suppose both estimates are too high, by 9 and 7 µm. The average absolute endpoint error is 8 µm. Subtracting the predictions cancels 7 µm of error in each branch, leaving 2 µm of error in the difference. The shared amount is also positive if both predictions are too low. Opposite signs give no cancellation.

Write E for (|a| + |b|)/2 and D for |a − b|. Let C be the smaller absolute error when both errors have the same sign and zero otherwise. Then

    E = C + D/2.

For like signs, subtracting the smaller magnitude leaves the difference in magnitudes. For opposite signs, the magnitude of the difference is the sum. The identity therefore holds at each site, then under the same averaging over sites and storms. The factor of two comes from averaging two endpoint errors.

| Reference in wind | Decrease in E (µm) | Decrease in C (µm) | Half the decrease in D (µm) | Share of decrease in E from C |
|---|---:|---:|---:|---:|
| Continuous | 10.646545 | 10.542380 | 0.104165 | 99.0216% |
| Two seconds | 10.645030 | 10.541092 | 0.103939 | 99.0236% |

Each decrease is last reading minus three readings using 4,096 candidates. The table rounds each column independently. Allowing each printed mean to vary by 0.0000000005 mm changes either percentage by less than 0.00001 percentage points. That bound concerns printed digits only. In calm air both decreases are zero and the ratio is undefined.

The 99% is an accounting identity applied to these errors. It tells us how much the shared magnitude fell in aggregate. It cannot tell us the fraction of sites that improved, the cause of the shared error, or the perceptual size of the difference.

## Which uncertainty was measured?

Both screens use the windy continuous reference and 5,000 resamples of 96 whole storms with replacement. Each score first averages the appropriate sites, branches and material samples within one storm. [Scoring](../inverse-cost/compare.py) takes the absolute value **after** forming the signed order contrast at each site. [The runner](score.py) and [count checks](checks.py) use the same storm as the unit for paired differences.

| Comparison | Subtraction | What received a 95% percentile interval |
|---|---|---|
| History, seed 41904 | Three readings minus last, dense bank | Endpoint thickness MAE only. The limits were −0.018009630 and −0.005492892 mm. |
| Search cost, seed 8361 | 128 minus 4,096 candidates, three readings | Six separate differences covering endpoint and order errors plus roughness and normal error for two materials. |

The [six cost limits](README.md#the-cost-comparison) all cleared their strict margins even allowing for rounding. The smallest relative headroom was for table roughness, whose upper limit was 0.000031794 against 0.00005. The shared resamples preserve dependence between columns. The procedure did not construct a simultaneous confidence region. The order interval in the cost comparison answers a different question from the effect of adding two readings.

The published summaries give the mean order-error change with additional history, −0.000208330 mm. They supply no storm-level pairing for an interval on that change or on the 99% share. Neither interval above can be transferred to those quantities.

## Why the pairing matters

These two **invented examples** reproduce the four windy continuous means for the dense fits. Each method has constant endpoint error E. In half the 96 artificial storms its effect error is zero and in the other half twice its mean effect error. We construct residuals E ± D/2 for each assigned D. The examples change only which storms have high effect error in both methods.

| Pairing of high errors | Mean change (mm) | Exact bootstrap percentiles, 2.5% to 97.5% (mm) |
|---|---:|---:|
| Same storms | −0.000208330 | −0.000251732 to −0.000164928 |
| Opposite storms | −0.000208330 | −0.000891573 to +0.000474913 |

Every storm has the same endpoint difference across these examples. Each method's entire marginal distribution stays fixed. Yet only the second interval contains zero. The resampled count from either half has a binomial distribution with 96 draws and probability one half, so these examples admit exact percentiles without Monte Carlo sampling. They do not reproduce the measured endpoint interval or estimate uncertainty in the original study.

## Reproduction

Run `python -B development/interpretation.py` and `python -B development/figure.py` from the repository root. Both read summaries only. The first checks 4,225 integer residual pairs, verifies all six cost comparisons and checks binomial weights by convolution and small exhaustive counts. The second uses decimal arithmetic to check the decomposition in all four conditions. The original study, its thresholds and both decisions remain unchanged.
