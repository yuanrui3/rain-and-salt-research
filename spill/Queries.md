# Which return times must a save support?

An exact fast-forward to one agreed time can be much simpler than replaying an event at any time chosen after saving. The distinction matters when a game records a storm and later lets the player try a different action during that storm.

## One question recovers one prefix

Take n ticks and a positive integer k ≤ n. Start the [upstream pond](Storage.md) full and the receiving pond empty. In exactly k ticks, one unit enters upstream and immediately spills downstream. The other ticks have zero inflow. There are no upstream removals. All histories have the same total rain and the same five-number upstream summary, even if that summary is evaluated at other initial levels.

Let the receiving pond hold k units. After tick j, including any transfer at that tick, let a player empty the receiving pond once. Allow j from 0 through n. Write P(j) for the number of rainy ticks through j. The final downstream volume is

    Y(j) = k − P(j).

The difference from the no-action endpoint is −P(j). This is a rank query on the rainfall bit vector, an established problem in [succinct data structures](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ISAAC.2018.54). Here the reduction identifies the information an action can make relevant. It does not introduce a new data structure.

## A limit on remembering the storm

Consider a deterministic save with no access to earlier inputs at query time, with n and k known. Require absolute error strictly below half a unit for every history and every single choice of j. Rounding the answer recovers P(j). For any distinct histories the first differing tick supplies a query whose answers differ by one. Their saves therefore have to differ. A fixed-length encoding needs at least

    ceil(log₂ binomial(n,k)) bits.

Enumerating histories achieves that count in principle, with no efficiency guarantee. At n = 24 and k = 12 it is 22 bits. If j is known before compression, only P(j) matters. Its range is every integer from max(0, k−n+j) to min(j,k). For the same storm length and j = 12 there are 13 choices, requiring four bits. If the original weather stream can be regenerated from a seed, the seed and generator are side information and this storage comparison changes.

## Allowing a controlled error

For integer stride d ≥ 1 store the times of the dth, 2dth, 3dth and subsequent complete groups of d arrivals. At query j, let m be the number of stored times at or before j. Then

    md ≤ P(j) ≤ min(k, md+d−1).

The midpoint of this interval gives worst absolute error at most (d−1)/2. The same bound holds for Y. This is a real-valued estimate. It need not be a physically realizable integer volume. At the half-unit boundary two adjacent counts can share an estimate, so the strict inequality in the bit argument matters. This simple scheme need not save space compared with an n-bit mask.

The tests use all binary histories through length eight, each possible emptying time and strides through k+1. They compare explicit transfers with the prefix formula. There is no travel delay, background loss, partial drain, changing capacity or new weather after the recorded interval. Exact replay of an arbitrary physical system does not follow from this construction.

## Reproduce

Run `python -B spill/test_queries.py` for the [enumeration and controls](test_queries.py). The [fixed-time example](Storage.md) shows why ending at the correct upstream level can miss a downstream consequence even when action time is known.
