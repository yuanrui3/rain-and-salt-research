# Can a change in the preceding light overturn the value of an arrival reading?

## Scope fixed before combining frames

The previous [instantaneous lighting scores](../sensitivity/Lighting.md) are known. A four-bit arrival frost measurement helped predict how reversing the weather changed the response to defrost. The ranking of the table and neural materials was less stable. A [separate example](README.md) showed that a common history weight can reverse a material ranking for invented normals. Here we ask whether either conclusion survives a temporal blend on the existing windshield predictions.

Use only the 512 previously analyzed synthetic training nights, the same four whole-night folds, all 64 registered sites and both 2 and 10 second replays. Reuse [the exact forecast, lighting and material definitions](../sensitivity/Transfer.md). Reproduce their instantaneous interaction MAEs before interpreting a result. Do not change models, fit to blended targets, optimize an engine setting or generate held-out groups. This descriptive sensitivity analysis cannot establish transfer or perceptibility.

## Fixed contrasts

For each replay and each light group (eight in plane, four outside), take the signed defrost-minus-parked effect after 180 seconds for wet-first minus cold-first. For each light subtract the corresponding signed interaction in the analytic material at replay states. Preserve these signed residuals before averaging or taking magnitudes.

Use two families of comparisons. Define the score gap as first MAE minus second MAE, so negative favors the first.

1. Compare Combined with WeatherFlag separately for the analytic, table and neural materials. This gives 12 forecast comparisons.
2. Compare table with neural separately for Replay, WeatherFlag and Combined states. This gives 12 material comparisons.

The only outcome is the error in the shaded **interaction**. Do not infer endpoint behavior. Score lights, sites and nights with equal weight within a cell.

## Balanced light histories

For each current direction i, choose a distinct predecessor π(i) in its own group. Each predecessor occurs exactly once. Use all derangements, including disconnected cycles, with a fresh two-frame sequence for each edge. One assignment and one weight apply to all nights, probes, histories, actions and renderers in a comparison. There is no light choice per site. These are controlled pairs, not necessarily a continuous camera path.

For the signed residual e under each light, the score is

    F(π,w) = mean |(1−w)eᵢ + w eπ(i)|.

This follows by linearity of the matched blend and the four-way contrast. It would fail for independently adaptive weights. At w = 0 the order is irrelevant. Exchanging the two frames sends π to its inverse and w to 1−w, so the set of possible gaps on [0,1] is covered by [0,1/2].

## Decisions and reporting

Use weights k/64 for k = 0 through 32. Report each cell's raw gap, minimum and maximum sampled gap over assignments and weights, and continuous outer bounds below. Use 10⁻¹⁰ as a numerical guard, not a perceptual threshold. Report a raw tie within the guard separately. For a strict raw result, record a sampled reversal only if a gap exceeds the guard in the opposite direction. Give the earliest sampled weight with such a reversal and the first predecessor tuple in lexicographic order at that weight, numbered from zero within each group. A strict continuous bound on the original side throughout supports a robust ranking within this design. Otherwise a cell with no sampled reversal remains unresolved. Preserve every inconclusive and negative cell. A family-wide claim requires all 12 original signs to survive.

## Continuous outer bounds

For one assignment write A and B for its two MAEs. Each is a convex function of w because every residual is affine before taking its absolute value. On interval k let L be linear interpolation of one MAE F. For fraction t of the interval, extrapolating the adjacent secants from the left and right gives

    0 ≤ L(t) − F(t) ≤ min(t Δ²Fₖ, (1−t) Δ²Fₖ₊₁)
                     ≤ max(Δ²Fₖ, Δ²Fₖ₊₁)/2.

Here Δ²Fₖ = Fₖ₋₁ − 2Fₖ + Fₖ₊₁. Evaluate k = −1 and 33 only for the extra secants. These values continue the absolute affine formula mathematically. They are excluded from the sampled extrema. Reject second differences below −10⁻¹². Clamp smaller numerical violations to zero before bounding. To bound A−B subtract A's allowance from the smaller endpoint gap and add B's allowance to the larger. Take extrema over intervals and assignments. These are numerical bounds with a decision guard, not interval arithmetic certificates.

## Independent checks

- Enumerate 14,833 and 9 derangements. Check counts, inversion, constant light, a common black predecessor and an exact reference. At fixed weights 0, 1/4 and 1/2 verify the extrema independently by subset assignment dynamic programming.
- At weight 1/4 with the cyclic next light, blend before taking the four signed terms independently on all branches. Require agreement with the residual formula. Check the reverse assignment at 3/4. Verify the full previous interaction table for the unfiltered limit. Require agreement to 10⁻¹⁰.
- Test the bounds on rational fixtures with interior sign changes, ties and a narrow reversal missed by the sampled grid. Directly evaluate every reported reversal witness. Any failed check suspends interpretation. Do not alter the grid or tolerance in response to a result.
