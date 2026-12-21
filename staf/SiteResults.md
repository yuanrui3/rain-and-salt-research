# Moving the site can defeat a six-lamp guarantee

**The primary uniform guarantee failed.** At the specification origin, six lifted lamp directions span all six quadratic coordinates. Within 1% of the nearest lamp distance there is a site where they do not. This is an existence result about possible observation positions. We do not know the rock's position relative to these balls.

[Plan published before the calculation](https://github.com/yuanrui3/rain-and-salt-research/blob/33ad415dd79fb4708f919a0534cfcc6a25354f2c/staf/SitePlan.md) · [Aggregate output](site.txt) · [Two visits](TwoVisits.md) · [Three visits](ThreeVisits.md)

| Relative radius | Six lamps, two independent states | Passing quartets for three independent states |
|---:|---|---:|
| 0 | Certified | 15/15 |
| 0.01 | Opposite signs | 15/15 |
| 0.05 | Opposite signs | 15/15 |

All 15 four-point sets were affinely independent. At both positive radii, the center and six axis endpoints included opposite signs of the quartic determinant. Continuity forces a zero along a segment inside each ball. The two balls are nested. These outcomes need not correspond to different zeros.

## What failed?

At a zero the six incident rays lie on some homogeneous quadratic cone, possibly degenerate. The six lamp rows alone no longer certify identification for all independent pairs. A particular pair can still supply the missing constraint through the cross product of its two normals. We have neither shown ambiguity for a measured pair nor estimated how often degeneracy occurs. The earlier [ordinary span check](Geometry.md) concerns a different rank.

For each quartet, every triple of incident rays remained independent throughout its own ball. The radius here uses the nearest of those four lamps. A third linearly independent diffuse state would let these four lamps recover three normal directions in the ideal, strictly illuminated model with stable unknown gains. The two unused lamps could check intensity ratios. This does not establish that any three observations of the rock supply those states. Noise, shadows, specular reflection, registration and the unresolved calibration still matter.

## Reproduction

The optional metadata check used the Dome Specification from [Columbia's STAF research catalogue](https://cave.cs.columbia.edu/old/databases/staf/download.php) under its research conditions. The original archive stays outside this repository. The reader verifies its byte length and SHA-256 before parsing the six records. No sample images, camera choice or fitted appearance parameters enter the test.

With the pinned archive, run `python staf/site_replay.py --source < README.zip` and compare with `staf/site.txt`. Both earlier aggregate geometry reports reproduced exactly. The new report repeated byte for byte. The interpolation and gradient expansion agreed on all 35 rational coefficients. Plane distances agreed by both methods. The default reproduction uses invented points and checks this table against the recorded aggregates. It does not fetch or recompute the source observations.
