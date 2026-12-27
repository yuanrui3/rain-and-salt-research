# The two lighting scores disagree at every azimuth

Keep 95% of the light directly overhead and rotate the remaining 5% around the pond at a fixed tilt. With continuous frost and the [selected storm weights](MassTolerance.md), the higher interaction weight increases drift when both lights shine together. It decreases drift when averaging separate scores. **The disagreement holds for the full turn.** The [original four compass directions](TransferSky.md) alone could not establish that. The disagreement also survives [spreading the tilted light](SkyDisk.md) over any shared distribution of azimuths.

All three controls gave an increase for both scores throughout the turn. These controls used uniform weights with continuous frost, uniform weights with byte frost and the transferred weights with byte frost. All results use the same 164 synthetic storm pairs and 16 registered sites.

## How to check between samples

The tilted lamp has direction (3 cos φ, 3 sin φ, 4)/5. Every stored normal satisfies z > 0 and 16z² > 9(x² + y²). Even the most unfavorable azimuth leaves a positive dot product. Thus the diffuse response stays linear in direction.

Let M be the difference between the higher and lower weights' averages of ddᵀ, with d the four-cell normal contrast. Write v for the vertical lamp, w for the tilted lamp and m = 0.95v + 0.05w. The simultaneous difference in mean squared drift is mᵀMm. The separate difference is 0.95vᵀMv + 0.05wᵀMw. The first contains a cross term between lights. We use strict signs throughout.

On one quadrant substitute (cos φ, sin φ) = (1 − u², 2u)/(1 + u²) for u between zero and one. Rotate this arc by quarter turns to cover the circle. Each difference multiplied by the positive factor (1 + u²)² is a polynomial of degree at most four. Its Bernstein basis functions are nonnegative and sum to one, so coefficients of one strict sign establish that sign on the entire arc. Mixed coefficients require a finer check. We bisected those arcs and kept the two children in place of their parent.

## Exact check and numerical control

Each row counts final intervals with a positive, negative or unresolved sign, followed by maximum subdivision depth. Two quadrants needed one split each for the separate score in the transferred continuous case. Interval counts do not measure azimuthal probability.

```
byte uniform simultaneous 4 0 0 0
byte uniform separate 4 0 0 0
byte transfer simultaneous 4 0 0 0
byte transfer separate 4 0 0 0
continuous uniform simultaneous 4 0 0 0
continuous uniform separate 4 0 0 0
continuous transfer simultaneous 4 0 0 0
continuous transfer separate 0 6 0 1
```

The [calculation](sky_circle.py) used exact ratios of the stored binary64 components. An [independent check](test_sky_circle.py) reconstructed every matrix from squared sums of components and projected the four cells directly at 360 azimuths per case. The samples agreed with the certificates. In a constructed control x² + y² − 4xy was positive at all four compass points and negative halfway between east and north. An exact tangent correctly remained unresolved by the strict test.

Run `python -B penalties/test_sky_circle.py`. This [retrospective check](SkyCirclePlan.md) concerns one tilt and one light mixture after a selected change in scoring weights. It gives no threshold for human vision and no prediction for shadows, specular reflection or measured skies.
