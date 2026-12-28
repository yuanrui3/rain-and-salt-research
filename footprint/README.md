# The same footprint can survive two orders with different thickness

[Design](Plan.md) · [Code](replay.py) · [Report](results.txt)

A synthetic stamp adds 0.5 mm of film inside an ellipse. A wash halves the film on the left side of a fixed plane. At eight seconds both event orders have exactly the same positive support. **A comparison of coverage alone misses the entire difference.** Where the events overlap, stamping after the wash leaves 0.25 mm more film. The effect is zero everywhere else. This is a constructed test of a measurement pipeline, with no estimated natural parameters.

## Comparing the same anchor across histories

All 64 replays agreed with an independent spatial formula at 221 positions. They cover two orders, with and without the stamp, four end times and one, two, four or eight equal partitions of the skip. The reference uses a separate integer ellipse test and a closed expression for the remaining film.

| Time | Points with different thickness | Shared positive film | Different support | Both clear | Mean absolute roughness contrast | Mean normal vector distance |
|---|---:|---:|---:|---:|---:|---:|
| 8 s | 41 | 149 | 0 | 72 | 0.031143 | 0.003869 |
| 10 s | 41 | 110 | 0 | 111 | 0.040203 | 0.005508 |
| 14 s | 0 | 0 | 0 | 221 | unavailable | unavailable |
| 16 s | 0 | 0 | 0 | 221 | unavailable | unavailable |

The signed difference is wash first minus stamp first. Its mean across the plane at eight and ten seconds is 41 × 0.25 / 221 = 0.046380 mm. Both [frozen neural material](../materials/README.md) channels use the same coordinates and surface phase across histories. We average their contrasts over shared positive film only. That set shrinks between eight and ten seconds, so the larger means cannot establish an increase in contrast at a given location. Full removal at fourteen seconds precedes record eviction at sixteen. [Intermediate observations](Boundary.md) reveal a change in support between those samples. There is no shared-film material score at either time.

## Deliberate faults

Across 442 branch endpoints, assigning both branches the same order caused 41 raw errors. Shifting the stamp by one centimetre caused 36, including eight where the reference was clear. At release, retaining the ten-second states caused 220 stale values. The reference mask suppressed all 220 material leaks. With predicted support instead, all 220 produced a non-base output. These counts test specific faults and provide no estimate of how often they occur.

The flat plane is unobstructed by construction. This example evaluates the state that reaches a shader and cannot establish image quality or the accuracy of a learned update. No engine trace, weather data, held-out group, motion capture or measured contact is included. Run `python -B footprint/replay.py` from the package root using NumPy and assertions.
