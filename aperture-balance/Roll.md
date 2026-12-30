# Can the same angular weights explain both snow readings?

At 2.05° a single sharply concentrated response shared across the two views permits a fit at 5% for each of the three specimens when the local detector axes align. Rotating one detector frame half a turn rules out that explanation for the first two specimens. The third remains unresolved under the rotation. Neither mounting orientation nor angular sensitivity is established by these readings.

We retain the [fixed measurements and family](../receiver/Results.md), the [earlier numerical bounds](Plan.md) and the same 700 nm pair. In each view take the local axes toward increasing zenith and increasing azimuth. The same probability distribution of offsets is used twice, with either identity or central reflection mapping the offsets to the second view. Unlike [central symmetry](Results.md), this allows all weight to fall at a single off-axis location.

For positive denominator response B and matched numerator response A, the ratio of integrals is an average of A/B with weights proportional to B times the detector weights. A single offset can attain the maximum. The earlier Fresnel ordering applies throughout both cones. With unit normal-incidence reflectance use the reciprocal denominators directly. A diffuse contribution moves a ratio toward one.

[Calculation](roll.py) uses matching cells at the two ends of each of 2,048 squared-width intervals for the upper bound, and matching finite rays at the same width for a constructive lower bound. The half-turn permutes both sets exactly. Independent floating geometry agrees within 1e−9 and neither endpoint exceeds the corresponding free-weight calculation. Maximum ratios below are rounded outward. The decision uses exact bounds before rounding.

| Half-angle | Relative roll | Maximum ratio | S1 | S2 | S3 |
|---|---|---:|---|---|---|
| 0° | Either | 1 | Excluded | Excluded | Excluded |
| 1.025° | 0° | 1.006193–1.029698 | Excluded | Excluded | Open |
| 1.025° | 180° | 1–1.003600 | Excluded | Excluded | Excluded |
| 2.05° | 0° | 1.047936–1.095947 | Fit | Fit | Fit |
| 2.05° | 180° | 1–1.040167 | Excluded | Excluded | Open |

This retrospective check constrains a pair of views under two specified alignments. Intermediate rolls, the actual optics, surface changes and agreement over other directions remain untested.
