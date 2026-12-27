# A bounded shift density can still move joint wins by more than ten points

In the [registered material comparison](ZeroCov.md), keep both signed marginals uniform and correlation zero. Limit the joint density to at most twice the independent density. Two explicit distributions then move the probability of a neural four-way win **by at least 14.60 percentage points in opposite directions** relative to independence. Neither distribution concentrates the noise on a line.

## Four cells at a time

Pair each row with the row half a grid away and likewise each column. Start with equal mass on every cell. In each resulting four-cell block raise the density on one diagonal by a fraction A of the independent density and lower it on the other diagonal by the same amount. Every marginal remains uniform. In normalized coordinates the two bin centers on either axis differ by one, so every block changes the signed product moment by the same magnitude A/65536. Use each diagonal equally often to cancel these changes.

For a positive diagonal choice, let a and b be lower and upper bounds on the winning fraction summed over its two cells minus that summed over the opposite two. Use the [cell certificates](Results.md) conservatively. A negative choice gives bounds −b and −a. The [planned construction](BoundedCovPlan.md) assigns positive signs to the half with largest a. To bound the best possible increase within this family, rank instead by a + b, the gain in the upper bound from a positive choice. Reversing every sign reverses the change.

| Density relative to independence | Constructed increase in percentage points, rounded outward | Upper limit within this family |
|---|---:|---:|
| 0.5 to 1.5 | 7.30 to 7.65 | 7.65 |
| 0 to 2 | 14.60 to 15.30 | 15.30 |

The ten-point change is excluded for the narrower four-cell construction. A [subsequent bound](CovLimit.md) excludes it for all laws with the narrower density limit and uniform marginals. At the wider limit the construction itself proves feasibility. These are synthetic distributions, without calibration to a camera.

The rows give A, lower and upper changes for the construction, and the optimized upper bound as probability fractions.

```
1/2 2393/32768 10025/131072 10025/131072
1 2393/16384 10025/65536 10025/65536
```

Run `python -B registration-law/test_bounded_cov.py`. The check integrates all cells in both directions and compares the optimization rule with exhaustive balanced signs on a small grid.
