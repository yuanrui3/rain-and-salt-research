# A continuous range of detector rolls fits one snow comparison

The earlier [sixteen-roll check](Ring.md) found individual rays that fit a pair of readings. A point response is unnecessary for that example. At rolls from **43° through 47°**, even a uniform response over the small off-axis patch below can accommodate each specimen separately at 5%. The admitted patch is very narrow. We do not know whether the detector weighted these directions.

## Fixed input

Keep the [700 nm comparison and its source attribution](../cross-view/Results.md#reproduction), incident zenith 30°, and views A and B at zenith/relative azimuth (45°, 0°) and (70°, 60°). Use the same [flat reflection family and aperture geometry](../receiver/Plan.md), a single lobe, normal-incidence reflectance one, and a common scale between the two views of a specimen. This is retrospective sensitivity analysis on the same three specimens. It says nothing about the fit to a full sweep.

Measure offset bearing from increasing zenith toward increasing azimuth. In A choose any normalized nonnegative distribution supported on angular radii from 2.029° to 2.030° and bearings from 179.95° to 180.05°. The region has positive solid angle and lies inside the 2.05° cone. Apply the same distribution in B rotated by the indicated roll. A uniform density on that patch is one allowed example. The earlier [symmetric response constraint](Results.md) is a different assumption.

## What the intervals show

Each cell bounds the ratio of A to B for every permitted response in this patch. Endpoints round outward. The first column of bounds fixes the squared width at 1/2048. Both remaining columns allow every squared width from 1/2048 through 2/2048. The initial bound treats the two denominator widths independently. The last column is an exploratory refinement made after seeing the unresolved case.

| Roll half-span around 45° | Fixed width | Initial interval | Shared width |
|---|---|---|---|
| 0.25° | 1.053861–1.056024 | 1.051872–1.057833 | 1.052956–1.056746 |
| 0.5° | 1.053047–1.056838 | 1.051059–1.058647 | 1.052142–1.057560 |
| 1° | 1.051417–1.058465 | 1.049432–1.060275 | 1.050515–1.059187 |
| 2° | 1.048154–1.061716 | 1.046177–1.063527 | 1.047257–1.062438 |

For a measured ratio R the admissible range is [19R/21, 21R/19]. S1 requires a ratio of at least 1.0469461 to the displayed precision. The initial 2° interval left S1 unresolved. With a common width, all three exact lower thresholds are below 1.047257 and all upper thresholds are above 1.062438. An appropriate overall scale therefore suffices for each specimen at every point in the stated range. The margin is small. For S1 the lower bound implies a required adjustment of at most 4.986% for the pair. This is a mathematical construction without a measured calibration error.

## Why keeping the width shared helps

For a view write v for the outgoing zenith cosine, h for the squared half-vector zenith cosine and u for squared width. The relevant positive denominator is

    P = (1−h+uh)² [v + sqrt(v²+u(1−v²))].

The ratio is P_B/P_A. Each pointwise bound also bounds the ratio of averages since the responses are positive. The [initial check](roll_sector.py) encloses the angular sector by one Cartesian box in each view with outward trigonometric bounds. P increases with v and u and decreases with h over these ranges. Using opposite width endpoints in the two views discards a shared constraint.

For each angular bound, fix the corresponding extrema of v and h. The ratio of the two positive affine terms before squaring is monotone or constant in u, so it suffices to bound it at the endpoints. The logarithmic derivative of the bracketed factor is

    (1 − v / sqrt(v² + u(1−v²))) / (2u).

At fixed positive u this decreases with v. The entire B cosine range is below A's, so the ratio of the bracketed terms increases with u. Bound each factor ratio at the endpoints separately and multiply their lower bounds and their upper bounds. They need not attain their extrema at the same width. The [shared-width calculation](shared_width.py) checks containment in the initial bounds and equality when the width is fixed. A separate central-ray calculation checks orientation. No search for a more favorable ray, specimen or wavelength was performed.
