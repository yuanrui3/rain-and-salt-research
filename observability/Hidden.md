# Can a missing reference reverse a material ranking?

A [four-cell comparison](Quartet.md) with a missing observation has no measured interaction at that site. We can still ask a conditional question. If both models produce all four registered predictions, which rankings remain possible over a specified set of missing references? This is a sensitivity check. It never fills in missing pixels or changes the complete-case score.

## Compare the same unknown surface against both methods

Use one fixed world frame per site, with the geometric normal along positive z. Let p and q be two predicted vector interactions with signs (−1,+1,+1,−1) in the recorded order. Their differences need not have unit length. Let r be the true interaction. For squared vector loss, subtracting the two errors eliminates the quadratic term in the unknown truth.

    ‖p − r‖² − ‖q − r‖² = ‖p‖² − ‖q‖² − 2 (p − q) · r

Use fixed nonnegative site weights summing to one. Expand each interaction as the signed sum of its four reference values. Collect all known terms into a constant. For an unknown reference with ID u, sum the vectors −2 w s (p − q) over its occurrences, where s is the sign of the occurrence. Call that coefficient cᵤ. A shared ID requires an independent guarantee of identical reference values expressed in a common frame. Equality of site alone never proves that different histories or schedules have the same reference. Do not link values after seeing which ranking wins.

Assume each unresolved shading normal can be any unit vector with z ≥ h, for a specified h in [0,1]. For a coefficient c, the largest possible contribution is zero for c = 0. Otherwise it is

    H(c) = ‖c‖                                         if c_z ≥ h ‖c‖
           h c_z + √(1 − h²) √(c_x² + c_y²)          otherwise.

In the first case the unrestricted maximizer c/‖c‖ satisfies the cap. Otherwise, at each fixed z align the tangent component with the tangent part of c. The resulting function decreases beyond the unconstrained maximum, so the best admissible height is h. This also covers a purely negative vertical coefficient. The minimum is −H(−c). For a scalar roughness known only to lie in [a,b], use the smaller and larger of ca and cb instead.

Add the minima and maxima to the constant. The endpoints are attainable if distinct IDs can vary independently in their declared sets. Other physical coupling makes this an outer bound. A strictly negative upper endpoint certifies lower squared loss for p under the declared uncertainty. If both signs are attainable, the missing evidence prevents a robust choice. An attainable zero endpoint permits a tie. These are conditional statements about material properties, without any assertion about radiance or what a player perceives.

## What could go wrong

If every unobserved occurrence is given its own normal, the interval may be too wide. For instance, in one interaction let the known middle cells match and the two negative cells be unknown. They add with the same sign. By contrast, unknown cells 1 and 3 cancel exactly if an external control guarantees that the reference is invariant to update timing for that history. Imposing that constraint on a study whose aim is to measure reference drift would assume the conclusion. Use the independent case by default. Never infer a normal from a single missing or dark image measurement.

## One constructed comparison

Take p = (1,0,0) and q = (0,0,0). Both are possible interactions of unit vectors. In p the first and third normals have x components −1/2 and +1/2, equal positive z components and zero y. The two remaining predictions agree. Let all four predictions in q agree. Set the known reference normals in cells 2 and 4 to (0,0,1) so they cancel. For the missing cells 1 and 3 assume independent cap constraints.

The loss difference is 1 − 2(r₃ₓ − r₁ₓ), writing rᵢₓ for the x component of the reference normal in cell i. Its range is 1 ± 4√(1 − h²). At h = 0.6 this spans −2.2 to 4.2. The ranking can reverse. At h = √15/4 the lower endpoint is zero. A stricter reference constraint makes q preferable for every allowed completion. Changing h here only restricts possible reference values. It does not change the predictions. If a control instead guarantees identical missing normals, the difference is exactly 1 regardless of h.

Run `python observability/hidden.py`. The [check](hidden.py) constructs the extremizing normals, evaluates the original two squared errors separately, tests both sides of the critical height and checks 28,512 sampled inequalities. The analytic argument gives the full bound. No material model was trained or evaluated on images.
