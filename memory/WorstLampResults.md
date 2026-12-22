# A fixed lamp did not reverse the order advantage on this arc

On the 121 two-second collisions at a 90° bend, the smallest neural gain was 22.413 millionths of squared response error near −2.994°. The arc average was 43.419 millionths. Both analytic and neural predictions passed the [primary test](WorstLampPlan.md). The gain stayed positive across the arc in all 24 comparisons.

The gain subtracts the ordered forecast's mean squared error from the frost-only forecast's error. Each lamp angle applies to all histories and sites within the group. Minimum and mean are in millionths. The angle is a rounded numerical witness.

| Seconds | Material | Bend ° | Nights | Minimum | Angle ° | Mean | Decision |
|---|---|---:|---:|---:|---:|---:|---|
| 2 | reference | 90 | 121 | 22.576 | -2.980 | 43.458 | positive |
| 2 | reference | 90 | 391 | 48.727 | -3.103 | 110.659 | positive |
| 2 | reference | 90 | 512 | 42.547 | -3.091 | 94.778 | positive |
| 2 | reference | 0 | 121 | 0.838 | 0.553 | 54.725 | positive |
| 2 | reference | 0 | 391 | 1.194 | 0.304 | 137.834 | positive |
| 2 | reference | 0 | 512 | 1.110 | 0.331 | 118.193 | positive |
| 2 | neural | 90 | 121 | 22.413 | -2.994 | 43.419 | positive |
| 2 | neural | 90 | 391 | 48.545 | -3.070 | 110.415 | positive |
| 2 | neural | 90 | 512 | 42.369 | -3.062 | 94.582 | positive |
| 2 | neural | 0 | 121 | 0.826 | 0.533 | 54.633 | positive |
| 2 | neural | 0 | 391 | 1.172 | 0.289 | 137.524 | positive |
| 2 | neural | 0 | 512 | 1.090 | 0.316 | 117.935 | positive |
| 10 | reference | 90 | 121 | 27.526 | -2.889 | 53.816 | positive |
| 10 | reference | 90 | 391 | 47.846 | -3.083 | 108.751 | positive |
| 10 | reference | 90 | 512 | 43.044 | -3.058 | 95.768 | positive |
| 10 | reference | 0 | 121 | 0.943 | 0.504 | 67.837 | positive |
| 10 | reference | 0 | 391 | 1.165 | 0.301 | 135.465 | positive |
| 10 | reference | 0 | 512 | 1.113 | 0.329 | 119.483 | positive |
| 10 | neural | 90 | 121 | 27.361 | -2.896 | 53.794 | positive |
| 10 | neural | 90 | 391 | 47.667 | -3.049 | 108.509 | positive |
| 10 | neural | 90 | 512 | 42.868 | -3.030 | 95.578 | positive |
| 10 | neural | 0 | 121 | 0.930 | 0.488 | 67.765 | positive |
| 10 | neural | 0 | 391 | 1.142 | 0.286 | 135.159 | positive |
| 10 | neural | 0 | 512 | 1.093 | 0.314 | 119.232 | positive |

The [continuous search](lamp_events.py) splits the arc at clamping events and tests interval boundaries and stationary minima. The [scorer](worst_lamp.py) checks the unrounded witness and five fixed angles directly and matches [earlier means](arc.txt). See the [scores](worst_lamp.txt).

These are floating-point results on synthetic training pairs. The 121 collisions and 391 remaining nights comprise the same 512 pairs. The lamp moves in one plane on two fixed shapes. The test omits occlusion, specular reflection and camera processing. It does not establish a gain on every night or under arbitrary illumination.
