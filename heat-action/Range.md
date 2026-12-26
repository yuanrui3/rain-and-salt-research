# One table for a range of possible pulse sizes

This mathematical extension uses **invented grids only**. The [registered comparison](Plan.md) tests one specified pulse. Here the action may add any integer t from 1 through S in units of a grid cell, with 1 ≤ S ≤ M. We compare each option with no pulse. We never pool switches belonging to different positive choices into one history. The table must work before the player chooses t.

Each forecast and observation has a list of switch cell ranks from 0 through M−1. A switch lies strictly inside its cell. Pulsing maps rank j to j−t when j ≥ t and removes the switch otherwise. As in the [single-pulse argument](README.md), the symbol at saturation agrees with its left limit.

We want the fewest boundaries that work **for every placement of the switches within those cells**. In particular, two switches in the same cell can be distinct. If precise locations are known and align perfectly after translation, the actual pair might change only once. A robust impossibility result would not rule out that instance.

## Paired symbols

The condition is at most one change per record in the pair of original and pulsed symbols, separately for each forecast, time and t. The following constraints suffice and are necessary.

1. For each occupied rank r > 0, place a boundary at r. Even a pulse of one cell places the translated switch in cell r−1 next to the original in r. Only r separates them.
2. For successive original changes at i ≤ j for the same forecast and time, reject if j−i ≤ S. A repeated rank already fails without translation. Otherwise t = j−i can translate the later switch into cell i when the gap is at most S.
3. For each remaining pair place at least one boundary in [i+1, j−S]. This separates the original change at i from the closest possible later translated change at j−S. It also separates every smaller translation of j from i.

Under the gap condition, the surviving changes occur in alternating order, with the translated copy immediately before each original. The first translated copy may have dropped out. The first and third constraints cover both kinds of neighboring changes in this order. Solve the resulting intervals and forced singletons by earliest right endpoint, as in the single-pulse construction.

## Separate symbols

Here the original and pulsed histories may change in the same record. Only changes within the same history must be separated. For a successive pair i < j, let d = j−i. Including no pulse, the required intervals are

    [r−d+1, r] for every integer r from j−min(S,i) to j.

Larger pulses remove the earlier change. At the start set L = 0. After that L denotes the last selected boundary. Among intervals in this family still needing a boundary, the first possible right endpoint is

    max(j−min(S,i), L+d), provided L ≤ i.

Indeed, every requirement ending before L was satisfied earlier. A requirement with right endpoint at least L is covered by L unless its left endpoint is greater than L. The displayed expression is the earliest remaining endpoint. Choose the smallest candidate over all families, output it, and repeat. This gives exactly the same greedy boundaries as listing the entire family of translated intervals.

The [streaming version](range_cover.py) keeps two priority queues. For L below max(0,i−S), the candidate is constant. From that point through i it is L+d, so the smallest active d wins among the moving candidates. A sorted list of transition points moves families between the queues. Entries past their valid range can be discarded once at the front. For n switches and K selected boundaries this uses O(n) auxiliary space and O(n log(n+1) + K) comparisons and arithmetic operations under constant-cost grid arithmetic and dictionary access. Every family enters and leaves each queue at most once. Each emitted boundary needs only the two current minima after maintenance.

## Two limits

With M = 2³²−1, S = 10⁹ and two switches at cells 10⁹ and 3×10⁹, the separate condition needs just one split at 2×10⁹. The paired condition additionally forces splits at both occupied ranks. This is a case where listing the billion possible translations would be wasteful.

Move the second switch to 10⁹+1. Now the separate condition requires all boundaries from 1 through 10⁹+1. A compact description of the constraints does not make the explicit answer small. An implementation testing capacity can stop as soon as it proves overflow. The [tests](test_range_cover.py) compare both conditions with exhaustive partitions on small grids and check the streaming implementation independently against a direct family scan.
