# Two individually plausible brightness rankings can contradict each other

At two registered points A and B, suppose the seven nominal DTU lighting patterns give exactly the same [local brightness order](DTUOrder.md). Even if that order is feasible, a single strictly increasing camera response may be unable to explain the comparisons between points.

## A four-pattern check

Take the following invented brightness ranks from 1 to 14, with higher values brighter.

| Pattern | Point A | Point B |
|---|---:|---:|
| 1 | 2 | 1 |
| 2 | 3 | 4 |
| 3 | 6 | 5 |
| 7 | 7 | 8 |
| 6 | 10 | 9 |
| 5 | 12 | 11 |
| 4 | 14 | 13 |

At either point, band contributions of 1, 1, 1, 1 and 4 produce the seven successive linear values 2 through 8 in the order shown. A separate increasing curve per point can send those values to either column.

A common increasing curve preserves which point is brighter under each pattern. A is brighter under 1 and 6. B is brighter under 2 and 7. Yet in linear units the [switch patterns](DTUOffset.md) give P1 + P6 = P2 + P7 at each point, including a constant background. The left sum must be larger at A and the right sum larger at B. This is impossible. We add linear values only. Adding the displayed ranks would have no physical justification.

## Constructed controls

For each of 14 feasible local orders we kept the two readings of each pattern adjacent. We varied the three remaining comparisons freely and repeated the test with A and B exchanged. All 224 orders passed separately and failed together. This count covers only the [specified family](DTUSharedPlan.md). The contradiction was built into each case.

For 28 positive controls, multiply the integer band contributions by ten and add one unit to each band at just one point. The five bands together add at most five units. The original gap between successive patterns is at least ten. This makes all 14 values distinct while preserving the pattern blocks. Mapping the sorted values to the requested ranks and interpolating gives a shared increasing curve. All 28 controls passed.

Run `python -B motion/test_dtu_shared.py`. The [construction](dtu_shared.py) checks the separate and shared maps. The [verification](test_dtu_shared.py) reconstructs band totals from the responses and adds the four signed comparison rows. The coefficients cancel exactly, contradicting strict positivity. No measured image or estimate of camera performance enters this test.
