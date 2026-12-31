# How wide can the specular lobe be on the chosen detector patch?

This retrospective check follows the [sector result](Sector.md). The detector response remains confined to radii 2.029°–2.030° and bearings 179.95°–180.05° in A, with B rotated by 43°–47°. The comparison uses the same 700 nm pair. Our first calculation bounding widths separately in the two views left S1 unresolved at the largest roll span. Keeping a common width resolved that case. Here a separate derivative argument gives a stronger result.

## A derivative test that works across rays

Write u for squared width, v for view zenith cosine, h for squared half-vector zenith cosine, L = 1−h+uh, k = 1/v²−1 and Y = √(1+ku). Up to common factors, the reciprocal specular response for F₀ = 1 is P = L²v(1+Y). The A-to-B response ratio is P_B/P_A. Differentiating its logarithm gives

    −2(h_A−h_B)/(L_A L_B) + (k_B−k_A)/(2 Y_A Y_B (Y_A+Y_B)).

The expression at u=0 is a limit. In particular this derivative is negative if

    4(h_A−h_B) Y_A Y_B (Y_A+Y_B) − (k_B−k_A) L_A L_B > 0.

The existing angle enclosures, rounded farther out, give v_A in [0.731,0.732], v_B in [0.364,0.367], h_A in [0.646,0.647] and h_B in [0.484,0.488]. To bound the left side below, take the smallest possible h gap and largest k gap. Use the largest v values for lower bounds on each Y and the smallest h values for upper bounds on each L.

Both Y_A+Y_B and Y_A Y_B are concave in u. For the latter, twice differentiating gives −(k_A−k_B)² divided by 4(Y_A Y_B)³. Replace each positive concave term by its lower endpoint chord and multiply. The resulting lower bound is a quadratic in the normalized interval coordinate. Its three Bernstein coefficients, rounded down, are as follows.

| Squared width interval | Left | Middle | Right |
|---|---:|---:|---:|
| 1/2048 to 2/2048 | 0.228239 | 0.229225 | 0.230213 |
| 0 to 1 | 0.226265 | 1.174000 | 3.942994 |

Each coefficient is positive, and the three basis functions are nonnegative and sum to one. This certifies a negative log slope for every pair of rays across the two boxes. Using the original angular enclosures and fresh square-root bounds at the two endpoints, the first interval gives a ratio in [1.047978656, 1.061715142], contained in the earlier [1.047257, 1.062438] interval. The wider domain gives [0.787934200, 1.061910368].

## From a single pair to the two detector averages

For widths u₁ < u₂, the positive directional responses obey A(u₂)B(u₁) < A(u₁)B(u₂) on every cross-pair of rays after common factors cancel. Integrate against the product of the two fixed angular distributions. This proves strict decrease of the ratio of the two averages. No assumption of a fixed set of ratio weights is needed. Changing the detector weights as a function of width would invalidate this step.

## What the 5% tolerance permits

For measured ratio R, a common positive scale for the two views exists precisely when the predicted ratio is in [19R/21,21R/19]. For a single lobe with F₀ = 1 the zero-width limit lies strictly inside this range, and the ratio at squared width one is below it. The response ratio is continuous after canceling the common width factor. There is exactly one crossing of the lower threshold for each fixed pair of angular distributions. Zero itself is not an assertion about a physical zero-width lobe.

| Specimen | All tested-patch distributions fit through u | None fit from u | Endpoint numerators over 2²⁰ |
|---|---:|---:|---|
| S1 | 0.003798 | 0.034371 | 3983, 36040 |
| S2 | 0.020071 | 0.047908 | 21047, 50235 |
| S3 | 0.047247 | 0.072077 | 49543, 75578 |

Both displayed limits are conservative and leave a gap. They do not imply a common scale across specimens. The upper exclusions also give a necessary support condition on a nonnegative mixture in the [original family](../cross-view/Plan.md). In these boxes the Fresnel factor in A is at most that in B for each common F₀. Therefore each lobe at or above the excluded width has ratio below the required threshold, as does a diffuse term of ratio one. A mixture made only of those contributions cannot fit. The presence of a narrower lobe is not sufficient. None of this identifies the roughness of the actual samples, a full material sweep, or an instrument response.

## Independent arithmetic

Run `python3 -B aperture-balance/width_slope.py` and `python3 -B aperture-balance/width_cut.py` from the repository root. We chose the two domains before the [slope test](width_slope.py), and developed the [threshold check](width_cut.py) after seeing the slope result. Both checks use the same specimens and patch. We used twenty rational bisections per outside endpoint, no angular scan. The separate sign check clears denominators to form δ + √p − √q. If δ is negative interchange p and q and negate the result. With δ ≥ 0 the sign is positive if q−p−δ² < 0, otherwise it equals the sign of 4δ²p − (q−p−δ²)². This checks the stored endpoints without evaluating either radical. The angle enclosures are shared with the earlier calculation.
