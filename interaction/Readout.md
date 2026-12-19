# What if the balance drifts between specimens?

A [two-stage weighing](Carryover.md) can separate carried water from subsequent net accumulation. With four specimens weighed in sequence, a common drift can enter the weather-by-action contrast even if every specimen stays unchanged. We asked when two safeguards can coexist. Each specimen should have the same mean read time, and the signed contrast should cancel an unknown common quadratic drift including its constant and linear terms.

Use A and B for retained and drained specimens after the first weather history. Use C and D for the corresponding specimens after the second. Average readings within each label, and compute A − B − C + D separately after melt and after recooling. Their difference, cold minus melt, is the interaction in net addition. This requires a consistent tare for each specimen between stages.

## How many passes?

Each pass reads every specimen once with uniform time spacing. Under the [fixed design](Balance.md), no ordering through three passes satisfied both requirements. Several schedules cancelled the drift alone.

| Passes | Orders | Same mean time | Drift cancelled | Both |
|---:|---:|---:|---:|---:|
| 1 | 24 | 0 | 0 | 0 |
| 2 | 576 | 24 | 32 | 0 |
| 3 | 13,824 | 0 | 128 | 0 |

With n passes, equal mean times require each label's integer indices to sum to n(4n−1)/2. Odd n cannot work. With two passes each label's positions must sum to seven, forcing the second pass to reverse the first. The four possible sums of squared times for these pairs are 49, 37, 29 and 25. Exact quadratic cancellation would assign half the total, 70, to the positive labels. No two reach it. The closest totals are 66 and 74. Dividing the signed difference by two readings per label leaves a minimum absolute quadratic coefficient of four.

**Four passes suffice** under these restrictions. Read ABCD, BADC, CDAB, DCBA. Each label has mean index 7.5. The signs within the first pass are + − − +, with zero sum and zero first moment. The second and third passes reverse the signs and the last repeats the first. Their quadratic contributions cancel independently of stage. Thus the two stages can have different additive drift coefficients.

## Failure checks

In the [constructed example](balance.txt) the melt contrast was +1, the cold contrast −1 and the net interaction −2. A unit error in the first cold reading biased the net result by +¼. A doubled cold-stage gain biased it by −1. If only A gained one unit per time index during the cold readout, the net estimate became +5.5, reversing the sign. A longer readout can defeat the purpose when the wet specimen itself changes. Verify mass stability over the whole window with independent controls or use simultaneous observations.

Run `python interaction/balance.py`. The program compares signed time moments with direct weighing for each polynomial basis term at each stage. A second count selects the positive time slots within each pass and accounts for label multiplicity. All calculations are exact. This tests an instrument design on invented masses. It does not establish that drift follows a quadratic, that a four-pass weighing is feasible during melting, or that the groups have independent replication.
