# A known reference patch leaves most ambiguities intact

Adding one bright patch to the four-lamp eight-bit panel reduced the number of opposing weather pairs that could agree from 36 to 28. A dim patch removed none. **Even both patches together left all six of the five-lamp ten-bit ambiguities intact.**

| Lamps | Bits | No patch | Dim | Bright | Both | Same gain across hypotheses |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 8 | 36 | 36 | 28 | 28 | 0 |
| 4 | 10 | 12 | 12 | 12 | 12 | 0 |
| 4 | 12 | 6 | 6 | 5 | 5 | 0 |
| 5 | 8 | 14 | 14 | 14 | 14 | 0 |
| 5 | 10 | 6 | 6 | 6 | 6 | 0 |
| 5 | 12 | 0 | 0 | 0 | 0 | 0 |

Counts are out of 36 candidate pairs on the [original synthetic instance](RingCodes.md). Every comparison allows different material sources and weather update schedules. We appended one scalar reading per patch, of linear brightness 1/8 or 4/5 before gain and error. The patch and surface share the same gain within a panel. Each reading can vary independently by up to 1% before rounding. We ask whether *any* common set of readings exists, including the patch codes.

## What the last column requires

Suppose the decoder also receives the exact gain. A matching observation must now have the same gain under either explanation. We searched all gains from 0.95 through 1.05, without patches. None allowed a match. An unknown gain that happens to stay constant while taking the readings of a single panel does not supply this information. Both original hypotheses already had that freedom.

A known patch still has measurement error. For example, before rounding, two gains whose ratio is at most 101/99 in either direction can give an identical patch value. This is true at every positive unsaturated brightness. Adding more such patches cannot exclude those gains under independent bounded errors.

The [check](ring_reference.py) uses both gain searches from the rounding study for the patch cases. For a shared gain it raises the single gain to the first point at which every darker upper reading can reach the current brighter minimum code. Any earlier gain fails at least one coordinate. The calculation checks this rule against exhaustive breakpoints on 441 small cases including an endpoint-only solution. The [output](ring-reference.txt) reports the first matching pair for each nonempty set. The [plan](RingReferencePlan.md) follows the original rounding results. This test does not estimate photographic exposure or real patch precision.

[A full-step certificate](RingMargin.md) compares the equal-gain result across all 16 training instances.
