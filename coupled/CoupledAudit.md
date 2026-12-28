# Independent check of the weather and material scores

[Design](CoupledAuditPlan.md) · [Reconstruction](coupled_audit.py) · [Fault controls](test_coupled_audit.py)

All 36 method and split rows and all 16 paired interval rows matched the [original report](results.txt) at seven decimal places. This check used the same archived predictions, shader and fitted weights. It verifies how the results were scored. It adds no new test nights or independent physical measurements.

We matched weather orders by night ID, then computed each predicted contrast and target contrast separately before subtracting them. For normal angles we used the cross product and dot product instead of chord length. We counted how often each night appeared in each bootstrap draw and computed the two percentiles from sorted means. Shuffling complete input rows preserved the matched results. Missing branches, duplicate orders and wrong split labels were rejected.

## Why checking a mean is insufficient

Consider two invented nights with method scores (1, 4) and (5, 2). Correctly paired differences are −4 and 2. Their mean is −1. The four ordered bootstrap samples have means −4, −1, −1 and 2, giving a linearly interpolated 95% interval of [−3.775, 1.775]. Reverse the second method’s night labels and both differences become −1. The mean stays the same while the interval collapses to [−1, −1].

The [original joint comparison](README.md) still missed its goal. Accurate appearance at a given state did not ensure that the supplied state was correct.

[Changing the surface assignment](CoupledAuditSurface.md) tests how much the four fixed surfaces affect these comparisons.
