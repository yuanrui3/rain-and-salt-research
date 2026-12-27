# A second wash strength crosses a byte boundary

At cap 255, a history of clipped unit gains and losses with optional floor halving admits 12,637,986 distinct functions of starting depth. Also allowing floor division by three raises this to **19,626,708**. A fixed record capable of answering every possible initial byte now needs 25 bits. Three bytes fall short. This is a count of discrete response functions, without a claim about real water or runtime costs.

## Which staircases can occur?

Use the [jump representation](WashTransfer.md). Constants and unit-stride ramps are reachable by clipping and shifts. If the final function has at least two jumps, no intermediate function can have fewer, since subsequent maps cannot introduce distinctions between equal states. Every division by q keeps every qth surviving jump, possibly shifting the first. Clipping removes only a prefix or suffix. The final stride p therefore equals the product of the divisors used.

Let w ≥ 2 be the final jump count and p > 1. Let d be the smallest allowed factor of p among 2 and 3. The exact extra condition beyond the ordinary staircase bounds is

    (w−1)p + d ≤ N.

Indeed, if q is the first division, its output range has span at most floor(N/q). Across that range the remaining function must make w jumps spaced p/q apart. This needs span at least 1 + (w−1)p/q. Multiplying by q establishes the bound because q ≥ d.

Conversely, for any allowed first jump t, make a zero-floor unit ramp of width 1 + (w−1)p starting at t using the [clipping construction](WashWidth.md). Add d−1 then floor divide by d. This implements ceiling division without clipping by the displayed bound. Continue with the remaining factors. Before a later division by q the upper level is 1 + (w−1)r for the remaining product r ≤ p/2. Adding q−1 still fits since (w−1)(p−r) ≥ 1 and q−d ≤ 1. Successive ceiling divisions equal ceiling division by the product. The first jump remains at t, subsequent jumps are p apart and the top is w. A final shift sets any permitted output floor.

## Counting and checks

Each valid pair (p,w) contributes (N−(w−1)p)(N+1−w) choices of first jump and floor. Add N+1 constants and N² one-jump records separately. Ranking the finite list suffices for the width bound. No shared lookup table is charged to a single record.

The [enumeration](mixed_wash.py) compares full sets with direct function closure for caps 1–16 and four divisor choices. All 64 sets agreed. A second sum by first jump agreed at the larger caps. See the [plan](MixedWashPlan.md) and [counts](mixed-wash.txt), where 23 denotes the pair of divisors 2 and 3. These counts permit arbitrary lengths and wash orders. A [shared wash sequence](SharedWash.md) or known initial state can require less storage.
