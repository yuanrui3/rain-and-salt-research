# Does the order advantage survive a lamp crossing the horizon?

The [cylinder comparison](BendResults.md) projected a difference of normals linearly. A diffuse lamp clamps each endpoint before we subtract. The [earlier lamp study](../normal-geometry/LampPlan.md) compared schedule fits on a separate sample. Here we use the frozen eight-bit order forecasts on the same 512 synthetic training pairs as the cylinder comparison. Freeze before computing responses.

## One shared lamp

Use the [registered sites, materials and groups](DirectionalPlan.md). Fix a convex cylindrical bend of +90 degrees in the [same frame](BendPlan.md). Repeat with zero bend as a control. Sweep one world direction (sin t, 0, cos t) uniformly in angle from −π/2 to π/2. At a site with frame angle α = b(u − 1/2), use the local dot product x sin(t−α) + z cos(t−α). Here x and z are components of the unit shading normal. Clamp this dot product below at zero. This is an unoccluded incident cosine test without a geometric visibility mask, specular response, camera or tone mapping.

For each forecast and site form the signed sum of four clamped responses in the order predicted idle, predicted parked, reference idle, reference parked, with signs + − − +. Square after subtraction. Average over the arc, then equally over sites, both histories and nights. Compare uniform minus ordered losses. Recompute without clamping as a control. No averaging of normals or endpoint intensities before taking the signed response.

## Decision

Primary test on the 121 two-second collisions at +90 degrees requires mean clamped gain above 1e-12 for both analytic and frozen neural predictions. A gain below −1e-12 is a reversal, with values within tolerance unresolved. Report both losses, clamped and linear gains and their difference. Include the 391 remaining nights and all 512, both solver steps, both bends and both materials separately. A positive mean cannot establish a gain at every lamp angle.

## Integration and checks

Write each rotated signal as A sin t + B cos t. Split at every zero in the open arc. Each nonzero signal has at most one such root. Determine the active coefficients by midpoint signs on each interval, sum them with the four signs, and integrate the resulting square using the double-angle identities. Keep zero-length intervals harmless and treat an identically zero term as inactive. Divide by π. Check the linear mean against half the sum of squared signed coefficients.

Independently check a deterministic subset (first and last night per group, both orders, sites 0, 31 and 63) by direct midpoint quadrature with 8192 uniform cells. Require absolute error below 2e-6 per integral. Check pooled reconstruction and linear controls to 1e-12. Test constant zero, coincident roots, a front-facing cosine, a side-facing sine and opposite signs on constructed inputs. Any failed check blocks interpretation.
