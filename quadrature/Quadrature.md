# When does a small angular survey rank two sites correctly?

Projected area on the horizontal unit disk is uniform in azimuth and squared radius u. For a unit direction on the upper hemisphere, u is the squared sine of its angle from vertical. In this mathematical example a centered opaque cap covers u < t. Its projected fraction is t. No measured imagery, biological observations or model fitting enter the comparison.

## Four rings

Choose four radial midpoints at 1/8, 3/8, 5/8 and 7/8. Use sixteen equally spaced azimuths at each radius, staggering alternate rings by half an angular step. A cap covering 39% and one covering 61% return the same 32 hits out of 64 rays, including the same angular pattern. A deterministic function of the bits cannot distinguish them. Even with the two labels randomly exchanged, the average absolute error on this pair is at least 0.11 for any common estimate.

In general n equally weighted radial midpoints round a centered cap's area to the nearest multiple of 1/n, with ties rounded down under strict inclusion. The sharp worst error is 1/(2n). Adding more directions at exactly the same radii cannot improve it. [A stronger example](Certificate.md) allows the boundary to vary with azimuth and constructs a reversal even for different hit counts.

## Trading angular redundancy for radial resolution

An alternative uses 32 equal radial strata and an antipodal pair at the midpoint of each. For example, keep the same azimuths as before, and for ring i and sector j indexed from zero set u = (8i + (j mod 8) + 1/2)/32. The two caps now yield 24/64 and 40/64. Worst error on centered caps falls from 1/8 to 1/64. Every mask depending only on azimuth retains its old estimate by construction.

This improvement does not extend to all angular shapes. In angular units of π/8 take the half of each turn with angular coordinate modulo eight in [4,8). Intersect this set with u < 0.13. Its true projected area is 0.065. The four-ring estimate is 8/64, from half the first ring. The alternative gives zero since the smallest selected u is 4.5/32. This raises absolute error from 0.060 to 0.065.

A [shared random offset](Offset.md) can remove systematic bias across layouts, yet reducing strict reversals can leave the probability of choosing the wrong patch unchanged. The calculations distinguish geometric integration, ordering and actual decisions.

Check the examples with `python3 -IB quadrature/quad_hand.py` from the repository root.
