# Clamping reduced the average gain on the bent patch

The [primary test](ArcPlan.md) passed for both materials. For neural predictions on the 121 two-second collisions, the advantage of keeping the weather-order bit fell from 56.838 to 43.419 millionths of squared response error when we clamped the cosine at each endpoint on the 90° bend. The gain stayed positive on average. Individual lamp angles may behave differently.

A directional lamp sweeps from one horizon to the other. The linear control permits negative contributions. Clamping sets them to zero before subtracting the parked response from the idling response. In the linear control the half-circle average of a squared projection is invariant to rotations in the sweep plane. Clamping breaks that symmetry.

All loss and gain columns are in millionths. Uniform and ordered are clamped losses. Gain equals uniform minus ordered, and change equals clamped gain minus linear gain. The 391 other nights and 121 collisions form the 512 synthetic training pairs.

| Seconds | Prediction | Bend ° | Nights | Uniform | Ordered | Gain | Linear gain | Change |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | reference | 90 | 121 | 73.294 | 29.836 | 43.458 | 56.935 | -13.477 |
| 2 | reference | 90 | 391 | 135.089 | 24.429 | 110.659 | 142.120 | -31.461 |
| 2 | reference | 90 | 512 | 120.485 | 25.707 | 94.778 | 121.989 | -27.211 |
| 2 | reference | 0 | 121 | 91.636 | 36.911 | 54.725 | 56.935 | -2.210 |
| 2 | reference | 0 | 391 | 168.582 | 30.747 | 137.834 | 142.120 | -4.286 |
| 2 | reference | 0 | 512 | 150.397 | 32.204 | 118.193 | 121.989 | -3.795 |
| 2 | neural | 90 | 121 | 73.161 | 29.742 | 43.419 | 56.838 | -13.419 |
| 2 | neural | 90 | 391 | 135.006 | 24.592 | 110.415 | 141.787 | -31.372 |
| 2 | neural | 90 | 512 | 120.391 | 25.809 | 94.582 | 121.711 | -27.129 |
| 2 | neural | 0 | 121 | 91.380 | 36.746 | 54.633 | 56.838 | -2.204 |
| 2 | neural | 0 | 391 | 168.457 | 30.933 | 137.524 | 141.787 | -4.263 |
| 2 | neural | 0 | 512 | 150.241 | 32.307 | 117.935 | 121.711 | -3.776 |
| 10 | reference | 90 | 121 | 86.196 | 32.381 | 53.816 | 70.445 | -16.629 |
| 10 | reference | 90 | 391 | 134.005 | 25.253 | 108.751 | 139.646 | -30.895 |
| 10 | reference | 90 | 512 | 122.706 | 26.938 | 95.768 | 123.292 | -27.523 |
| 10 | reference | 0 | 121 | 107.974 | 40.136 | 67.837 | 70.445 | -2.607 |
| 10 | reference | 0 | 391 | 167.228 | 31.763 | 135.465 | 139.646 | -4.181 |
| 10 | reference | 0 | 512 | 153.224 | 33.741 | 119.483 | 123.292 | -3.809 |
| 10 | neural | 90 | 121 | 86.111 | 32.317 | 53.794 | 70.368 | -16.575 |
| 10 | neural | 90 | 391 | 133.915 | 25.406 | 108.509 | 139.316 | -30.808 |
| 10 | neural | 90 | 512 | 122.617 | 27.039 | 95.578 | 123.022 | -27.444 |
| 10 | neural | 0 | 121 | 107.775 | 40.010 | 67.765 | 70.368 | -2.603 |
| 10 | neural | 0 | 391 | 167.093 | 31.934 | 135.159 | 139.316 | -4.158 |
| 10 | neural | 0 | 512 | 153.074 | 33.843 | 119.232 | 123.022 | -3.790 |

The [scorer](arc_score.py) integrates each signed response error after splitting at cosine zeros and checks selected cases by direct quadrature. See the [unscaled scores](arc.txt). Analytic targets and the same fitted states are used throughout. The calculation omits occlusion, geometric visibility, specular reflection and camera processing. It cannot establish a perceptible image improvement.
