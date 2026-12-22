# Can one frost pair reproduce a midpoint?

**At least one collision ruled out an exact midpoint.** In the two-second replay, 121 of 121 nights with identical arrival bytes had a midpoint outside the response set of the analytic material.

| Replay | Collisions | Identical endpoint pairs | Both static | Reversed | Unattainable |
|---|---:|---:|---:|---:|---:|
| 2 s | 121 | 0 | 0 | 0 | 121 |
| 10 s | 121 | 0 | 0 | 0 | 121 |

Each collision gives the same input to a predictor under two weather orders. The predictor chooses one parked frost level and one idling frost level for both histories. We ask how well that single pair could reproduce the two defrost responses, even with the targets available when choosing the pair.

For **mean distance**, choosing either target attains half the separation. For **worst-case distance**, attaining that same value requires the exact midpoint. The [five-site argument](ChordPlan.md) classifies when the midpoint is attainable using the joint frost and roughness response. The columns are exclusive, with identical pairs counted first.

The [archive](chord.txt) records the distinct heights on each surface. The [scorer](chord_score.py) checks the material formula at every endpoint, enumerates cancelling atoms and reverses the labels. A separate reader checks endpoint multisets directly. Both replays use the same 512 synthetic training nights.

A strict gap can be arbitrarily small. This calculation does not measure its size or establish visibility, and the analytic proof does not cover a learned material.
