# Can clipped light measurements still establish the sign of an action effect?

## Fixed instrument check

A saturated measurement can supply a lower bound even if it cannot supply a point value. Test a separate diagnostic on invented linear readings. Do not rescore existing data, the lake study or any held-out group. Leave the primary calibration and exclusion rules unchanged.

A and B denote two prior weather histories. In each history compare a fixed action with its omission at one registered site under fixed illumination and view. The four latent nonnegative radiances in order are A on, A off, B on, B off. Within each pair a shared independent reference panel reading P lies between 8 and 12 inclusive. The two histories may have different P. Target the normalized signed interaction

    (A on − A off)/P_A − (B on − B off)/P_B.

One detector at exposure e reports min(12, e times radiance), with equality at 12 flagged as saturated. No noise or rounding. No upper radiance cap. A second, shorter exposure observes the same radiance at e = 1/2. This assumption requires a static target between captures.

## Complete enumeration and controls

Enumerate all 6⁴ ordered tuples from {0, 4, 8, 12, 16, 24}. Compare the main exposure alone (e = 1) with both exposures. The grid defines inputs only. Infer over continuous radiances from the readings, allowing values above the grid. Keep repetitions even when the observations coincide. Report counts with an identified positive or negative sign, exact zero or unresolved, and with finite two-sided bounds. Require strictly positive lower or strictly negative upper for a sign. Also count main-exposure false signs when treating clipped data as exact and setting both panel readings to 10, using the generating tuple at panel readings 10 for the sign reference. Separate strict reversals, spurious nonzero signs and missed nonzero signs.

Use interval subtraction within each pair before panel division. Compare against incorrectly allowing four independent panel readings as a conservative relaxation. Count strict signs lost under the relaxation. Independently check sharp bounds by enumerating endpoint assignments with finite lower bounds for censored values and tracing directions of unbounded increase. Verify containment at every generating tuple, symmetry on reversing histories, impossibility of a wider interval after adding a compatible exposure, and rejection of contradictory readings. Use exact arithmetic. Record failures and preserve ambiguous cases.

This is a feasibility calculation for an ideal instrument. It cannot distinguish reflected light from subsurface transport or identify a shading normal, and has no prevalence interpretation.
