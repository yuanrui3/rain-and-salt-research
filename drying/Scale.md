# How precise must angular calibration be?

For the [specified changed exponents](Gain.md), fixing the starting diffuse amplitude overstates the calibration precision needed to distinguish the alternative from the unit-gain reference. Allowing a common change in brightness makes both three-direction explanations feasible within 2% per lamp. Neither fits within 1%. This conclusion compares specific alternatives against the same fixed reference. It cannot exclude arbitrarily small changes.

| Final lobe factor t | Directions | Least maximum deviation from unit gain |
|---:|---:|---:|
| 0.49 | 3 | 153/14455 ≈ 1.0585% |
| 0.51 | 3 | 153/11945 ≈ 1.2809% |
| 0.50 | 3 | 0 |
| 22/53 | 4 | 31059/453469 ≈ 6.8492% |

## Why these values are minima

Any positive initial diffuse amplitude can be normalized to 0.3 by a common scale, adjusting the lamp gains inversely. At fixed t, the three-direction first-difference equation then has a nonzero coefficient for the initial specular amplitude in all four rows. It determines the normalized amplitude uniquely, and two directions fix both later amplitudes. The fourth direction also matches in the last row. Thus only one scale remains.

For the resulting normalized gains gⱼ let L and H denote their minimum and maximum. The gains are (0.3 + 0.5x)/(0.3 + ux), whose derivative has constant sign. It therefore suffices to inspect the first and last direction. Multiplying all amplitudes by k > 0 divides all gains by k. Requiring every gain within ε < 1 of one forces

    H/(1+ε) ≤ k ≤ L/(1−ε).

The smallest feasible ε equals (H−L)/(H+L), attained at k = (H+L)/2. The [exact check](scale_hand.py) verifies both exposures after scaling, positivity, each amplitude below one and equality of the two scale bounds. The per-amplitude checks alone do not establish energy conservation. A single unknown gain shared across lamps cannot reproduce these changed factors because H > L for every nonidentity row.

This [follow-up](ScalePlan.md) assumes a known starting exponent, fixed viewing geometry, noiseless readings and one freely varying gain per direction constant across the two exposures. It supplies no measured calibration tolerance. Run `python3 -IB drying/scale_hand.py` from the repository root.
