# Does shared motion matter in the original storm comparison?

The [constructed pond](../reachable/Results.md) showed that an identical change to both histories can change the frost contrast. It gave zero drift for the reflected schedule used in the [original comparison](../penalties/Plan.md). We ask how much of the observed change in continuous frost drift can be accounted for by a change in physical contrast, and how much involves shared motion through different parts of the frost curve.

This is retrospective. The increase in continuous frost drift and its reversal when omitting pair 30 from scoring are [already known](../penalties/Path.md). Do not inspect the allocation of that change before publishing this design. Reproduce the same 164 out-of-fold predictions for the lower and higher interaction weights (main and both). Use the same four cells, folds, histories and clipping. No new fit choices, labels, evaluation groups or exclusions. Keep all 164 as primary. Repeat with pair 30 omitted only from scoring and show its own terms separately. Retain clear sites.

## Two terms with a common definition

The coordinates are nonnegative thickness divided by 1.6 mm and rime fraction. Use the continuous pre-mask map f(w,r) = 0.85 r s(w) with cubic smoothstep s saturated at one. For history i, let xᵢ be its early state, aᵢ its late state minus its early state, and gᵢ the average gradient of f along the segment connecting them. Thus gᵢ · aᵢ is its change in frost. Use W for wet first and D for dry first. Calculate

    C = ((gW + gD) / 2) · (aW − aD)
    S = (gW − gD) · ((aW + aD) / 2)
    D = C + S.

Here D on the left denotes late minus early drift of the wet-first minus dry-first response. C weights a change in the physical contrast by a common sensitivity. S weights the common movement by the sensitivity difference. Both are signed and can cancel. Repeat with gᵢ multiplied by its history's fixed reference coverage. In that case S includes differences in coverage too.

For the primary calculation integrate the continuous gradient exactly up to floating point rounding using two Gauss points per polynomial segment. Split at w = 1. As an alternative use the average of the two coordinate update orders. This gives a thickness sensitivity of 0.85 times mean rime times the divided difference of s and a rime sensitivity of 0.85 times mean s. At equal thickness use the derivative. Use a stable polynomial expression on each side of saturation. These two choices preserve the observed change but can assign it differently. Neither changes actual predictor outputs.

## Scores and decision

For each subset, input (open or gated), sensitivity choice and fit, report the means of C², S², 2CS and D². Also report the higher minus lower weight difference in every column. Compare the change in C² alone with the change in D². The primary question uses all 164, open coverage and segment gradients. A positive change in total with a nonpositive change in C² means that retaining terms involving S is necessary for the increase in this accounting. If C² also increases, the answer is no. Require both gradient choices to agree before describing that answer as insensitive to this choice.

Treat absolute differences ≤10⁻¹⁴ in mean squares as ties. Report each component, even if it exceeds the total or opposes its sign. Show whether the answers change with gating or omission. Do not turn these identities into a causal fraction, an intervention, a result on byte thresholds or evidence of visual improvement.

## Checks

Require agreement of both gradient identities with direct subtraction on each branch and both signed decompositions within 10⁻¹². Independently integrate the segment gradient with piecewise polynomial antiderivatives. Check coordinate gradients against the same integral along each axis at both endpoint values of the other coordinate. Exchange histories and schedules separately, checking signs. Verify squared closure and recovery of all-pair means from the omission and single pair to 10⁻¹⁴. Match the four earlier continuous input and gated RMS pairs from [stages.txt](../penalties/stages.txt) to 10⁻¹⁰. Stop interpretation on any discrepancy.

Run `python -B drift-terms/test_terms.py` to check the two identities on synthetic paths, including zero-length intervals, exact saturation, reversed paths and unequal masks. The checks require no storm records.
