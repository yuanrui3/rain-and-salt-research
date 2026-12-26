# When the midpoint is too cautious

Suppose one saved interval spans a change. In the first 99% of the interval the target roughness is 0.2. In the last 1% it is 0.6. The midpoint prediction 0.4 makes the same 0.2 error at both targets. That is the best possible worst error for this change alone.

Now suppose a different pair of targets already forces a global error of 0.3. We can use that same allowance here. Predicting 0.3 makes errors 0.1 and 0.3, so mean squared error falls from 0.04 to 0.0108 without raising the global maximum. This distinction matters if a player can return at many sites and times.

## Which probabilities?

Use uniform length in the [initial heat interval](../endpoint-replay/Plan.md), independently for each weather branch. An interval [l,r] contains at most one change per forecast and observation. For a change at x the lower-heat target has weight p = (x−l)/(r−l) and the other has weight 1−p. Interval endpoints have zero measure. These are mathematical weights. They are not estimates of when people actually save or return.

A pair of rendered endpoints alone does not reveal p. Two histories with the same endpoints can change at different positions. The calculations below give a benchmark that also knows the transition locations. It would be misleading to count it as an equally cheap decoder.

## Scalar roughness

Let a and b denote the two targets at one site, and R the allowed absolute error for this channel. Minimize

    p(w−a)² + (1−p)(w−b)²

subject to w in [0,1] and within R of each target. Completing the square puts the optimum at the weighted mean clipped to the intersection of those three intervals. The intersection exists when R is at least half the absolute gap.

## Oriented unit normals

Write u and v for the two directions, with angle θ. The objective is the weighted mean of squared Euclidean chords. Because the output w has unit length, minimizing that objective maximizes its dot product with p u + (1−p) v. With no cap, choose the normalized weighted sum.

For a chord cap R, the angular allowance is α = 2 asin(R/2). On the shorter great-circle arc, measure angle from u. The admissible part of the arc is

    [max(0, θ−α), min(θ, α)].

Choose the weighted-sum direction and clip its angle to this interval. To see why an off-arc output cannot help, let its angular distances be s and t. The spherical triangle inequality gives θ ≤ s+t. A point on the shorter arc at angle max(0,θ−t) from u has neither distance larger. Squared chord increases with angle on [0,π]. On the arc the dot product is proportional to the cosine of the deviation from the weighted-sum direction. Clipping therefore gives an optimum. At antipodes choose a fixed perpendicular to specify the arc. For equal weights at antipodes every feasible direction has the same cost.

## One global constraint

Choose R separately for the two channels. For each channel use the largest local two-target radius over all three forecasts, observations, sites and records. At least one pair requires that full radius, but other pairs can have slack. The expected loss is a sum across the same indices and each pointwise constraint is independent. Minimizing each term under the shared cap minimizes the total in the class of unrestricted, sitewise display predictions. It does not yield a consistent physical state or guarantee continuity in time.

For a fixed partition, any capped optimum must lie between the unconstrained mean-risk optimum and the midpoint in expected loss. If neither transition position nor a credible distribution is available, the symmetric midpoint still has the advantage of a local worst-case guarantee.

## What an extra bit can and cannot guarantee

Let Lₚ(w) be the weighted squared error at one site. Let wₚ minimize it under cap R and let wᵩ minimize the same problem with rounded probability q. For any feasible w, both squared endpoint errors lie between zero and R². Consequently

    |Lₚ(w) − Lᵩ(w)| ≤ |p−q| R².

Insert Lᵩ(wᵩ) and Lᵩ(wₚ) into the difference between the two risks at p. The middle difference is nonpositive by optimality at q. The other two are bounded as above, hence

    0 ≤ Lₚ(wᵩ) − Lₚ(wₚ) ≤ 2 |p−q| R².

For b bits and inclusive uniform quantization this is at most R²/(2ᵇ−1). The bound controls regret relative to the oracle. It does not ensure that the finite prediction always improves on the midpoint.

Consider the same 0.2 and 0.6 targets with a cap of 0.3. If their probabilities are equal, the exact mean is 0.4 with loss 0.04. One bit rounds the lower-target probability up to 1. The clipped prediction is 0.3 and the loss becomes 0.05. For the earlier 99% example the very same one-bit prediction is optimal. The difference comes from where each transition lies within the saved interval.

For roughness we can sharpen the bound. The unconstrained predictions differ by (p−q)(a−b). Their projections onto the feasible interval are nonexpansive. Expanding both squared losses about the unrounded mean, and using the projection inequality at the rounded mean, bounds regret by (p−q)²(a−b)². This sharper bound is a check on the scalar calculation. It does not apply automatically to the curved normal constraint.

## A quadratic guarantee for oriented normals

Suppose θ < π. Put d = ‖u−v‖ and c = ‖u+v‖/2 = cos(θ/2), and let mᵩ = q u + (1−q) v. We can choose both predictions on the feasible shorter arc. Then

    Lₚ(wᵩ) − Lₚ(wₚ) ≤ (p−q)² d² / c.

To prove it, first note that the midpoint is feasible, so mᵩ·wᵩ ≥ c. Write z = wₚ − wᵩ. For small positive t, normalizing wᵩ + t z moves along the feasible arc toward wₚ. Since wᵩ maximizes the dot product with mᵩ, the one-sided derivative gives

    mᵩ·z ≤ (mᵩ·wᵩ)(wᵩ·z) ≤ −c ‖z‖²/2.

Here wᵩ·z = −‖z‖²/2 since the two directions are unit vectors. Substituting into the exact excess loss yields

    2 mₚ·z ≤ 2 |p−q| d ‖z‖ − c ‖z‖² ≤ (p−q)² d² / c.

The bound is local to a pair and becomes loose near antipodes. At antipodes retain the earlier linear bound. For any cap below √2, c ≥ 1 − R²/2 because the midpoint meets the cap. A common bound can therefore use this denominator even without examining each orientation.

The coefficient cannot in general be lowered for fixed θ and a cap strictly above the midpoint radius. Set q = 1/2 and let p approach q. Both means are feasible for sufficiently small perturbations. The regret is then 2(√(c² + (p−q)² d²) − c). Its ratio to (p−q)² d² tends to 1/c for distinct targets. This limit describes a weight perturbation and does not require 1/2 to be a representable code.

## Relation to probability scoring

If the normal targets are perpendicular and the cap is inactive, use the targets as the first two axes. The reported direction then has coordinates (q, 1−q) normalized by their Euclidean length. The loss against either outcome is 2 minus twice the corresponding component. This is an affine rewrite of the [spherical score in Gneiting and Raftery, Example 2](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf#page=5).

More generally let F(p) be minus the best expected loss with a fixed cap. It is convex because it is the maximum of affine functions of p, one for each feasible prediction. If wᵩ is optimal at q, the negative loss of that fixed decision as a function of p supports F at q. Its slope gᵩ is the squared error to the second target minus the squared error to the first. Thus

    Lₚ(wᵩ) − Lₚ(wₚ) = F(p) − F(q) − (p−q)gᵩ.

This specializes the [binary regret identity in Reid and Williamson, section 4.4](https://jmlr.org/papers/volume12/reid11a/reid11a.pdf#page=19). Where the constraint clips an entire range of probabilities to one prediction, the divergence can vanish for two distinct probabilities. A better weight estimate need not improve that site. We use established scoring ideas to study a capped rendering problem and make no general novelty claim about the identity.
