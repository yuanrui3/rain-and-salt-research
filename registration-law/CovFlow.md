# A balanced shift law nearly attains the column bound

The [column argument](CovLimit.md) bounds the change in the probability that a neural material beats a table on both channels at both times. We can now construct a zero-correlation law that comes within **0.016 percentage points of the optimum** for uniform marginals and density at most twice the independent density. The value of that optimum is less precisely known. It lies between 16.38 and 17.09 percentage points.

## The original certificate failed

Write H for the win indicator and C for the published column prediction. Assign each cell a sign S. If every row and column has equally many signs of each kind, the relative density 1 + S preserves both uniform marginals. Its probability change is the independent mean of S(H − C) because the column terms cancel. To attain the mean absolute residual, we need the sign to agree with every nonzero residual.

Our [first design](CovFlowPlan.md) made the conservative choice of fixing a sign even in an uncertain cell whenever a nonzero residual was possible. On the 256 grid, columns 97 and 98 together demanded five more positives than their combined capacity. The first calculation stopped at a negative remaining capacity. The positive-demand subproblem has 2,252 requests but can serve only 2,247. In each column the smaller of demand and capacity is both a cut bound and achievable within that subproblem. Neither search order can overcome this obstruction. The coarser grid also failed.

An independent check initially assumed the column choice minimized the worst binary score in each column. The actual lower median predicts zero unless a strict majority is certified positive. In column 97 the 126 certain and 132 possible wins make those rules differ. We corrected the description and checked against the actual predictor. The original numerical bound is unchanged.

## Releasing only uncertain signs

The [follow-up](CovRelaxPlan.md) releases five uncertain cells in ascending row order within the overloaded columns. With all other constraints fixed, integer flow assigns the remaining positive signs. Rows supply the still-needed positive counts and columns accept their remaining demand. Each free cell has unit capacity.

Two orders favor columns close to either the row or its reflection. Both fill all demands. Their signed product moments have opposite signs, so mixing the first with weight 44325771/51913475 and the second with the remaining weight gives exactly zero correlation. Negating both masks gives the opposite probability change.

Each released cell costs at most two residual units relative to the unknown true absolute residual. That gives a gap of at most 10/65536 in probability between the construction and the upper bound, even for a competitor with nonzero correlation. Separately, counting only certain disagreements and subtracting five gives a guaranteed change of 10737/65536. The earlier upper bound is 11195/65536. The difference between those two numbers includes uncertainty about the event inside boundary cells.

For a relative density deviation A between zero and one, multiply the signs by A. A ten-point change is impossible below 65536/111950 and feasible from 65536/107370 upward. The new sufficient threshold is approximately 0.6104, improving on the [earlier construction](BoundedCov.md). [Finer integration](CovRefine.md) of these same assignments reduces it further to about 0.5978.

## Checks

For each grid the rows report original positive demand and cut, relaxed probability bounds and maximum gap, then remaining flow deficits, unscaled signed moments and the mixture weight.

```
128 original demand 620 cut 614 excess 6 columns 48 49
128 bounds 327/2048 2849/16384 gap 3/4096
deficits 0 0 moments 6643376 -43831096 weight 5478887/6309309
256 original demand 2252 cut 2247 excess 5 columns 97 98
256 bounds 10737/65536 11195/65536 gap 5/32768
deficits 0 0 moments 121403264 -709212336 weight 44325771/51913475
```

Run `python -B registration-law/test_cov_flow.py`. Independent tent interpolation checks each residual contribution, the released cells, both marginals and the product moments. A separate impossible example verifies a cut of six against demand eight. These are constructed distributions for fixed synthetic fields, with no new calibration data.
