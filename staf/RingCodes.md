# When a rounded panel loses the order of two weather events

At 1% relative error, the simultaneous four-lamp panel could distinguish the two orders on the original synthetic instance before rounding. With an uncertain gain and eight-bit readings, **every one of the 36 opposing candidate pairs could produce identical codes**. Even at twelve bits, six pairs could still agree.

## Which assumptions mattered?

Each cell counts matching candidate pairs out of 36. Fewer means fewer ambiguities. Each pair has its own possible witness. The 36 witnesses need not use the same codes.

| Lamps | Gain per history | Unrounded | 8 bits | 10 bits | 12 bits |
|---|---|---:|---:|---:|---:|
| Four | 0.95 to 1.05 | 0 | 36 | 12 | 6 |
| Four plus vertical | 0.95 to 1.05 | 0 | 14 | 6 | 0 |
| Four | Exactly one | 0 | 0 | 0 | 0 |
| Four plus vertical | Exactly one | 0 | 0 | 0 | 0 |

The vertical reading eliminated the remaining ambiguities at twelve bits. Fixing both gains at one eliminated all of them even at eight bits. Rounding grids differ across bit depths, so these observations give no general monotonicity guarantee.

The [plan](RingCodesPlan.md) fixes 16 registered UV sites on training instance 0 and the [two sets of six candidates](ring_order.py). Each candidate selects one of three update schedules and either reference or neural material. All readings for one candidate share a gain. The subsequent 1% errors can vary independently across readings. This is a worst-case synthetic instrument test. It estimates neither camera performance nor the probability of confusing two histories.

## How to check all gains without a grid

For M = 2ᵇ − 1 the linear instrument assigns code c to readings from (c − ½)/M inclusive to (c + ½)/M exclusive. Every allowed signal stays inside the unsaturated range. At a given gain g, brightness x can yield any reading from 0.99gx to 1.01gx inclusive.

1. Begin with both gains at their lower bounds. For each coordinate take the larger of the two codes at the lowest allowed readings.
2. Every feasible solution above the current gains must attain at least those codes, since each minimum code increases or stays fixed with gain. Raise each gain just enough for its highest allowed readings to reach all the required lower cell edges. If a gain would exceed its bound, the pair is impossible.
3. Recompute. If neither gain moves, both histories can attain every chosen code. Otherwise the next round must finish or at least one target code must increase. There are finitely many code increases.

This preserves every possible solution at each step. The [implementation](ring_codes.py) uses exact rational comparisons on the binary64 signals. It verifies the actual pre-rounding values, compares small cases with exhaustive code enumeration and checks a false match at a deliberately closed upper edge. For unrounded signals it also checks the unrestricted gain-ratio decision against the earlier threshold formula.

The [witness table](ring-codes.txt) lists the first match in panel enumeration order and both gains as fractions. For any such row the larger minimum code at each coordinate gives a matching code vector. The four-lamp twelve-bit example uses four-step reference AB and one-step neural BA. These comparisons concern weather order with nuisance parameters free to differ across histories.

A [second solver](audit_ring_codes.py) starts at the highest permitted gains and lowers their upper bounds whenever a target code would otherwise be exceeded. It tracks whether each upper bound is attainable, since the upper edge of a rounding cell is excluded. Both searches agree on all 432 rounded panel decisions. The descending search also agrees with enumeration on 300 small cases. These checks share panel inputs.

[Reference patches](RingReference.md) test how much ambiguity remains when a known brightness is observed alongside the material.
