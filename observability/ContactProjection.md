# Would the camera distinguish a small indentation from a registration error?

At a slant distance of 1.5 m, the example below moves a tracked point by **0.161 pixels**. With known projection and up to 1/16 pixel error per reading, that change separates the displaced point from a flat alternative. Let the flat alternative adjust its registration to three measured anchors, and the same change can be explained without any indentation.

This is a synthetic camera calculation. We chose 209.903 µm as the displacement because it was the rounded final difference in the [isolated contact pilot](../contact/PilotResults.md). No camera recorded that pilot. The calculation assumes a trackable feature and does not estimate when a mark disappears, whether a person could see it or whether a game changes its terrain.

![The hypothesized shift clears both registration thresholds at half a metre. At one and a half metres only the calibrated comparison separates. At five metres neither separates.](contact-projection.svg)

## What is held fixed?

The camera looks at the original target. In a vertical section its center is (sD, cD), with s and c the sine and cosine of its angle from vertical. Let X be horizontal position and Z height in millimetres. With a 1,920-pixel focal length the centered image coordinate is

    u = 1920 (cX − sZ) / (D − sX − cZ).

Moving the target at X = 0 down by d gives a positive shift 1920 sd/(D + cd) for an oblique view. A camera looking straight down sees no position change at that center point. That statement concerns position alone.

We use stationary anchors at X = −100, 50 and 100 mm. Each tracked coordinate can differ from its prediction by up to e under either explanation. Hence two predictions share an observation exactly when their difference is at most 2e. With the same camera the flat target projects to zero. With uncertain registration, the flat prediction may vary.

| Slant distance | Target shift | Known projection limit | Three-anchor limit |
|---:|---:|---:|---:|
| 0.5 m | 0.483454 px | 0.125000 px | 0.346873 px |
| 1.5 m | 0.161187 px | 0.125000 px | 0.365476 px |
| 5 m | 0.048360 px | 0.125000 px | 0.373013 px |

Here s = 3/5, c = 4/5 and e = 1/16 pixel. A shift must **exceed** a limit to separate. The [full results](contact-projection.txt) cover three directions and four error bounds. The maximum flat coordinate column excludes the extra 2e allowed at the target. The table above includes it.

## How far can the flat target move?

Allow any increasing one-dimensional projective map with a positive denominator across the anchors. This deliberately broad class permits changes beyond a calibrated camera. For anchor images a < b < c let u = b − a and v = c − b. The unique projective interpolation at X = 0 is

    a + (c − a) u / (u + 3v).

The coefficient three comes from the 150 mm and 50 mm spacings. The three partial derivatives with respect to a, b and c have common denominator (u + 3v)² and numerators 6v², 3(u + v)² and −2u². Thus the largest flat prediction uses shifts +2e, +2e and −2e. The anchors remain strictly ordered throughout every tested interval. Moving continuously from the original anchors to those extrema attains every intermediate target position.

Remove the middle anchor and a flat projective map can fit the two remaining anchors and the displaced target exactly, since the three positions remain ordered. This is a reason to check the registration model before scoring a small displacement.

## Independent checks

The [calculation](contact_projection.py) also writes the alternative as (AX + B)/(1 + GX). Every interval constraint gives two linear inequalities. Endpoint denominator constraints bound G. The endpoint image bounds then bound A and B. A zero endpoint denominator would force the numerator to vanish there too, making all remaining predictions identical. The disjoint anchor and target intervals exclude that case and force increasing order. Enumerating vertices therefore checks feasibility and the largest flat prediction independently. For overlaps the calculation constructs common observations explicitly.

The [plan](ContactProjectionPlan.md) assumes a single cross section, correct correspondences, fixed exposure and unobstructed features. It cannot establish that the assumed displacement is the only possible one. A physical capture would still need independent camera calibration and a check that the tracked point moves with the material.

A [second view](Opposed.md) tests whether the same translation can explain opposing shifts. The [cross-ratio check](test_projection_invariant.py) independently checks the single-view decisions by evaluating a multilinear polynomial at the corners of the reading intervals.
