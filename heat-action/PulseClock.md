# More clock bins can increase average error

When a future heat pulse is timed continuously but its timestamp is rounded to a bin, the best way to save the initial state depends on that binning. In the [synthetic two-sequence example](PulseMenu.md), with 88 possible save messages, **175 equal clock bins first brought the mean down to one wrong observation or less**. At 256 bins the best possible mean was back above one. Doubling the bin count can never hurt because it preserves each old boundary. Changing to an unrelated grid need not preserve them.

## What the decoder sees

Take independent uniform threshold time q and action time t in the same two-millisecond interval. Rescale both to [0,1]. The initial heat determines q. The encoder sends one of K messages before t is chosen. The pulse takes effect at its actual time, but the decoder receives only its bin among B equal intervals.

The warm sequence occurs for q ≥ t and the cold sequence otherwise. Exactly 351 of 541 timestamps differ. Given a message and a time bin, choosing the more probable sequence minimizes expected errors at every differing stamp. Any tie can be settled either way.

## Reduction to distances

For a fixed message, the chance that q ≥ t decreases or stays constant as the bin moves later. This follows from independence even if the message groups disjoint sets of q. Thus some optimum uses a single switch for that message, predicting warm in the first i bins and cold in the rest. The switch can be at either endpoint.

For fixed q, the prediction fails when t lies between q and i/B. The probability is |q − i/B|. The encoder can send the nearest switch. Conversely every collection of such switches gives a valid code. This proves the optimum equals 351 times the smallest mean distance to at most K points of the clock grid.

## Exact integer construction

Use k = min(K, B + 1) distinct switches since adding one cannot increase distance. In units of one bin let the k + 1 gaps from the left endpoint through the switches to the right endpoint be g₀,…,gₖ. The end gaps may be zero. Interior gaps are at least one. The minimum expected count is the minimum of

    351 [2g₀² + g₁² + … + gₖ₋₁² + 2gₖ²] / (4B²).

An interior gap contributes two equal triangles under the nearest-distance curve. Each end gap contributes one triangle extending across the entire gap. For k = 1 the interior sum is empty. Start with the minimum gaps and spend the remaining B − k + 1 units on the cheapest available increments. A gap with weight w costs w(2g + 1) to lengthen by one. Each gap's costs increase, so selecting the cheapest next increment takes the globally cheapest feasible prefix of these lists.

With all B + 1 switches, the mean is 351/(4B). With K = B the optimal mean is 351(B + 1)/(4B²). If instead the save just identifies the same bin partition as the clock, the mean is 351/(2B). Only equal bins cause ambiguity, with equal probabilities for both orderings.

## Results

| Clock bins | Mean mistakes with 88 messages | Fewest messages for mean ≤ 1 |
|---:|---:|---:|
| 87 | 1.0086 | Impossible |
| 88 | 1.0085 | 89 |
| 89 | 1.0081 | 89 |
| 128 | 1.1140 | 99 |
| 176 | 0.9972 | 88 |
| 256 | 1.0069 | 89 |
| 2,000 | 0.9975 | 88 |

At fixed K = 88, the optimum increased in 63 of the 255 consecutive steps from B = 1 through 256. The first increase was from 89 to 90. None of the 128 doublings ending at or below 256 increased the optimum.

## Checks

The [calculation](pulse_clock.py) integrates the proposed cells directly and checks every message count through B + 1 by a separate ordered-center recurrence for B up to 32. For B up to four it also enumerates arbitrary sets of binary decision strings with no ordering restriction. For each q it takes the cheapest string. Within a bin, each string's error length in bin units has slope ±1 and integer endpoint values. Intersections therefore occur only on half-bin boundaries or across coincident segments. Midpoint integration on half bins is exact.

[Plan](PulseClockPlan.md) · [Exact fractions](pulse-clock.txt) · [Exact-time comparison](PulseMean.md). The time distribution is uniform in threshold time, not heat. The result relies on an invented binary reset, independently uniform times, an optimized deterministic encoder and exact comparisons. It does not measure game storage or visibility.

[The repeating penalty](PulsePeriod.md) gives the last clock count that misses the one-error target.
