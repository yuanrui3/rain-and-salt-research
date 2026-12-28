# Which rounding policies permit a reversal?

[Plan](DriftOrderHalfPlan.md) · [Scores](drift-order-half.txt) · [Calculation](drift_order_half.py) · [Independent covariance check](test_drift_order_half.py)

The [half-throughout arithmetic path](DriftOrderArithmetic.md) allowed a negative pooled difference with independently chosen table entries. How much freedom does that require? Keep the same half operations and measure mean squared normal contrast drift for both minus main over 164 pairs and 16 sites.

| Rounding policy | Minimum | Maximum |
| --- | ---: | ---: |
| One threshold | 3.991395e-09 | 4.695636e-09 |
| One threshold per site | 3.421437e-09 | 5.704504e-09 |

All 8954 common threshold intervals stayed positive. Even the sum of the separate site minima stayed positive. Each [threshold](DriftOrderCut.md) applies to the fractional position between adjacent half levels. Equal breakpoints switch together, followed by deterministic half normalization. The score calculation uses exact integers. Direct four-cell updates independently reproduced every change.

## A random table drawn once

For each component with neighbors a < x < b, choose b with probability (x − a)/(b − a), otherwise a. Draw independently for every distinct key, site and component, then reuse that table on every repeat. Exact values stay fixed. The input component is unbiased. Nonlinear normalization and squaring need not preserve that property.

The pooled difference has mean 4.346307e-09 and standard deviation 2.844369e-10. Pair interactions account for 41.74% of the variance. Cantelli's inequality gives an upper bound of 0.004265 on the probability of a nonpositive difference. The [component bound](DriftOrderTail.md) is much tighter. These statements apply only to the specified draw law. They give no measured device failure rate.

## Moment calculation

Write the signed score as a sum of single-key and two-key costs after combining repeated terms. For each pair cost h(X,Y), subtract its mean and split the result into its two centered conditional expectations and a residual. The residual has zero conditional mean given either key. Combine all single-key terms for a key before computing their variance. Different centered keys are orthogonal by independence. The residuals are orthogonal to those keys and to other pairs' residuals, even when two pairs share one key, by conditioning on that shared key. Thus the variances add.

An initial implementation mixed two denominator scales for the single-key terms. Its standard deviation exceeded the entire attainable range. We corrected the scale and checked the revised per-site moments exactly against a separate rational sum of all factor variances and shared-key covariances. A floating-point version of this check lost precision through cancellation and was replaced without relaxing the comparison.
