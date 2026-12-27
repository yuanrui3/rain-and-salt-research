# One extra bit lets the player remove a unit too

At a single marked point inside an ordered sequence of clipped shifts, choose to add one, remove one or do nothing. The record must return every final depth for every starting depth. For cap 255 the exact count is **49,777,020** triples, requiring **26 bits**. The [addition-only record](Marked.md) took 25. Three unrestricted transfers would take 68 bits jointly. This comparison excludes metadata and code.

Adding the cap in unit steps before the marker leaves the baseline and addition at the cap, but subtraction gives one less. Moving the same shifts after the marker makes all three outputs equal to the cap for every input. Addition alone cannot distinguish these histories.

## Counting the two ends of a ramp

Write P and S for the transfers before and after the marker. Both are clipped ramps. For a nonconstant baseline, the rising edges of S overlap the output range of P in a block of width w. Let a and c be the baseline input start and floor. Both range from zero to d=N−w.

At the left edge of the overlap, the two ranges can start together, P can extend farther left (requires a>0), or S can extend farther left (requires c>0). The precise excess length is irrelevant. On the inputs from zero through a the three possibilities produce the following signatures.

| Left extension | Addition has an effect | Subtraction has an effect |
|---|---|---|
| Neither | Throughout | Nowhere |
| P | Only at a | Nowhere |
| S | Throughout | Throughout |

At the right edge reflect depths and exchange addition with subtraction. P can extend there if a<d and S if c<d. Interior inputs strictly between a and a+w respond to both actions. Thus the two choices and baseline identify the full triple. Conversely the signatures identify the choices, since a P extension requires a nonempty plateau outside the rising block.

Each extension consumes at least one level of spare range at the marked boundary. Conversely it suffices to extend the indicated range by one at each selected end. Start the overlap at zero if neither range extends left and at one otherwise. Extend P's output range and S's rising range as selected. Start P's input ramp one before a if it extends left, and at a otherwise. Set the floor of S one below c if S extends left, and at c otherwise. The constraints above ensure the two ramps fit. The [implementation](marked_both.py) constructs them explicitly.

For d≥2 the count at that width is the sum over a,c of

    (1 + [a>0] + [c>0]) (1 + [a<d] + [c<d])

The sum is 9d²+6d−1. At d=1 discard both configurations with two extensions, leaving 12. At d=0 only the identity remains.

## Constant baselines

If P is constant, either action can affect all inputs or none. Both can matter together only at an interior floor. If P varies, S must be flat on its entire output range. A nonconstant S has a single rising interval, so it can approach that flat range from just one side. Addition can affect a suffix or subtraction a prefix. Each proper nonempty suffix has the [one-sided construction](Marked.md), and reflection supplies each prefix.

For N≥2 this gives N+1 unchanged constants, 2N(N+1) choices with one active direction and N−1 with both active. Add these to the ramp counts. The total at caps zero and one is one and five respectively. At cap one no proper active suffix or prefix is possible for a constant baseline.

The [closure test](test_marked_both.py) verified equality of constructed and reachable triples through cap 10, reflection and exact projection back to the addition-only set. The [plan](MarkedBothPlan.md) and [counts](marked-both.txt) cover one marker. Columns give cap, counts for baseline, addition and both directions, then widths for those three and three unrestricted maps. The [dense index](MarkedBothCodec.md) attains the 26-bit width.
