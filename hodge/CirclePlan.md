# Can the error lengths alone certify a field-wide gain?

The [equal-radius example](ErrorCircle.md) shows why a single site can remain ambiguous. The [recorded stamp](PoleResults.md) had local reversals yet smaller overall response error. Here we ask whether that **overall sign** follows without knowing the direction of any unflagged error. This is a retrospective information test on existing measurements. The signs of the actual changes are known. Freeze the bounds and comparisons before calculating their values.

## Inputs allowed to the bound

Reuse all 96 cells in the [pole study](PolePlan.md), in the same order. In each cell the hypothetical reader knows the two raw decoded unit normals and two original pole flags at every registered site. At a site with a single flag, give it one additional scalar, the chord length r between the unflagged original and its decoded normal. Withhold the corresponding error direction. Use exact lengths in the mathematics. Compute from normalized binary64 vectors in the numerical experiment. Use the original fields separately to evaluate the observed change and to check the supplied lengths and flags.

This is an offline information comparison. Selecting the single flags already requires both branches. Do not interpret any of these bounds as available to a player, a rate comparison, or a property of the original compressed stream alone.

## Three nested upper bounds

Use corrected minus raw **squared** response error. A site with neither original vertical contributes zero. When both are vertical the contribution is minus the squared distance between the two decoded normals. Denote the sum of these known contributions by K. For each remaining site let e be the decoded flagged normal minus the pole and m the unflagged decoded unit normal. Set E = Σ ‖e‖² and R = Σ r² over single flags. Use three bounds on the change in mean squared error.

1. **Pooled.** Use (K − E + 2 √(ER)) / 221. This needs only the sum R for the unknown errors.
2. **Lengths.** Use (K − E + 2 Σ r ‖e‖) / 221. This keeps the correspondence between error lengths and sites.
3. **Circle.** Use (K + Σ U) / 221 with U the upper end of the [unit-normal interval](ErrorCircle.md) at each single flag. Also report the lower end summed in the same way.

The first two follow from Cauchy–Schwarz, first over the whole set and then separately at each site. Every unit-normal circle lies in the corresponding norm sphere for the error vector. Thus the third upper bound cannot exceed the second, which cannot exceed the first. Do not optimize over alternate flag locations or use correlation across sites. The circle bound relaxes any constraints from the original quantization and admits downward normals. It remains an upper bound for the restricted set. It need not be attained by a realizable stream.

## Fixed decision and reporting

Use the analytic material, Commit, Early, eight seconds. The primary question is whether **Circle alone among the three** establishes strict aggregate improvement. Require its upper bound below −10⁻¹² and the Lengths upper bound at least −10⁻¹² in mean squared units. The threshold is an absolute numerical margin, not the distance threshold of the earlier reversal study. If both certify the gain, report that the sphere constraint was unnecessary for that decision. If neither does, leave the aggregate inference from Circle inconclusive. In all cases retain the observed sign and the value of each bound.

For all 96 cells archive K, E, R, count of one-flag sites, the three upper bounds, circle lower bound, and observed signed mean squared change. Count local circles whose upper bound is below −10⁻¹², whose lower bound is above 10⁻¹², and the remainder. Record how many circles extend to z ≤ 0. Empty sums are zero. Report every group without pooling repeated observations as independent examples. At all sites and for each aggregate check containment with 10⁻¹⁴ absolute tolerance, including agreement with the change computed from the pole archive. Check all classifications and ordering with an independent reader and a second calculation. Compare numerical bounds to 10⁻¹⁴ absolute tolerance. Compare integer counts and classifications exactly. Resolve only strict inequalities beyond the stated margin. Stop and preserve any failure. A disagreement affecting a decision leaves it unresolved. No extrapolation to other surfaces or human perception.

Run `python hodge/test_error_circle.py` and `python hodge/test_circle_field.py` for invented controls only. These check identical recordings, circle endpoints, cases where pooling or dropping the unit constraint loses a decision, flag validation and branch exchange. A case where the whole circle extends below the horizon is admissible for testing the mathematical relaxation. The measured normals must remain upward.
