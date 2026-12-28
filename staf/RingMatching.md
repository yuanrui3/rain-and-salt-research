# Shuffling sites and replacing their values have different effects

With a known surface and unit gain, **all 16 training surfaces retained the weather-order distinction even when each lamp lost its site labels separately**. In contrast, replacing the readings at one unknown site could [break the guarantee on four surfaces](RingFault.md).

We kept the same 36 opposing candidate pairs per surface. Each candidate permits an independent 1% error per brightness before rounding to a linear byte. Surface identity, lamp identity and multiplicities are known throughout. These are worst-case comparisons of the inspected synthetic panels.

| What survives | Score | Pairs with score zero out of 576 | Surfaces with minimum score above two |
|---|---|---:|---:|
| A. Site and lamp labels | Incompatible sites | 0 | 12 |
| B. Intact rows but no site labels | Unmatched rows after best assignment | 0 | 12 |
| C. Only one multiset per lamp | Largest unmatched count over the lamps | 0 | 10 |

Both lamp designs give the same table. The fifth lamp increased no score. No single row transposition sufficed to confuse the orders. One common relabeling applied to both hypotheses would preserve all comparisons in A.

## How to check a shuffled observation

In B, connect a row in one history to a row in the other if the allowable code intervals intersect under every lamp. A common observation requires a perfect matching. For each matched pair choose a code in each intersection. Independent reading errors make these choices simultaneous. For C, repeat the matching separately for each lamp. Its score is a bound on how many readings must be lost under at least one lamp. It does not assume that the failing readings came from one site.

In B let d be the number of unmatched rows per side. At least d row replacements in total are necessary, since removing the affected matches would otherwise leave more than the maximum number of compatible pairs. Pair the remaining rows arbitrarily and split the replacements between explanations. Thus the smallest hidden replacement budget per side is d/2 rounded up. For d positive the guaranteed number tolerated is (d−1)/2 rounded down.

The [solver](ring_matching.py) checks the cardinality of every matching against a vertex cover and verifies matched codes against the original linear intervals. Sorting is a second check on perfect matches in C. Both interval endpoints increase weakly with underlying brightness. Any crossing assignment of overlapping intervals can therefore be uncrossed while preserving overlap. See the [plan](RingMatchingPlan.md) and [full results](ring-matching.txt).

How many of these readings must be saved? A [rank selection test](RingRanks.md) asks whether a few values from the sorted lists suffice.
