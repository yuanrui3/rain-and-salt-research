# What a gap between schedules can tell us

This is an algebraic check for the [recording schedule comparison](VisitPlan.md). It neither changes the decision nor adds another test on the stamp.

## Two zeros that follow from the predictor

Let a record take a predictor and an input map to a displayed map and a new predictor. Assume deterministic arithmetic, shared initialization and no dependence on unrecorded clock state. Compare Early and Late within one branch at a time.

* Independent ignores its previous predictor, so identical inputs give identical displays.
* Preview has the same predictor after the first observation in both schedules. Its second record displays a map but leaves the predictor unchanged. The two third inputs coincide, so both displayed maps and both new predictors coincide. This argument repeats for every subsequent shared observation.
* Clear forces both the displayed chart and the predictor to zero on an exactly vertical input. That gives a common state even if previous records differed. The statement holds separately on each branch and requires exact equality with the pole.

An observed gap in the first two controls at a shared time would therefore challenge the implementation or its assumptions. A zero gap in Commit has no converse. Different predictors can lead to the same reconstruction, and even two different reconstructions can yield the same signed difference.

## What one can infer without an uncompressed map

Write A and B for the two decoded signed response fields, each the stamped normal minus the omitted normal. Let R be the common reference response. Use the RMS norm over sites, including all three components at each site. Set G = ‖A − B‖, D₁ = ‖A − R‖ and D₂ = ‖B − R‖. Applying the parallelogram identity across schedules gives

> (D₁² + D₂²)/2 = ‖(A + B)/2 − R‖² + G²/4.

The reference cancels from G. At least one schedule must have response error at least G/2 against **any single common reference**. Equality in the two-schedule RMS bound holds at R = (A+B)/2. Agreement alone gives no useful upper bound on that shared error. This is the [same geometric identity](PairPlan.md) used across branches, now applied to the two decoded responses. It does not assume that averaging normals produces another unit normal.

The branch distances also constrain G. Let u and v be the Early minus Late normal fields on the omitted and stamped branches. If U = ‖u‖ and V = ‖v‖, the triangle inequalities give

> |U − V| ≤ G = ‖v − u‖ ≤ U + V.

When u and v match, the two branch errors cancel exactly. Opposite changes attain the upper bound. These are statements about Euclidean vectors at registered sites. They do not imply a visible difference or a change in the simulated material.

Run `python hodge/test_visit_identity.py` for constructed unit-normal examples and unrelated random maps. The checks include both bounds at equality and a shared error with zero gap.
