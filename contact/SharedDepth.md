# When the signed film map is known but the material response is not

The [earlier argument about affine maps](../penalties/Curvature.md) allows arbitrary changes to the two inputs. The [two-zone examples](AppearanceResults.md) kept physical observations fixed but changed the signed film map. Here we ask a narrower question. **Given fixed starting films, final masks, both final totals and even the full signed film map, can hidden common drying still change the surface response?**

## A criterion for the analytic roughness

Use the [piecewise uniform loss model](Zones.md) with any finite number of zones. All sites in a zone lose the same amount on both branches. Each final depth is clipped at zero. Work in one fixed mask region, a product of continuous intervals. Remove fixed coordinates. Suppose the available measurements in this region have the form c + Aℓ for the remaining losses ℓ. We ask if **every** pair of histories in the region with equal measurements has the same response. A particular measurement at an extreme could uniquely fix the losses even if the region fails this test.

For each free zone distinguish three kinds of sites.

1. **One wet branch.** Include this zone's coordinate row for both signed thickness and signed roughness.
2. **Two wet branches with different starting depths.** Include this zone's row for signed roughness alone.
3. **Two dry branches or identical wet depths.** Neither response needs a row.

A coordinate row is one at the zone's position and zero elsewhere. A target field is determined exactly if every included row belongs to the row span of A. Repeated rows have no effect. To grant the observer the full signed thickness field, append its required rows to A before testing roughness.

**Proof.** The [thickness criterion](../Appendices.md#which-parts-of-a-changing-film-do-the-measurements-identify) follows because the signed depth changes with loss precisely in case 1. In that case [roughness increases strictly with wet depth](RoughnessBound.md). In case 3 both signed responses vanish.

For case 2 write the two remaining depths as z and z+d in increasing order, with d positive and constant. Swapping the branches changes only the sign. On the physical range the analytic roughness formula reduces to an affine function plus

    0.1088 g(z),    g(z) = z tanh(k + 1.8 z).

The affine part contributes a constant to the difference. The function g(z+d)−g(z) cannot be constant on any open interval. If it were, its real analytic extension by this formula would be constant on the real line. Its limits at positive and negative infinity are d and −d respectively, since the error in tanh decays exponentially. Only the unclipped mathematical expression is extended. The physical material is evaluated exclusively within its allowed range.

If all required rows are in the span, equal observations fix every needed depth. Conversely, a missing row gives a null vector of A with a nonzero entry in that zone. Move a short distance in this direction from an interior point. All observations stay fixed while the relevant site traverses an interval on which its response cannot be constant. This proves the region criterion. It does not imply that every pair of different depths gives different roughness contrasts. Discrete losses, noisy observations and normals require separate checks.

## A constructive pair and a numerical check fixed before scoring

Use all 221 [registered sites at eight seconds](Plan.md) and the same analytic surface with seed 100. During the next four seconds set the loss below y = 0 to zero. For y ≥ 0 use two independently variable losses on x ≤ 0 and x > 0. This changes the grouping of sites relative to the earlier experiment. Use units of 1/256 mm. Compare (0, 9) with (8, 0), and check all points (8t, 9−9t) for t = j/16, j from 0 through 16. These are constructed histories, chosen by algebra before evaluating material changes.

Both branches stay wet in the upper zones. All losses along this path preserve the same total on each branch because 63 × 8 = 56 × 9. Their signed thickness field is constant everywhere. In the upper left contact area z+d ≤ 0.375 and d = 0.25. Differentiation gives

    g″(z) = 3.6 sech²(k + 1.8 z) [1 − 1.8 z tanh(k + 1.8 z)].

This is strictly positive throughout that range. Thus as t increases, the signed roughness response decreases strictly at every such site. This conclusion does not require evaluating the phases.

Check both masks, totals and all signed thickness values exactly with rational arithmetic. Cross-check the reconstructed films and analytic material against a separate vector calculation at every site within 1e−12 absolute. Require zero change outside the upper contact area. For all 16 increments report the smallest signed decrease in the upper left contact area. A nonpositive decrease there contradicts the predicted strict decrease and requires investigation. Record any positive decrease at or below 1e−12 as numerically unresolved. Make no monotonicity prediction for the right side.

For the two endpoint histories report all-site RMS separation in signed roughness and normal vectors and half of each as a lower bound for one shared prediction. Count a channel as numerically separated only above 1e−12 RMS. Use the linear base material and two copies of the first endpoint as zero controls with absolute tolerance 1e−12. Verify independently by summing squared component differences over sites. With one exact wet depth in either upper zone the two totals plus that reading should identify both losses. Also check the row criterion on the original eight mask regions with the original five measurement choices, retaining all outcomes. Report three decisions per region and measurement choice, for signed depth, signed roughness and signed roughness given signed depth. Check that the first agrees with the existing physical bounds.

This test isolates a possible failure of saving only an action difference. It makes no claim about typical weather, visible pixels or the optimal representation for a game.
