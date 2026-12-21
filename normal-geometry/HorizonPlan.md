# Can one compression decision work for every lighting hemisphere?

## Scope and fixed comparison

The [normal-only refinement](../hodge/RefineResults.md) chose palette indices using a filtered normal difference. The earlier lighting scores used twelve particular lamps and included gloss. Here we ask a different question. For a shared white directional lamp drawn uniformly on any hemisphere, does the new stream reduce the mean squared error in the signed diffuse response to a mark? Can a calculation using no directional search establish the comparison?

Publish before evaluating the following scores. Reuse only the analytic stamp at eight seconds at the original block placement (0,0). Keep the fixed Original and Area codes from the [refinement protocol](../hodge/RefinePlan.md), including scales, endpoints and padded selectors. Verify 672 bytes each, decoder agreement, changed selector count and the original point and 5 mm geometric scores. Use the same 165 interior centres and 221 sites. No training or tuning. These are previously inspected inputs.

Each site uses the decoded marked and omitted normals followed by the original marked and omitted normals with signs (+1,−1,−1,+1). Normalize each vector and use the same clamped cosine in the same frame throughout. At 5 mm multiply the signs by the corresponding nine bilinear averaging weights, preserving the shared lamp across all normals. Average the signed response error spatially before squaring. Average the squared errors equally over centres and uniformly in solid angle over the hemisphere. No moving frame, occlusion, specular term, albedo or viewer. The lamp distribution has one common axis h over the patch.

## Two bounds

Write X and Y for Area and Original response errors. For any signed list Z, let D be its weighted normal sum, A its sum of weighted absolute dot products and S its full-sphere mean square. Put L = ‖D‖²/3 and E = 4S − L. Thus E is the full-sphere mean of A². Use the [angular formula](Horizon.md) separately per centre. These are deterministic integrals under the stated lighting law.

For each centre write the gap as Q_X(h) − Q_Y(h) with full-sphere value Δ = S_X − S_Y. Its absolute departure from Δ has two upper bounds.

    B₁ = (√(L_X E_X) + √(L_Y E_Y)) / 2
    B₂ = (√(L_U E_V) + √(L_V E_U)) / 4
    U = X − Y,   V = X + Y.

The first follows by the triangle inequality. For the second, the difference of squares in the integrand factors as UV. Its odd part is [(ℓ·D_U)A_V + (ℓ·D_V)A_U]/4. Multiply by sign(h·ℓ) and apply Cauchy–Schwarz separately to the two products. Both bounds hold simultaneously at every h. If the two streams are identical, B₂ is zero even when B₁ is positive.

## Decision frozen before measurement

Take the mean of Δ + min(B₁,B₂) across centres. The primary test requires this upper bound at 5 mm to be below −10⁻¹² in mean square units. Report the mean lower bound analogously. A bound crossing zero is inconclusive about a physical reversal and fails the test of this sufficient condition. A positive lower bound above 10⁻¹² establishes a loss under the same numerical standard. Report both bounds individually as well. No search over filters or placements.

As secondary diagnostics repeat at centre sampling and give the actual mean squared differences at ±x, ±y and ±z at both scales. Report each direction with the same 10⁻¹² tie tolerance. Two strict opposite signs demonstrate a reversal. Agreement at six axes alone does not imply agreement elsewhere. These diagnostics cannot rescue the primary decision.

## Verification

Use a scalar angular calculation and independent full-sphere products via the two opposite spherical polygons in [hemisphere.py](hemisphere.py). Cache repeated pairs. Compare both paths on all centres, verify the six axial scores by polygon integration, and check the identity for opposite hemispheres. Compare L to a direct spatial average of the normal differences. Confirm the 5 mm weights independently as the tensor product of (1,14,1)/16. Keep positive, zero and negative gaps. Use normalized inputs, compensated sums and exact grouping of duplicates. Do not silently discard close distinct normals. If polygon directions cannot be evaluated reliably, mark the check unresolved.

Require agreement to 10⁻¹³ absolute for mean squares and to 10⁻¹² for each reported bound, with identical classifications. Evaluate near-zero even energies with higher precision if needed. Withhold the numerical conclusion on unresolved disagreement or invalid negative energy. All numerical decisions concern this CPU replay. The inequalities are exact in real arithmetic, while the empirical bounds are numerical estimates. No claim concerns perceived quality, all individual lamps or real-time speed.

Run `python -B normal-geometry/test_horizon.py` and `python -B normal-geometry/test_horizon_gap.py` on constructed fixtures before scoring.
