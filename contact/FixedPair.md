# What if both initial depths are known before saving?

Two initial depths one unit apart can require very different amounts of memory. Take a depth cap of 255 and a past record of 16 shared ticks. For depths 128 and 127, even 16 more ticks cannot change the difference. It takes **zero bits** to report that difference. For depths 1 and 0, the answer over the same horizon requires **five bits**. Both figures assume the decoder already knows the two initial depths and which branch is which.

The [known pair calculation](KnownPair.md) allows unlimited time to reach any endpoint pair compatible with the starting gap. Here we limit both the past and the future. The [other bounded calculation](BudgetContrast.md) lets the reader choose the initial pair after the record is encoded. Here we fix it before encoding. These changes affect which histories must be distinguished.

## Exact rule

Each shared tick adds −1, 0 or 1 to each depth and clips the results independently to the integers from 0 through N. A decoder must report the signed difference after any supplied sequence of at most h additional ticks. A wait lets us include every shorter sequence. We count fixed-width messages for a single known ordered pair. The cap and both time budgets are shared as well.

First enumerate the endpoint pairs reachable in the past budget. Different signed differences already separate two records at time zero. All equal pairs stay equal. For a given positive absolute gap, sort each pair into low and high depths. Record its low depth unless both depths lie in [h, N − h]. All pairs of that gap inside the interval can share one message. Neither endpoint can lose a unit to clipping in h ticks, even on a path that changes direction.

To see necessity, take two pairs of the same positive gap at different heights. If the smaller low depth is below h, subtract one repeatedly for one more tick than that depth. Only the lower pair loses a unit of gap. Otherwise, if the greater high depth is above N − h, use the corresponding upward sequence. These cover every separation required by the rule. This also gives a decoder. Use any reachable representative of the class, replay the supplied suffix and restore the known order. Each distinguishable class needs a different message, so the minimum number of bits is the ceiling of the base-two logarithm of the class count.

## Where the savings occur

Cells show classes followed by bits in parentheses. Endpoints count distinct ordered pairs before merging. Reversing either starting order negates the signed result and leaves all counts unchanged.

| Initial depths | Endpoints | h = 0 | h = 4 | h = 5 | h = 16 | h = 255 |
|---|---:|---:|---:|---:|---:|---:|
| 0, 0 | 17 | 1 (0) | 1 (0) | 1 (0) | 1 (0) | 1 (0) |
| 1, 0 | 33 | 2 (1) | 6 (3) | 7 (3) | 18 (5) | 18 (5) |
| 16, 0 | 153 | 17 (5) | 75 (7) | 87 (7) | 153 (8) | 153 (8) |
| 128, 127 | 33 | 1 (0) | 1 (0) | 1 (0) | 1 (0) | 33 (6) |
| 144, 111 | 33 | 1 (0) | 1 (0) | 1 (0) | 1 (0) | 33 (6) |
| 254, 239 | 138 | 16 (4) | 70 (7) | 81 (7) | 137 (8) | 138 (8) |
| 255, 0 | 108 | 17 (5) | 101 (7) | 107 (7) | 108 (7) | 108 (7) |

For example, depths 1 and 0 can reach either (5, 4) or (6, 5) by moving upward and waiting. Four more ticks cannot distinguish them. Five downward ticks leave gaps zero and one. The [example program](fixed_pair.py) prints a distinguishing sequence for each increase in the table, including the reverse orders. A negative count denotes downward ticks.

## Maximum over all 65,536 ordered starts

| Future ticks | Largest class count | Bits | One maximizing pair | Ordered starts attaining maximum | Classes if pair chosen later | Bits if chosen later |
|---|---:|---:|---|---:|---:|---:|
| 0 | 17 | 5 | 0, 16 | 958 | 108 | 7 |
| 4 | 111 | 7 | 0, 250 | 8 | 511 | 9 |
| 5 | 123 | 7 | 0, 249 | 4 | 525 | 10 |
| 16 | 153 | 8 | 0, 16 | 900 | 525 | 10 |
| 255 | 153 | 8 | 0, 16 | 900 | 525 | 10 |

For each increase in the maximum, consider a start attaining the new maximum. From (0, 250), the endpoints (0, 235) and (1, 236) separate after one downward tick. From (0, 249), the endpoints (4, 242) and (5, 243) separate after five downward ticks. From (0, 16), the endpoints (5, 11) and (6, 12) separate after six downward ticks. In each case the two gaps agree throughout the previous query horizon.

Only four ordered starts attain the five-tick maximum. Even the widest initial gap misses it. At longer horizons the maximum class count stops growing while some individual pairs still separate. For example, from 128 and 127 the reachable endpoints (112, 111) and (113, 112) separate after 112 downward ticks.

This [synthetic comparison](FixedPlan.md) measures exact information for a difference query. It excludes the cost of recording the starting pair and storing a decoder. An independent future action on one branch, a request for absolute depth or a different update law changes the problem. No game footprint measurement or physical recovery rate enters these counts.

## Checks

Run `python -B contact/fixed_pair.py` and `python -B contact/test_fixed.py`. The [maximum search](fixed_max.py) generates 525 distinct past maps and evaluates every starting pair up to reversal. The [second calculation](test_fixed.py) instead propagates displacement pairs and records the first tick when each monotone direction can reduce the gap. It checks the maxima and their multiplicities. For caps zero through seven it also builds the exact continuation partitions by refining the signed difference using all three next steps. It checks 11,664 combinations of cap, ordered start, past budget and horizon.

## A decoder and a limit on reuse

The [lookup implementation](fixed_codec.py) rebuilds the same codebook at each end by visiting reachable endpoints in lexicographic order. The first pair in a class supplies its representative. The encoder replays the actual history and returns the integer label of its class. The receiver replays a query from the representative. This is a demonstration of sufficiency. The reported bit counts apply to the integer label alone and exclude the lookup table, the initial depths, the budgets and the cost of constructing the table.

For the example starting from 1 and 0, the four-tick code merges the two records described above. A receiver cannot safely extend the horizon by replaying an extra tick from its representative. It must reject that request. A record originally encoded for five ticks gives both answers correctly.

Run `python -B contact/test_fixed_codec.py`. The [round-trip test](test_fixed_codec.py) builds a fresh receiver, uses one past history per reachable endpoint and enumerates all suffixes for caps and past lengths through four and horizons through the cap. At cap 255 it uses selected monotone runs and a changing-direction suffix on the listed starts and their reversals. It also checks the rejected extension, invalid labels and malformed steps.
