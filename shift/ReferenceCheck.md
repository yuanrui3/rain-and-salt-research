# Can the reference implementation change the registration decision?

This is a reproducibility check on the [published comparison](Results.md). The integer calculations use exact binary inputs. The analytic target also has an independent vector implementation. The [original contact check](../contact/compare.py) compares its components to the scalar implementation within 10⁻¹². That check alone does not establish that the two computations give the same ranking near a tie.

## Freeze before replay

Publish this check before making the replacement. Keep the original reference, report, fitted table, network, omission control, states, sites, interpolation rule, time points, losses and dyadic grid unchanged. Check both target implementations on the very same binary state arrays. The only substitution for the diagnostic is the reference field from the vector implementation in place of the scalar one. Do not refit the materials between evaluations. Do not round intermediate arrays.

The primary question is whether the decisions for shared shifts through 2.5 mm per axis at eight seconds survive any reference component error up to 10⁻¹². Include every registered comparison, even when the available bound cannot decide the result. The published observations are already known. This check tests numerical stability and supplies no further evidence about performance on new surfaces.

## Error bound

Write p and q for the two predicted signed changes at a site. Bilinear interpolation on the interior is a convex average, so a component error bounded by ε at every node stays within ε at every interpolated position. Subtracting the two branches gives a potential change of 2ε per component in the target difference d. The paired loss difference depends on d only through −2(p−q)·d. Its mean over sites can therefore move by at most

    B = 4ε × mean over sites of ‖p − q‖₁.

Every feasible translation obeys the same bound. The minimum and maximum each move by at most B, including when a different translation becomes optimal. Compute B as an exact rational with ε = 1/10¹² and differences taken after exact binary conversion. Compare the actual component error with ε as a rational as well. Hold both predictions fixed. The bound says nothing about changes in the predictions, driver arithmetic or the acquisition process.

## Decisions and validation

1. Reproduce the original 90 rows and all original checks without changing the release tolerances. Record the maximum component discrepancy by time and channel. Stop on an error above ε.
2. At zero, a quarter and one spacing, compare the two exact lower and upper bounds, the signs of each endpoint and the endpoint strings printed with the original precision. Report discrepancies separately for these three checks. Compute the worst difference in exact bounds. Stop if any difference exceeds B. Repeat the exact bound check at the two endpoints of each finite bracket from either implementation.
3. A negative upper endpoint below −B or a positive lower endpoint above B certifies the original strict winner. A lower endpoint below −B and upper endpoint above B certify that both strict orderings remain possible. Certify a tie on a null comparison only when B and both endpoints are zero. Otherwise record an unresolved result. A failed certificate does not demonstrate a reversal.
4. Repeat the sign test on both sides of each original finite crossing bracket. The first radius must retain the original strict sign, and the second must admit a tie. For the latter require that the lower endpoint plus B is nonpositive and the upper endpoint minus B is nonnegative. Also check initial ties and preferences through one spacing. Report the actual recomputed brackets and every change separately from the guarantee. Do not infer crossing stability from rounded millimetres.
5. Independently replay the vector target through the direct squared-distance sampler and the alternative integer loss interpolation. Use the original tolerances for the sampler and exact rational agreement for the integer calculation. Test the factor four with a scalar example attaining equality, include an identical-prediction control, and test a displacement on a cell edge. Retain the original signed report and its exact audit. A formatting difference does not authorize replacing either.
