# A saved state and a weather block have different storage limits

On the grid with 12 fractional bits, **971 classes suffice to resume one cell** if only the displayed byte matters. A fixed index needs ten bits for that class. The [packed implementation](QuietCodec.md) includes the table cost. But a common block of 17 binary weather updates needs **all 17 bits** if it must work for any start and preserve every subsequent byte. Even allowing different hidden states barely reduces the number of block maps, from [131,072](QuietContinue.md) to 131,070.

## What can a later update reveal?

Group states by the midpoint decision they display now. At each refinement, keep two states together only if they agreed previously and their successors under both goals also agreed in the previous partition. By induction this tests all continuations through one additional step. Once a refinement changes nothing, the partition is closed under both goals and no longer continuation can separate its members. The 12-bit grid stabilizes after 18 steps. That is a worst case over starting states and possible goals, without a probability assigned to any continuation.

Each possible continuation has a monotone midpoint decision in the starting state. The resulting classes are therefore contiguous. To encode an observable block map, record its first class and each initial value where the final class changes. Consecutive inputs move at most one state apart, so no intervening classes can be skipped. Two different descriptors differ on at least one input and some allowed continuation.

## Full enumeration

For every 17-update word we also checked a joint requirement that retains the [historical split count](QuietCuts.md) for every starting pair. At 12 fractional bits only 9,427 joint classes are needed for the terminal byte and historical counts. Allow eight further steps and the 109,093 joint classes already require 17 fixed bits. Including every continuation separates all 131,072 histories. The three-bit grid has a different response and yields much smaller counts.

Columns give fractional bits, horizon, stabilization horizon, state classes, observable maps, joint classes, map bits and joint bits. Horizons past stabilization repeat that row.

```
3 0 2 2 5 149 3 8
3 1 2 4 10 224 4 8
3 2 2 5 11 225 4 8
12 0 18 2 774 9427 10 14
12 1 18 4 2174 17367 12 15
12 2 18 8 4205 26130 13 15
12 4 18 24 12574 48931 14 16
12 8 18 147 66816 109093 17 17
12 18 18 971 131070 131072 17 17
```

These index lengths exclude dictionaries and transition tables. The observation is a single frost byte in a synthetic interval. No conclusion follows for arbitrary physical states, continuous weather or rendered images.

Run `python -B inheritance/test_quiet_future.py`. The [planned checks](QuietFuturePlan.md) reconstruct class boundaries backward, replay distinguishing continuations for the last new boundaries, test both ends of every constant interval and count the resulting run lengths with independently reconstructed histories.
