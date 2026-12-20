# One flag for a windshield or one flag for each pixel?

In the [order flag study](Results.md), a mistake in a saved history affects all 64 material sites together. What if we compute a worst case separately for each site and then average? This relaxation lets different points on one windshield receive conflicting versions of the history. We ask how much it overstates the possible range of mean shading errors.

We already know the forecast thresholds, the scoring rules and the aggregated interaction errors. Publish this design and invented examples before inspecting the spatial coefficients. Freeze all fitted predictors, sites, four folds, both numerical steps, labels and fitting tolerances from the [paired error design](Plan.md). Reuse its 512 synthetic training nights only. Require the earlier aggregate report to reproduce. No empirical camera or engine reliability claim.

## Where to take the absolute value

Use the same marginal flag error probability p on every history, 0 ≤ p ≤ 1/2. For one site on one night, let Lij be the magnitude of the interaction error when the rain-first and cold-first flags have error indicators i and j. Compute

    C = L00 + L11 − L10 − L01.

The expectation depends on the joint error probability q through q C. Exclusive and shared mistakes attain q = 0 and q = p. When q can vary by night but is shared across sites on that night, the difference between the largest and smallest attainable expected losses is p times B. Let A denote the coefficient if even the nights must share one q. Let D denote the relaxation to separate q values for all sites. Equal weights give

    A = |mean over nights and sites of C|
    B = mean over nights of |mean over sites of C|
    D = mean over nights and sites of |C|.

Thus A ≤ B ≤ D. Per night the extra width per unit p is twice the smaller of the mean positive and mean negative parts of C. This quantifies cancellation within a surface. A singleton site has B = D. A large ratio alone can hide a tiny absolute difference.

**Primary.** Is D strictly greater than B for the Euclidean normal interaction error on two-second replay? Certify strictness by finding any night with both a strictly positive and a strictly negative site coefficient. Absence of such a night proves equality on the stored outputs. Report the analogous result for absolute roughness error and ten-second replay. Also report all three widths at p = 0.1, the gap D − B, its fraction of D when positive, counts of positive, negative and zero sites, and nights with both signs. Include the scalar frost interaction as a singleton control. Evaluate the absolute losses before pooling, with no averaging of signed vectors across sites.

## Exact sign checks

Let r be the rain-first prediction error in the action response minus the cold-first error, both using correct flags. Let u and v be the changes in predicted rain-first and cold-first action response caused by reversing the respective flag. Then Lij = ‖r + i u − j v‖. Form r, u and v exactly from the stored binary endpoint outputs after each rendering call. Use raw vector component differences. The four squared norms can be compared as integers after a common scaling.

For scalar signals C is minus twice the overlap length of the intervals joining r to r + u and 0 to v, multiplied by the sign of u v. This is the [absolute distance pairing identity](../interaction/Cores.md). Verify the formula at every scalar site. For vectors the sign of the dot product alone need not decide. Squaring the two nonnegative sums of lengths gives the sign of

    sqrt(L00² L11²) − sqrt(L10² L01²) − u·v.

Compare by isolating radicals with nonnegative sides before squaring. Independently enclose the norms by integer square roots at increasing precision. Require every nonzero sign to be confirmed or record it as unresolved. Preserve exact ties. Count strict site signs again with |C| ≤ 10⁻¹⁰ treated as zero. Report any change of the primary decision under this sensitivity check or the original independent fitting procedure.

## Controls

Verify A against the absolute difference of the shared and exclusive slopes and B against the largest minus smallest slopes in the preceding study to 10⁻¹⁰. Check the positive and negative decomposition and all nesting relations. Rebuild losses directly from the four scenario records and check the material readout with the alternate renderer. Include exact ties, opposing and aligned signs, repeated sites, one-site surfaces and a noncollinear counterexample on invented inputs. Withhold interpretation on disagreement between equivalent calculations. Separate numerical sensitivities from exact statements about the particular stored outputs.
