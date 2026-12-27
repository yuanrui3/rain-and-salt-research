# A density limit rules out a ten-point change across all shift pairings

For the synthetic [four-way material comparison](Results.md), suppose both registration offsets have uniform marginals and the joint density stays between 0.5 and 1.5 times the independent density. **No such distribution can move the neural win probability by ten percentage points.** The change in either direction is at most 11195/131072, less than 8.55 percentage points. This bound allows nonzero correlation and variation within cells.

The [four-cell construction](BoundedCov.md) had already demonstrated shifts of at least 7.30 points even at zero correlation. Its own upper bound applied only to those particular patterns. The following argument removes that restriction.

![The ten-point threshold crosses the upper and lower bounds at relative density deviations of about 0.585 and 0.685.](cov_band.svg)

For a maximum relative density deviation A between zero and one, both bounds scale linearly. Mixing the wider construction with weight A and the independent law with weight 1 − A gives a feasible change of at least A × 2393/16384. Replacing 1/2 below with A gives an upper bound of A × 11195/65536. Below the first crossing a ten-point change is impossible. At or above the second it is feasible. These bounds leave the intervening range open. A [later flow construction](CovFlow.md) lowers the sufficient threshold from about 0.685 to 0.6104.

## Remove what cannot change

Use the independent law as the measure of integration and write the new density relative to it as 1 + d. Then |d| ≤ 1/2. Let H indicate a strict neural win for both material channels at both times. The probability change is the integral of dH. The integral of d times any function of one coordinate is zero because that marginal stays fixed. For any row values r and column values c we obtain

    |change| = |∫ d(H − r − c)| ≤ (1/2) ∫ |H − r − c|.

In each cell take the larger absolute residual at the two certified endpoints of H. This allows either outcome wherever the classification is uncertain. Each cell has independent mass 1/N². The bound therefore holds even if the unknown density favors just the winning part of an uncertain cell.

## A column indicator sufficed

For each vertical offset bin predict a win if a strict majority of its cells are certified wins, otherwise a loss. This lower-median choice can be conservative when uncertain cells straddle the majority threshold. On the 256 by 256 grid this leaves total worst-case residual 11,195. Predicting a constant leaves 18,389. Subtracting a column term retains the gain because the probability in each column must remain fixed.

Rows below give N, the constant, row-only, column-only and two alternating bounds, followed by the smallest. The alternating fits update row and column integers by lower medians of cell midpoints after subtracting the other term, rounding half-integer choices down. They start in either order and stop at a fixed point or after 20 sweeps. Neither order improved on columns here. We do not claim the bound is tight.

```
128 291/2048 291/2048 2849/32768 2849/32768 2849/32768 best 2849/32768
256 18389/131072 18389/131072 11195/131072 11195/131072 11195/131072 best 11195/131072
```

Run `python -B registration-law/test_cov_limit.py`. The [planned audit](CovLimitPlan.md) rebuilds the cells by tent interpolation, checks each residual sum and tests all balanced two-level density patterns on two small grids. A checkerboard event attains a change of 1/4 there. The assumed density limit has not been measured on a camera.
