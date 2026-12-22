# Does a smooth cylindrical bend permit a reversal?

The [site test](SiteResults.md) found that independently chosen local axes could reverse the ranking of two storage schemes. Those axes need not come from a smooth shape. Here a single world axis applies everywhere on a cylindrical patch. Freeze before evaluating any bends on the synthetic nights. This is retrospective and the flat and independent extrema are known.

## Geometry

Keep the [site matrices, weights, forecasts and groups](SitePlan.md). Place all four registered grids on aligned unit-width cylinders with the same signed total bend b in radians, from −π to π. For UV point (u,v) write x = u − 1/2. The patch position is (sin(bx)/b, v, (cos(bx)−1)/b) with the flat limit (x,v,0). The unit tangents and their cross product give the columns of the local-to-world rotation R_y(bx). The area element stays one. Hold the fitted endpoints and local normals fixed.

For a shared unit world axis the smallest gain is the least eigenvalue of

    H(b) = sum_s w_s R_y(b x_s) D_s R_y(b x_s)ᵀ.

This tests linear normal projections. No clamping, lighting, silhouettes, shadows or image measurements enter the score.

## Enclosing the continuous minimum

Use 512 equal intervals including both endpoints and zero. Each conjugation has second derivative equal to a double commutator with the rotation generator scaled by x_s. Subtract the spectral midpoint times identity from D_s without changing derivatives. The generator has operator norm one and each commutator costs at most twice the matrix norm. Thus the second derivative norm of H is bounded by

    M = 2 sum_s w_s x_s² (largest eigenvalue of D_s − smallest eigenvalue of D_s).

Linear interpolation has operator error at most M h² / 8 for interval width h, by applying the scalar interpolation bound to every unit quadratic form. Concavity of the least eigenvalue bounds the interpolated minimum below by the smaller endpoint value. If T is the smallest sampled eigenvalue, report [T − M h² / 8 − 1e-14, T + 1e-14], intersected with the independent site lower bound minus 1e-14. These are floating-point checks. Report the first minimizing grid angle in degrees, flat minimum and interpolation allowance. No grid refinement for the decision.

## Decision and checks

Require the lower endpoint above 1e-12 for both materials on the 121 two-second collisions. An upper endpoint below −1e-12 gives a reversing bend for that material. Otherwise label the individual interval unresolved. Give all remaining groups and ten-second replay separately. Reproduce flat gains and weighted ranges from the site archive. Verify trace invariance and check the minimizing sampled projection against directly rotated response errors to 1e-12. Check a nonconstant invented single-site rotation, the flat limit, unit tangents, area and a negative interior minimum on a two-site fixture. Any failed check blocks interpretation.
