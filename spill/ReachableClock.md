# When can the drying clock actually start?

The [all-interval fit](ClockBound.md) protects against a reset at any tick followed by an arbitrary dry spell. Water can rule out some of those intervals. Here we know the wet sites at each tick. A reset overwrites the past completely. A return during a wet tick incurs zero error. Never-wet sites start dry and stay dry until reached, so we omit them from log comparisons.

## The same clock can prefer three different scales

Consider the same four increments of true log loss (2, 0, 0, 2) and unit reference increments. Every reached site resets to 1. Every other site dries by the loss that tick. Consider all return times, including those before the end.

| Wet sites at times 0 through 4 | Smallest best scale | Worst absolute log error at that scale | Error using the all-interval scale 2/3 |
|---|---:|---:|---:|
| Any hypothetical reset and dry interval | 2/3 | 4/3 | 4/3 |
| One low site, reached at 0, 2 and 3 | 2 | 0 | 4/3 |
| Add a higher site reached only at 0 | 1 | 1 | 4/3 |

The low site dries only at ticks 1 and 4. Its maximum error is |2−a| for scale a. The high site stays dry after time 0, so its error at tick 3 is |2−3a|. Those two errors force a maximum of at least 1. At scale 1 the high site's signed errors at ticks 1 through 4 are 1, 0, −1 and 0. The low site's largest error is also 1. Thus an exact fit at the lower bank can fail for a higher site. These are constructed examples. We have no evidence for the prevalence of any of these schedules outdoors.

## A single pass over rank changes

Assume a fixed ordering of sites such that at each tick the wet set is a prefix. On a fixed surface we can order sites by the minimum water level that reaches them from one source. Sites sharing a threshold must enter together. Suppose every site uses the same true and reference loss increments, with a common scale a. Write h(t) for the number wet at t and E(t) for the cumulative true loss minus a times the cumulative reference loss, starting at zero.

At a return k, time j ≤ k is the most recent reset of at least one site exactly when

    h(j) > max(0, h(j+1), …, h(k)).

If this holds, site h(j) witnesses the reset. Otherwise every site reached at j has been reached again, or no site was reached. Maintain these times on a stack of strictly decreasing wet counts. On a positive count, pop every count at most the new one, then append the new count and time. A zero count changes nothing.

For each active j the error is |E(k)−E(j)|. Each stack entry stores the minimum and maximum E among itself and all entries below, with their times and a witnessing site. After each update the two extremes at the top suffice to compute the maximum for that return. Keep the largest across returns. Each time enters at most once and leaves at most once. For a given scale, this takes linear arithmetic work in the number of ticks after wet counts are available. Stack space never exceeds the number of distinct positive counts. Memory used by input arrays is separate.

## A checkable interval for the optimum

The worst error is a maximum of affine functions of a, since the set of permitted intervals is fixed. The [implementation](reachable_clock.py) reports one active line at a positive maximum. Its slope is minus the reference increment sum on that interval when the signed residual is positive and plus that sum otherwise. Even at ties, this one line is a global lower bound touching the objective.

Start with scales from zero through the sum of all true increments divided by the smallest positive reference increment. Beyond that point each nonconstant absolute loss is nondecreasing. If all reference increments vanish, every scale is equivalent. At a midpoint, a positive slope rules out all larger scales as improvements. A negative slope rules out all smaller ones. A zero slope at the maximum certifies optimality. Retain the best evaluated value as an upper bound. Minimize the active line over the remaining interval for a lower bound, keeping the largest such lower bound so far and zero.

After p cuts, the gap between these bounds is at most the sum of reference increments times the original scale interval length divided by 2ᵖ. This follows because the last midpoint is an endpoint of the retained interval and its supporting line has slope magnitude no greater than that sum. The method can stop earlier when a flat line certifies the optimum. Its scale need not be the first minimizing scale on a plateau.

## Controls and limits

Run `python spill/test_reachable_clock.py`. An independent implementation follows each site and intersects the signed affine losses in pairs. It checks all 5,652 schedules of lengths one through three with two sites, wet counts 0–2 including the initial tick and binary true and reference increments. The scan matched direct replay at four scales. Positive witnesses and their slopes matched. Every nine-cut bracket contained the independent optimum and met its width bound. Further controls exercise the table above and fractional increments. Another 140 generated rational cases cover lengths 4 through 10 at seed 781034.

The fit assumes known wet counts independent of the clock. A moving barrier may change site order. Two arbitrary wet sets with the same count need not cover the same sites. In that case the count alone cannot specify which past wettings to discard. A shared stack of error extremes also fails to describe sites with different drying rates. Use the unrestricted guarantee when future wettings are unknown. This comparison concerns state error under an imposed event history and says nothing about visibility or rendering cost.

## When changing the geometry changes the order

Suppose two sites have reachability thresholds (1,2) and (2,1) across two configurations. Visit the first configuration at time 0 and the second at time 1, both at level 1. The global wet count stays at one. Treating it as a single fixed prefix would report zero log error. In fact the first site dries. With true loss 1 and reference increment 0 the error there is 1.

For a finite set of known configurations, give each site a vector of its thresholds. Assume thresholds are positive and finite and every source level is allowed in every configuration. Merge duplicate vectors for the purpose of computing the maximum over sites with shared rates. A fixed site ordering makes wet sets prefixes in every configuration exactly when the vectors form a chain under coordinatewise comparison. Sufficiency follows by testing a single coordinate. For necessity, if an earlier site has a higher threshold in any configuration, a level equal to the later site's threshold wets the later one and skips the earlier one.

We can run a separate stack for each chain and take the maximum. By [Dilworth's decomposition theorem](https://mathweb.ucsd.edu/~asuk/dilworth.pdf), the minimum number of such groups equals the largest number of mutually incomparable vectors. This is a limit on this specific representation. It says nothing about the size of an unrestricted memory or a restricted set of water histories.

For a small table connect a left copy of each distinct vector to a right copy of each strictly larger vector. A matching with m edges makes n−m chains on n vectors because no vertex has two successors or two predecessors and strict order forbids cycles. Conversely, linking consecutive members of a partition into c chains gives n−c matched edges. The [test](test_chains.py) checks a maximum matching against an independent search over incomparable subsets. It verifies three sites with two configurations and thresholds 1 through 3, including ties. Across all 165 unordered threshold tables and 64 three-level histories per table, alternating configurations, the maximum over stacks agreed with per-site replay at the fixed test scale. Run `python spill/test_chains.py` for these 10,560 comparisons and the exchange example. The test builds an explicit comparison graph. That preprocessing can be quadratic in the number of distinct vectors and is separate from the linear scan.
