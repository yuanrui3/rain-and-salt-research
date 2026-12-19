# If the packed contrast stays fixed, should the material contrast stay fixed?

## Fixed comparison before scoring

Isolate the second transform in the [history comparison](Path.md). The earlier finite test concerned the map **into** frost codes. Here take packed frost as given. Use the analytic material, the existing trained neural material, its frozen internal state (0.5) with the true outside multiplier, and the base material. Fix coverage to one everywhere. Use phase zero and the 16 centres of a 4 × 4 grid in UV space, as in the [acquisition check](../acquisition/Plan.md). No fit, tuning, weather data, reserved examples or empirical sampling weights.

Evaluate all integer codes 0 through 217 inclusive, divided by 255. This includes the rounded maximum of the 0.85 envelope. One code applies to the whole patch in a branch. For every ordered quadruple (x,y,u,v) in range with v−u = y−x, include repetitions, either sign of the common schedule shift u−x = v−y and both history orders. For patch map F the signed drift is

    F(v) − F(u) − F(y) + F(x).

Report the count, pooled RMS and maximum patch RMS for roughness and for the tangent normal vector separately. Patch RMS divides the summed squared scalar or vector lengths by 16 before taking a square root. Each quadruple has the same weight. Also report both metrics on the **difference of signed drifts** between each candidate and the analytic target. Repeat the summaries for the subset with absolute common shift one code. A stability score alone may reward eliminating a correct change.

## Checks

Group by common shift and compare all increments. Separately group by the diagonal sum x+v = y+u. Verify total count, mean square and maximum squared distance by this second construction. Check single-code shifts separately by direct differences. Use an independent scalar material implementation to check every site and code. Verify zero on affine scalar and vector controls and check the base and frozen roughness nulls. Require absolute agreement within 1e−10. Retain all failures. Do not interpret worst cases as observed storm effects, normal vector differences as angles or the analytic target as real ice.

## Why the one-code subset is informative

Let Δᵢ = F(i+1) − F(i). When both starting codes increase by one, the drift is Δᵧ − Δₓ. It vanishes on every such pair exactly when all first differences are identical. Summing those differences then makes the material affine on the integer codes. Consequently a single-code test is sufficient to detect any departure from this property in exact arithmetic on a finite table. It does not characterize the magnitude of larger displacements.

For a positive shift k, each increment is a sum of k first differences. The triangle inequality bounds the maximum drift by k times the one-code diameter. A second bound uses the starting gap |y−x| instead of k, by exchanging the roles of history and schedule. The same argument holds for negative shifts after swapping schedules. Check the smaller bound on the maximum for each absolute shift, using that the starting gap is at most 217−k. A bound on the maximum need not describe the pooled RMS.
