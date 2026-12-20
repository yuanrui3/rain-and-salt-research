# Does a material ranking survive averaging both sides over the same area?

The [registration study](../registration-law/Means.md) reported lower mean squared error for the neural material than for the table under independent uniform reference translations of ±2.5 mm per axis. At perfect alignment the table won every comparison. There is a second interpretation of the published mean. For fixed predictions p and q and a randomly displaced target Y,

    E[‖p−Y‖² − ‖q−Y‖²] = ‖p−E[Y]‖² − ‖q−E[Y]‖².

The reference variance cancels, even for vector normals. So the same four differences arise when we compare point predictions to the reference averaged over a centred 5 mm square. Does the neural advantage persist when predictions receive exactly the same spatial averaging? This question concerns a measurement of a field. A camera averages radiance after shading, as in the [earlier image test](../acquisition/Footprint.md). We cannot infer camera performance from the following material comparison.

## Fixed inputs and outcome

Publish this design before scoring any new widths or averaging predictions. Use the [registered stamp comparison](../shift/Plan.md) with the original 17 × 13 grids, masks, frozen fitted table, neural material, analytic target and zero-response omission. Use all 165 interior sites, the same 10 mm spacing, and the scalar reference from the original registration test. Retain the same fitted arrays. No refitting, new scenes, photometric observations, shifts of the centre or changes of eligible support.

Keep stamped minus unstamped differences, computed after converting the binary endpoint values to exact rationals. Compare mean squared error over sites for roughness and for the normal three-vector separately. Average components in the common tangent frame, without renormalizing normals or reapplying masks. A zero vector is a valid change. An average of multiple vectors is a measurement of their mean, with no claim that it is a unit shading normal. Use times 8 and 12 seconds, and null controls at 2, 14 and 16 seconds.

**Primary.** At width 5 mm, how many of the four known strict neural advantages remain strict under matched averaging? Print all four matched and reference-only differences, using neural minus table throughout. A negative value favours the network. Count ties separately. Call the advantage preserved on all comparisons only for four strict wins. If any advantage vanishes, report which one and retain the original mismatch result. The existing independent means are a calibration check and cannot count as new evidence.

**Secondary.** Repeat both scoring rules for neural versus omission and table versus omission. Include all times and channels. Report every tie and reversal for square widths from 0 to 10 mm inclusive. Use no aggregate weighting across times or channels.

## Exact calculation

For width w in grid spacings, integrate the bilinear field over a centred square. The one-dimensional average of the piecewise linear interpolant has weights

    (w/8, 1 − w/4, w/8).

Each outer weight is the integral of the corresponding linear ramp on a half interval divided by w. At zero use the limiting point evaluation. Take the tensor product for the two axes. Each averaged component is quadratic or lower in w. Under matched averaging both predictions and targets use this operator. Under reference-only averaging the predictions retain their central values. The matched loss difference has degree at most four. The reference-only difference has degree at most two since the target square cancels.

Report the exact polynomial coefficients in ascending powers or a common-denominator representation. Detect an identically zero polynomial separately. For every other polynomial, isolate all distinct real roots on the closed interval with exact arithmetic. Include endpoints, repeated roots and interior touches without a change of preference. Bound each isolated root in a disjoint interval of width no more than 2⁻²⁴ grid spacings, or give the exact root. Certify the sign on every intervening interval. Do not infer monotonicity or use a sampled width grid to exclude roots.

## Verification before interpretation

1. Reproduce the earlier point comparisons, null ties and [independent mean differences](../registration-law/expected.txt) exactly. At 5 mm the reference-only neural minus table scores must match all four independent means. At zero both rules must agree for every comparison.
2. At widths 0, 2.5, 5, 7.5 and 10 mm independently average each branch by evaluating the interpolant at the centre of each of the four quadrants. Each quadrant lies in one bilinear cell, making this rule exact. Subtract branches after averaging, score methods separately and check the exact polynomial evaluations. Independently check that integrating the two squared losses first gives the same reference-only difference. Use a quadrature rule exact for biquadratics within each quadrant, or integrate each square analytically.
3. Check root counts including multiplicity against constructed degree-zero through degree-four examples, including nearby roots, endpoint roots, an even root, a sign reversal and a vanishing polynomial. Verify all reported sign intervals independently, for example by exact Bernstein bounds after removing isolated root factors or by a separate root-count algorithm.
4. Require branch exchange invariance, sign reversal on exchanging methods, constant-field preservation and zero change on null branches throughout. Stop interpretation on any discrepancy and keep the failed check. Results describe the sampled synthetic material fields only.
