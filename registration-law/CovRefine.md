# Locating the ten-point threshold for registration error

How far can a neural material's four-way win rate move when each coordinate of a registration shift stays uniform? For the [fixed synthetic fields](Results.md), let A limit how far the joint density can deviate from the independent density in either direction, as a fraction of that density. A ten-percentage-point change is **impossible at A = 0.5969 and feasible at A = 0.5978**. The example that achieves it has zero correlation. The exclusion holds even without fixing correlation.

This brackets a sensitivity threshold for a particular event. It does not estimate the errors of a real camera. A [paired calibration design](PairedShift.md) tests the ten-point difference directly when independent measurements become available. The four comparisons are roughness and normal response errors at 8 and 12 seconds on 165 registered interior sites. A joint win requires strictly lower error than the fitted table in every comparison.

## Keep the law fixed and refine just the integration

We kept both [flow assignments](CovFlow.md), their exact mixture and the original predictor on 256 columns. Let H denote the win indicator, C the column prediction and S the mixture of the two sign masks. Expectations below are under independent uniform offsets.

| Quantity | Definition | Certified interval in percentage points at A = 1 |
|---|---|---:|
| Universal upper bound | E[abs(H − C)] | 16.7401 to 16.7509 |
| Constructed change | E[S(H − C)] | 16.7296 to 16.7404 |
| Difference between these two quantities | E[abs(H − C) − S(H − C)] | 0.01038 to 0.01064 |

The last row bounds the cost of using this construction instead of an unknown optimum from above. It gives no positive lower bound on that cost. The upper bound itself may be loose. Computing the difference directly matters because both integrals use the same uncertain cells. The integrand of the difference vanishes outside the five parent cells where we released a sign constraint.

Each quartering leaves the probability density unchanged. For each of the four bilinear error fields, nonpositive corner values with at least one strictly negative corner imply a strict neural win in the interior. A field with no negative corner rules out a joint win. We split only undecided cells and keep the full range of both outcomes wherever uncertainty remains. Cell boundaries have zero probability for these bounded densities.

## Scaling the conclusion

The [upper bound](CovLimit.md) scales with A. Relative densities 1 + AS and 1 − AS give opposite changes of the same size. Dividing 0.1 by the upper endpoint of the first row gives an exclusion boundary. Dividing 0.1 by the lower endpoint of the second gives a sufficient deviation. The interval between them remains unresolved. This narrows the earlier bounds without fitting new masks.

Run `python -B registration-law/test_cov_refine.py`. The [planned check](CovRefinePlan.md) compares parent-local subdivision with a global sweep using independent integer tent interpolation. Every interval nests within its predecessor. The columns give depth and lower and upper bounds for each of the three rows above in probability units. The last line gives the exclusion and feasibility boundaries.

```
0 5371/32768 11195/65536 10737/65536 5595/32768 0 5/32768
1 5433/32768 44369/262144 21719/131072 44343/262144 1/16384 9/65536
2 174693/1048576 176501/1048576 87291/524288 88195/524288 45/524288 33/262144
3 700547/4194304 704165/4194304 175027/1048576 351863/2097152 99/1048576 241/2097152
4 2805829/16777216 1406531/8388608 350507/2097152 2811289/16777216 211/2097152 929/8388608
5 11230513/67108864 2811245/16777216 11223443/67108864 5618955/33554432 1725/16777216 905/8388608
6 1404263/8388608 44965349/268435456 2806763/16777216 44937141/268435456 6967/67108864 7137/67108864
threshold 134217728/224826745 8388608/14033815
```
