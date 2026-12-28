# Does an opposed pair help when alignment can drift?

This follow-up uses only the synthetic inputs of [the single view calculation](ContactProjection.md). We have seen that calculation. Freeze the following test before computing pair fits. Use millimetres, focal length 1920 pixels, stationary anchors at −100, 50 and 100 and a target at zero displaced down by exactly 0.209903. Mirror the oblique view across the vertical axis. Preserve horizontal orientation. For signs j = ±1 use the projection

    u = 1920 [c(X+q) + j s h] / [D − j s(X+q) + c h].

Here q is lateral translation and h is downward translation. The displaced scene uses q=0, h=0 at anchors and h=0.209903 at the target. In a flat alternative every feature in a view shares q and h. Allow |q| ≤ 1 mm and |h| ≤ H. Angles, intrinsics and baselines are exact. These bounds apply to the relative alignment of hypotheses, not separate pose errors for both. An observation may depart by e pixels per coordinate in either hypothesis. Equality is overlap.

At D in {500,1500,5000}, (s,c) in {(3/5,4/5),(4/5,3/5)}, e in {0,1/64,1/16,1/4} and H in {0,0.025,0.050,0.250}, record overlap for a single positive view, a repeated positive view with shared pose, an opposed pair with independent poses and an opposed pair with one shared pose. Report the minimum feasible H for the last comparison over [0,0.250] or infeasibility. Report all rows and summarize differences, including failures to improve. No empirical frequencies or optimal camera claims.

Use exact rational half-plane intersections, check witnesses against original projections and separately verify the shared-pose threshold analytically from symmetry and the anchor bounds. Include a zero displacement, equality at a nonzero minimum H, a strict failure just below that boundary, and a control with zero reading error. Require positive depths and in-range horizontal coordinates (±1920) throughout. Do not infer a physical recovery, reliable correspondence, an engine measurement or human visibility.
