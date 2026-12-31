# Turning the second detector in 22.5° steps

The [aligned and half-turn comparison](Roll.md) used the same distribution of angular weights for two views. We asked which additional rotations admit a concrete fit to the same 700 nm pair at 5%. A fit here needs just one shared angular offset or a mixture with diffuse reflection. No detector response has been measured by this check.

Keep the [original geometry and data](../receiver/Results.md). Use the centre and sixteen equally spaced rays at 99% of the angular radius. Increasing roll maps ray i in view A to i + j modulo 16 in B, with j the number of positive 22.5° steps. At 90° the positive local zenith axis rotates to the positive azimuth axis. The centre stays fixed.

[The scan](ring_roll.py) uses the original 2,049 squared-width endpoints. Each number below is a lower bound on the largest attainable ratio at a 2.05° half-angle, rounded downward. We used exact bounds before rounding, requiring the witness to exceed 19/21 times the measured ratio. A dash means these witnesses did not establish a fit. Other offsets or intervening widths might succeed. For the independent exclusion test at 180° see [the full-cell calculation](Roll.md).

| Roll | Lower bound | Specimens with a fit |
|---|---:|---|
| 0° | 1.047936 | S1,S2,S3 |
| 22.5° | 1.052987 | S1,S2,S3 |
| 45° | 1.055128 | S1,S2,S3 |
| 67.5° | 1.051770 | S1,S2,S3 |
| 90° | 1.046726 | S2,S3 |
| 112.5° | 1.037626 | S3 |
| 135° | 1.023991 | - |
| 157.5° | 1.010283 | - |
| 180° | 1.000000 | - |
| 202.5° | 1.000000 | - |
| 225° | 1.000000 | - |
| 247.5° | 1.000454 | - |
| 270° | 1.011292 | - |
| 292.5° | 1.022255 | - |
| 315° | 1.032638 | S3 |
| 337.5° | 1.041614 | S2,S3 |

All three specimens admit fits at four sampled rolls. Neither the 0° nor the 1.025° radius produced a witness for any specimen. The original aligned and half-turn witnesses agree exactly and the free-weight witness is at least as large at every roll. Independent Cartesian rotation and floating-point evaluation agree within 10⁻⁹. These samples establish no continuous range of allowed orientations.
