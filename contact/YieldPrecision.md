# When rounding still lets us recover the whole curve

In the [yield model](YieldArchive.md), one archive represents the final indentation for every threshold. How much readout precision is necessary if we can query this curve before saving? With 32 byte pressures and a cap of 64, there are two different answers.

* With arbitrary absolute error of at most ε, exact recovery for all histories requires **ε < 1/64**. One extra query after the integer samples suffices in that regime.
* With deterministic rounding to the nearest whole unit, **five extra queries** after the integer samples suffice and sometimes all five are necessary. Each extra threshold can depend on earlier readings.

Both statements assume exact threshold placement. The queries vary the yield threshold on the same prescribed pressures. They do not rerun a contact solver. Units here are the synthetic excess units of the model.

## Finding the missing slope

Consider a window of n ≥ 1 ticks with integer pressures from zero through P, where P ≥ 1. The cap C is a positive integer. Write m for the first integer threshold whose response d is below C. The integer samples determine the answer everywhere except possibly in the unit interval immediately before m. If m is zero there is no such interval.

For m positive, at a distance u back from m, the response is min(C, d + ku). The unknown integer k counts pressures at least m. Write s = C−d. The candidate slopes run from max(s,h) to n, where h counts pressures strictly above m. The next integer difference gives h, or h is zero if m = P.

## A sharp bound for arbitrary readout errors

Set R = max(1, C−(n−1)(P−1)) and D = min(1, R/n). The smallest possible maximum absolute difference between two distinct response curves is D.

If two curves differ at an integer, their distance is at least one. Otherwise they have the same m and d. A slope ambiguity requires h ≤ n−1. Since each positive excess at m is at most P−1, this implies s ≥ R. At u = s/n even the steepest candidate only reaches the cap. Adjacent slopes therefore differ by s/n at this point. This proves the lower bound and supplies the query.

For D below one, use the [two histories at the sampling limit](YieldArchive.md). Set m = 1, distribute C−R excess units among n−1 slots of capacity P−1, add one to each and append zero or one. The curves have slopes n−1 and n. Their separation increases up to u = R/n, then falls to zero as the shallower line catches up. Their maximum separation is exactly D. If D is one, a single unit reading versus all zeros attains it.

For 2ε < D, round the integer samples to their exact integer values. If needed, query at m−s/n and select the nearest admissible slope. The separation just proved guarantees uniqueness. For 2ε ≥ D, an adversary can return the pointwise midpoint of the two closest curves on every query. This defeats even adaptive sampling with no limit on the number of queries.

## Five binary decisions from whole readings

Nearest-integer rounding has a known transition at d + 1/2. To test whether k exceeds a candidate integer j between the current lower and upper bounds, query at

    threshold = m − 1/(2j+1).

A rounded reading above d implies k ≥ j+1. A reading of d implies k ≤ j. No tie is possible because 2k cannot equal the odd number 2j+1. Clipping cannot erase the transition because C ≥ d+1. Binary search uses at most ceil(log₂ n) additional queries.

For 1 ≤ C ≤ P this bound is sharp. Consider histories consisting of one C, then k−1 ones and n−k zeros, for k = 1 through n. All integer responses match. Only thresholds strictly between zero and one can distinguish the histories. There, a whole reading can only be C−1 or C. A decision tree must separate n distinct curves with binary observations. In the 32-tick example, the histories share 256 integer readings and need five more in the worst case. This lower bound is for the extra queries after the integer readings are supplied.

The reader exploits the exact placement of a rounding transition. It has no such promise under arbitrary bounded error. A threshold grid, jitter in the threshold or simultaneous rounding and noise would require separate analysis.

## Checks

The [reader](yield_precision.py) uses rational thresholds. The [independent test](test_yield_precision.py) measures pair distances at integer knots and at both curves' exact clipping locations. It checks 61,188 pairs over 116 small domains, 5,688 reconstructions just below the bound, 2,844 histories with whole readings and all 32 paths of the five-query example. These are constructed tests. They do not estimate instrument accuracy.

## When the threshold dial also has a grid

Keep whole readings but now round half units upward and restrict the query threshold to multiples of 1/q. Here q counts subdivisions per pressure unit. For 32 ticks and cap 64 on byte pressures, the **smallest working q is 1,405**. Every q from 1,923 onward works. Resolution alone can be misleading. A 1,408-step grid works and a 1,409-step grid fails because their sample positions differ. The number of extra readings on any working grid remains at most five.

| Subdivisions q | Distinguishable slopes in the 32-history example |
| --- | ---: |
| 32 | 7 |
| 256 | 19 |
| 1,024 | 30 |
| 1,404 | 31 |
| 1,405 | 32 |
| 1,408 | 32 |
| 1,409 | 31 |
| 1,922 | 31 |
| 1,923 | 32 |
| 2,048 | 32 |

### Which grids work?

At distance i/q before m a whole reading first exceeds d at index bₖ = ceil(q/(2k)). For all slopes 1 through n to be distinguishable by this test, these indices must decrease strictly. That condition suffices because a query at index bⱼ₊₁ splits the candidate slopes at j. For 1 ≤ C ≤ P it is also necessary. The binary family above gives exactly these switches, so two equal indices give identical readings everywhere on the grid.

For n ≥ 2, the last failing grid has q = 2(n−1)². Indeed, if adjacent slopes j and j+1 switch at the same index a, then 2(j+1)(a−1) < q ≤ 2ja. Thus a ≤ j and q ≤ 2j². The last two slopes coincide at the claimed limit.

### Finding the first working grid

Write B for the smallest positive integer greater than n+1−2√n. Then the first working subdivision count is

    q* = 2 floor((B+n−1)² / 4) + 1.

To prove necessity, let b be the last switch index bₙ on a working grid. Strict decrease implies bₖ ≥ b+n−k. Hence q > 2k(b+n−k−1) for every k, while q ≤ 2nb. For 1 ≤ b ≤ n the maximum of k(b+n−k−1) over the integer indices is floor((b+n−1)²/4). This maximum must be below nb, equivalent to (n−b+1)² < 4n. Thus b ≥ B and q ≥ q*. If b exceeds n then q exceeds 2n², already above the bound.

For sufficiency take q = q*. By construction q ≤ 2nB and bₖ ≥ B+n−k. For k ≥ B we have k(B+n−k) ≥ nB, giving the matching upper bound bₖ ≤ B+n−k. For k < B the two unrounded switch positions q/(2k) and q/(2(k+1)) differ by more than one, since q > 2B(n−1) ≥ 2k(k+1). These inequalities cover every adjacent pair. For n = 1 one subdivision suffices.

The [grid checks](test_yield_precision.py) enumerate the first and last transitions through 42 ticks, test every point of the ten grids in the table on the binary family, and check the five adaptive probes on each working example. The bound concerns exact rational threshold placement and a specified rounding convention. It is not a measurement of available sensing precision.

## What if the dial and the reading are both imperfect?

Consider n ≥ 2, P ≥ 1 and a positive integer cap. Allow the requested threshold to move by at most δ within [0,P]. Then add an error of magnitude at most β to the clipped response before rounding half units upward. The errors can change on every query. Assume 0 ≤ β < 1/2. We want an exact answer for every admissible history, even with these errors.

With a continuously adjustable dial, the following condition suffices. It is also necessary for 1 ≤ C ≤ P.

    2n(n−1)δ + (2n−1)β < 1/2.

For 32 ticks, the separate limits are δ < 1/3968 with perfect readings and β < 1/126 with perfect placement. Both types of error spend the same margin. For example, take δ = 1/16000 and β = 1/500. A 2,048-step dial works without these errors but loses its guarantee with them. A 4,096-step dial still works. The [reader](yield_precision.py) retains the same bound of five additional queries.

### Derivation

Over a threshold displacement of δ each tick's contribution changes by at most δ. The outer cap cannot enlarge that change. Hence the integer readings remain exact after rounding when nδ + β < 1/2, which follows from the stated condition. Use their m and d as before.

To split slopes j and j+1, choose the distance u before m in this interval.

    (1/2 + β)/(j+1) + δ ≤ u < (1/2 − β)/j − δ.

For slope at most j, even moving farther back and increasing the reading leaves it strictly below d + 1/2. For slope at least j+1, moving closer and decreasing the reading still gives at least d + 1/2. The cap is at least d+1, so it cannot reverse that conclusion. The lower endpoint works at equality because the reader rounds half units upward. All these probes stay within the boundary segment even with placement error.

The interval has positive width exactly when 2j(j+1)δ + (2j+1)β < 1/2. The tightest split is j = n−1. On a dial with q subdivisions per unit, each interval must also contain a multiple of 1/q. Check the smallest multiple at least as large as the lower endpoint. In the example, the final split needs u in [63/4000, 7937/496000). It contains 65/4096 and no multiple of 1/2048. The remaining splits also pass at 4,096.

For necessity, use the same binary family as above. For thresholds in [0,1], responses only round to C−1 or C if the perturbations stay inside that interval. Outside it the candidate curves agree and the errors may be zero. If a split has no allowed probe in its interval, every possible probe permits a common reply for the two adjacent slopes. Below the lower endpoint both can give C−1. At or above the upper endpoint both can give C. For this argument placement can stop at either endpoint of [0,1]. Even an adaptive strategy can therefore receive the same transcript on both histories. This establishes the sharp failure condition, including equality.

The [independent tests](test_yield_jitter.py) construct reply sets directly from clipped depths at the extreme allowed placements. They compare grid feasibility against pairwise separation of the reply sets and test exact ties at the continuous limit. These guarantees rely on independent worst-case errors per observation. A single unknown calibration offset shared across all queries would define a different problem.
