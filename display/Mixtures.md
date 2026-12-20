# Can a different lighting history at each site erase the forecast advantage?

The [balanced comparison](Order.md) reused one lighting assignment and one blend weight across the entire test. Its forecast advantage survived every allowed assignment. Six material rankings reversed. Those outcomes are known. This follow-up removes three restrictions at once. Each site on each night may use its own mixture, there is no requirement to use lights equally and any number of earlier frames may contribute. We ask whether the **average signed score gap** still has a determined sign. These are worst cases over a mathematical model. There is no assumption that a particular camera can realize them.

## Frozen inputs and scope

Keep all 24 cells, the 512 training nights, 64 sites, replay labels, folds, forecast and material fits, two disjoint light groups, four-branch signed interaction, comparison order and numerical guard of the [balanced design](Balanced.md). Do not combine the two groups or inspect additional data. Repeat the instantaneous scores to within 10⁻¹⁰. Also check that each new attainable interval contains the previous **sampled** extrema to that tolerance. The older outer bounds need not be attainable.

A site has a fixed state in each branch across all frames being mixed. For a given night and site choose any nonnegative vector p summing to one over that cell's light group. Use the same p for all four branches and both candidates and reference at that site. This assumes matched linear processing. It permits a different p for every night and site. There is no tone mapping, visibility change, camera motion or surface evolution within a blend.

## Exact local range

Let a and b be vectors of signed interaction errors by light, first and second method respectively. Score the site by

    g(p) = |p · a| − |p · b|.

For the maximum, write the first absolute value as the maximum over signs s of s times its argument. For fixed s, on either side of p · b = 0 the objective is linear. A linear function on a simplex cut by one half-space attains its maximum at an original corner or an edge cut. Indeed, a point on the cut with three positive weights admits a nonzero two-sided perturbation preserving their sum and p · b, so cannot be a vertex. A point strictly off the cut with two positive weights is likewise not a vertex.

Thus evaluate every pure light and every pair i,j with opposite signs of b. At a crossing the weight on i is bⱼ/(bⱼ−bᵢ). A zero endpoint is already a pure light. Obtain the minimum by interchanging a and b and negating. The global extrema are the means of the local extrema because each site can choose independently. The construction permits ties. No claim of novelty is made for this elementary optimization.

## Independent upper check

For each s and any t between −1 and 1,

    s(p · a) − |p · b| ≤ maxᵢ(s aᵢ − t bᵢ).

Use a second implementation to minimize the right side by intersecting lines or finding a subgradient sign change. Equality is attainable. At an interior minimum, active lines have slopes bracketing zero, so their mixture cancels b. At the left endpoint an active line has nonnegative slope and thus bᵢ ≤ 0. At the right endpoint the reverse holds. In each case the chosen mixture makes t(p · b) equal |p · b|. Maximize the checked values over s. Verify both extrema before averaging, within 10⁻¹⁰, on every site.

## Sensitivity to different branch weights

A common p may be unrealistic if accumulation changes after defrost. For each branch let the weights differ from that site's common p by at most δ in total variation (half the sum of absolute differences). Within a branch continue using identical weights for both candidates and the reference. Each branch's error changes by at most δ times its range across lights, because moving δ probability mass changes a mean by at most that amount times the range. The absolute value is 1-Lipschitz.

Report C, the mean over sites and nights of the sum of these ranges for both candidates and all four branches. Use branch prediction minus reference **before** the signed interaction. If the common-mixture upper gap U is below −ε then U + δC < −ε suffices to preserve a first-method win. Use L − δC > ε for a second-method win. Here ε = 10⁻¹⁰. Report the boundary distance from the guard divided by C, capped at one, with one for zero C and a strict initial margin. State the guarantee for δ strictly below that distance. This is a sufficient bound, not the first attainable reversal. Do not assign a physical value to δ.

## Outputs and falsification

For each cell report instantaneous gap, local-mixture lower and upper means, C and the sufficient distance above. A raw tie within ε remains a separate category. For a strict raw ranking report robust only if the entire interval stays strictly on the same side beyond ε. Report a reversal only if the opposite endpoint passes ε on the other side. Otherwise report unresolved. Assign zero distance to every nonrobust case. Do not use relative error or tune a threshold.

Verify the construction on exact small examples including a reversal missed by all pure lights, identical methods, zero denominators, repeated lights, exchanging candidates and jointly permuting the light labels. Reconstruct both optimizing mixtures, check nonnegativity and normalization and rescore the four original branch images before differencing. Compare the dual calculation, the 36 prior instantaneous errors and the prior sampled extrema. Stop on any discrepancy. Keep negative results. No empirical frequency, independent material measurement or engine quality claim follows.
