# Spreading the tilted light does not remove the disagreement

Keep 95% of the intensity overhead. Spread the remaining 5% in any proportions around the [same tilt circle](SkyCircle.md). With continuous frost and the selected storm weights, simultaneous lighting still gives higher drift under the higher training weight. Averaging separate scores still gives lower drift. This includes an evenly lit ring and two opposite lamps of equal strength.

For separate scores, the difference is a weighted average of the circle differences. They have the same strict sign everywhere. For simultaneous lighting, write (x,y) for the mean of the horizontal unit directions. It lies in the unit disk. Every disk point is attainable by mixing two opposite directions. The effective light vector is (3x,3y,99)/100. All inputs remain front-facing.

The simultaneous difference is a quadratic on this disk. The boundary is positive in all four cases. A positive boundary alone does not suffice. For example, x² + y² − ½ is negative at the center.

* In the transferred continuous case the quadratic has a direction with negative curvature. On every chord parallel to it the minimum lies at an endpoint. Both endpoints have positive values.
* In each control the quadratic has positive curvature in all directions. Its stationary point lay inside the disk and its value was strictly positive. Completing the square independently confirmed each minimum.

The two signs give simultaneous and separate directions, followed by the minimum check and whether the simultaneous sign stayed strict. H means higher, L lower.

```
byte uniform H H interior strict
byte transfer H H interior strict
continuous uniform H H interior strict
continuous transfer H L line strict
```

The [design](SkyDiskPlan.md) keeps the same light distribution at all sites in every history and schedule. The [calculation](sky_disk.py) uses exact ratios. Run `python -B penalties/test_sky_disk.py` for the [checks](test_sky_disk.py). No conclusion follows for a moving canopy, different tilt or other intensity split.
