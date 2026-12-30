# When the same paired outcomes give different finite percentiles

A [reproducible draw table](test_resampling.py) specifies which positions to resample. To reproduce a calculation we also need to know which block occupies each position. Here is an example with 20 invented pairs of trips, one pair per block. Each trip pays +1 on success and −1 on failure. We compare A minus B. The example concerns arithmetic, without a claim of statistical coverage.

## Changing the pairing

A succeeds on the first 12 trips, B on the first eight. The mean difference is .4. Exchange one of B's successes with a failure from a block where A failed. The mean stays .4. After k such disjoint exchanges, the numbers of +2, −2 and zero gains are 4+k, k and 16−2k. The two success totals cannot reveal the exchanges.

Sample 20 blocks with replacement, each equally likely. Divide the coefficient of z^s in

    ((4+k) z + k/z + 16−2k)^20

by 20^20 to get the exact probability of a resampled mean s/10. The lower percentile is the smallest mean with cumulative probability at least .025. It is strictly positive precisely when the probability of a nonpositive mean is strictly below .025.

| Exchanges | Mean | Probability of a negative mean | Probability of zero | Lower percentile |
|---:|---:|---:|---:|---:|
|0|.4|0|.011529|.1|
|1|.4|.021494|.037304|0|
|2|.4|.046534|.048932|−.1|
|8|.4|.127521|.117142|−.4|

One exchange removes strict positivity. Two make the endpoint negative. Each exchange replaces two zeros by a win and a loss. For a convex function f of one gain the expectation increases by [f(2)+f(−2)−2f(0)]/20, possibly zero. Apply this argument to one draw at a time, conditioning on the others, to show that the expected value of any convex function of the resampled mean cannot decrease. Individual tail probabilities need not increase.

## Keeping pairs intact

Now change only the ordering of complete pairs. Use 10,000 draws of 20 indices from NumPy PCG64 with seed 281226. Take the linearly interpolated percentile at zero-based rank 249.975. Start with all positive gains, then negatives, then zeros. Rotate the list among the index positions without rotating the draw table.

For eight positive, two negative and ten zero gains, the exact probability of a nonpositive resampled mean is .028915. The exact lower percentile is zero. At the original ordering 297 draws were nonpositive. After a right rotation by eight positions only 239 were. Both adjacent order statistics changed from zero to .1. The paired data, full mean and exact distribution remained identical.

We considered all 110 triples of counts with more positive than negative gains and 20 blocks, with all 20 cyclic shifts per triple. In 22 triples the finite lower endpoint varied. In two, strict positivity changed. The second was ten positive, three negative and seven zero gains. Right rotation by 15 reduced the nonpositive count from 284 to 242. Both examples had exact lower endpoint zero. These are constructed cases, not frequencies estimated from observed trips.

Keep the block identity, pairing and ordered column list with the sampling rule. Reordering storage is harmless if the index mapping follows it. Neither an unverified reassignment nor choosing a favorable rotation is a valid way to change a result.
