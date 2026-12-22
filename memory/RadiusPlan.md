# How large is the penalty for requiring one frost pair?

The [midpoint test](ChordResults.md) found an exact obstruction on every eight-bit collision. Strict inequality alone is consistent with a negligible difference. We now bound the best attainable worst-case distance using a shared pair of continuous frost values. This is retrospective. Freeze the comparison before calculating any sizes on the published nights.

## Inputs and objective

Keep the same 512 training nights and the eight-bit collision rule. Use the two-second replay for the primary comparison and ten seconds separately. For each of the 121 colliding nights use the same 64 sites and analytic roughness, with the [same coordinate weights](ChordPlan.md). Keep every collision, including those with tiny differences. An oracle knows both targets and chooses the best common parked and idling frost levels separately for each night.

Write F(f) for the vector of frost and 64 roughness values divided by eight on the roughness coordinates only. For parked u and idling v, C = F(v) − F(u). With target vectors A and B, put m = (A+B)/2, d = (A−B)/2. Measure

    radius = min over [0,1]² of max(‖C−A‖, ‖C−B‖)
    excess = radius − ‖d‖.

The primary question is whether the **mean excess on the colliding nights** exceeds 0.0001 in this joint metric. This threshold sets a numerical scale only. A mean lower bound strictly above the threshold supports it. A mean upper bound at or below the threshold rejects it. Otherwise report unresolved. Also give mean baseline, mean interval endpoints and counts above, below or unresolved using the same rule. Do not average over noncollisions or pool the resolutions.

## A lower bound that keeps the shared pair constraint

Direct expansion gives the worst squared distance

    ‖d‖² + ‖C−m‖² + 2 |d·(C−m)|.

On a rectangle of (u,v) values with half widths a,b, evaluate F and its first derivative at each coordinate centre. Replace each F by its tangent. The linearized responses lie in a parallelogram. The nearest distance from m to this parallelogram can be computed by checking the four edges and the unconstrained least-squares solution if it is interior. Degeneracy is allowed. Alternatively use any separating unit vector q, including the normalized residual from an approximate nearest point. Its projection gives the rigorous geometric lower bound in exact arithmetic

    max(0, q·(C₀−m) − a |q·F′(u₀)| − b |q·F′(v₀)| − E).

The same projection with q = ±d/‖d‖ bounds the absolute inner product after multiplication by ‖d‖. A zero vector yields zero. Use both lower bounds in the expansion. Include the simpler bound from the frost component itself, whose Taylor remainder is zero.

For the roughness term c f tanh(h+1.8f), c = 0.1088. Its second derivative has magnitude at most c(3.6 + 6.48) < 1.1, since the derivative of tanh has magnitude at most one and its second derivative at most two. The 64 weights preserve that bound on the vector norm. Use E = 0.55(a²+b²).

## Fixed search and checks

Initialize the upper bound from both true endpoint pairs and their componentwise midpoint. Bisect the longest edge of the rectangle with lowest lower bound, choosing u on ties. Order equal bounds by insertion time and visit lower coordinates first. Evaluate each new centre and the clipped linear least-squares candidate as feasible upper bounds. Retain a global lower bound from every surviving rectangle. Prune only when a rectangle cannot improve the feasible answer. Stop at a radius interval width of 0.00001 or 4,096 bisections per night, whichever comes first. Keep all unfinished intervals in the mean. Use a 10⁻¹¹ numerical cushion outward on local distances and final radii. This is a floating-point check, not an arithmetic certificate.

Cross-check baseline distances directly and via the two target vectors. Re-evaluate every winning endpoint pair with the original material implementation and require agreement to 10⁻¹⁰. Test exact zero-loss and affine cases, degenerate target differences and sampled rectangle bounds on constructed curves. Verify the bound on the second derivative and the loss expansion independently. Any inconsistent bracket or failed check blocks interpretation. Reuse no held-out data. No claims concern neural materials, image error, visible differences or actual gameplay.
