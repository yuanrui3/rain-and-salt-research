# Can compressed normals preserve the weather-order result?

In the [contact comparison](../contact/OffsetFilterResults.md), limiting the range reduced diffuse contrast error. Does that transfer to the paper's much smaller schedule drift? This retrospective test reuses only previously inspected storms. Freeze before compressing any fitted storm normals.

## Fixed observations

Use [the original reconstruction](score.py) with both paths and the four comparisons in the [lamp study](LampPlan.md). Preserve the 164 storm pairs, four folds, all 16 sites, both weights and both frost precisions. Omit zero-based pair 30 only when scoring the two prespecified sensitivities. Keep every clear or unchanged site. Never fit on these outcomes.

Use raw binary64 vectors as supplied for encoding. Verify positive vertical components, absolute slopes ≤ 0.21 + 10⁻¹² and original unit lengths within 10⁻¹². Normalize the originals for the baseline response. Apply the three [two-byte encodings](../contact/OffsetFilterPlan.md) at each individual site before taking any contrast. S stores bounded slopes, X bounded transverse components and U full-range transverse components. No spatial filtering. Decode S by normalizing the vector with vertical component one. Recover positive z by the unit-length constraint for X and U. Check every code by independent integer arithmetic and every decoded direction with a second scalar implementation. Report any packed word disagreements between the two paths per arm, frost and format.

## Signal, accuracy and ranking

Use the [45-degree lamp cone](../contact/OffsetLightPlan.md) and unit diffuse response. For each pair and site define d as the first minus second minus third plus fourth direction in the original cell order. Apply this separately to continuous directions and reconstructed ones, yielding d and q. Compute RMS over lamp directions, sites and pairs for d, q and q−d. Use uniform solid angle, a shared lamp and equal weight per pair and site. Average squared projections before taking square roots. Require a strictly positive front-light margin above 10⁻¹². Verify each site's second moments and all aggregate scores to absolute tolerance 10⁻¹² by direct clamped branch shading at the eight prescribed lamps. Stop on failure.

Report for each arm and format how many pair-site records have nonzero continuous drift (Euclidean norm above 10⁻¹²) but decoded drift at most 10⁻¹², and the reverse. Include denominators. For each weight comparison report higher minus lower RMS for original and stored normals. Classify as increase above 10⁻¹⁰, decrease below −10⁻¹⁰ and tie otherwise. Compare before rounding and print RMS and gaps in millionths to six decimals.

Primary success requires S on all 164 pairs with eight-bit frost to preserve a strict increase at higher weight and have RMS error below the original RMS by more than 10⁻¹² in **both** arms. Report ranking and accuracy conditions separately. Retain X and U, the other three comparisons and both evaluator paths. Use the first path for decisions, report any disagreement, and never substitute a sensitivity for the primary. This test measures retention of simulated drift. It cannot establish accuracy against physical ice or visibility.

## Controls

Before scoring test invented directions with exact cancellation, sub-step drift hidden in one code, and a near-tie crossing that creates stored drift from a change smaller than tolerance. Check polarity reversal under schedule exchange. Run `python normal-geometry/test_storage.py`.
