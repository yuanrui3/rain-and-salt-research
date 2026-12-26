# Can a shared save retain a one-observation guarantee under three possible forecasts?

Freeze before computing either new branch or combining branch cuts. This is a constructed stress test following the inspected −3 °C study. No training, new empirical observations or held-out claims.

## Domain and timing

Initial heat H ranges over [0,1] mm ice equivalent with zero rime. Use the original two-hour cooling event, varying only air temperature across −2, −3 and −4 °C. The encoder knows the three possibilities but not which one happens. Sample the continuous solver at 0, 10, …, 7200 seconds, including both endpoints. The reference target is the sequence of [canonical byte symbols](../normal-geometry/EffectiveTracePlan.md) in each branch. These remove identical base and saturated inputs. Do not infer separation by the neural network on new inputs.

For air temperature −m, positive cooling magnitude a = (19.43+11m)/85, damping b = 41652/104650 and deposition D = 0.8 smoothstep(m/3). The smoothstep is 3x²−2x³ for x clipped to [0,1]. Relaxation remains 0.23 per hour. Liquid duration is T(H) = 3600 log(1+bH/a)/b seconds. For age u = max(0,t−T) in seconds the thickness is x = au/3600 and rime is D(1−exp(−0.23u/3600)). Round 255 smoothstep(x/1.25) and 255 × 0.85 × rime × smoothstep(x/1.6) half upward to coverage j and frost f. Return (0,0) if j ≤ 10 or f = 0 and (min(j,240),f) otherwise.

## Loss and information

Following the [two-byte layout](../normal-geometry/HeatReserve.md), reserve 20,289 of 65,536 codes for frozen states. The remaining 45,247 liquid codes must work without a saved forecast index. The realized forecast is supplied at decoding. Count mismatched timestamps in each branch. Use the maximum across branches, with no averaging over heat or weather. The primary question is whether a shared encoder can guarantee at most one mismatch when its decoder learns the branch and may choose a separate reachable representative for each branch. Compare with a decoder required to return one common heat, and a control that knows the realized branch before saving. Never select a record using the realized branch except in this informed control.

For radii 0, 1 and 2 report the numbers of records required by both reachable constructions and the lower bound for arbitrary decoder outputs. For each branch alone report the same lower bound and the reachable minimum. The informed control may reuse code indices, so take the maximum of branch minima. Report the first tested radius fitting each information setting, or none. An arbitrary-decoder guarantee is impossible if the lower bound exceeds the budget and is feasible if either shared construction fits. Report unresolved otherwise. Do not claim a lower bound for other heat domains or all possible weather.

## Ordered intervals and certificates

The distance between two ordered paths for one branch is the number of distinct observation indices changed on the intervening transitions for that branch. Each coordinate is monotone. A common representative covers a block at radius r exactly when both endpoints are within r in every branch. With separate representatives it suffices to find such a center independently for each branch, while the block of heat values mapped to a single code stays the same.

For the leftmost uncovered path i, in each branch find the rightmost path j within r of i. For separate centers take the minimum across branches of the farthest right endpoints reachable from each branch's own j. For a common center first take the minimum j, then find the farthest endpoint within r in every branch from that center. Repeat from the next uncovered path. These greedy counts are minimal in the respective reachable classes. Any center covering the first path cannot extend farther right, and all covered sets are intervals. For a lower bound select the first path and repeatedly the earliest later path more than 2r away in some branch. By monotonicity all selected pairs are separated, so the triangle inequality disallows sharing any code between them.

## Checks and stopping

Enclose all half-byte delays with rational monotone bisection to width 10⁻¹⁷ seconds or less using alternating exponential bounds. Map to initial heat with positive exponential bounds. Reject uncertain endpoints or cut order, refining through 10⁻²⁵ seconds and degree 48 before declaring unresolved. Merge only proven equalities. Cuts belong to the lower heat class. Record raw and grouped class counts for each branch, joint grouped count and any coincident changes. Recover the published −3 °C counts. Check rates against the original vector solver and each branch's raw transitions independently by packing interior representatives in bounded binary64 batches. Resolve near-half values at higher precision. Check the endpoints separately.

Recompute reachable counts by backwards dynamic programming on feasible block ends obtained from independent sliding-window counts. Check distances at all selected block boundaries and every packing gap, including failure at the first excluded neighbor. Stop on disagreement. Before scoring, exhaustively check small invented paths against direct set cover, including simultaneous changes, repeated coordinates and cases where one shared representative needs more codes than separate representatives. Table size, computation and visibility are excluded.

Run `python forecast-branch/test_cover.py` for the independent control suite. For a single-branch control, project onto that branch and discard empty projected transitions before solving. Retaining identical consecutive paths would not change the optimum.

## Why the dynamic program is independent

For each branch b, a sliding window gives the leftmost center L_b(k) compatible with right endpoint k and the rightmost center R_b(i) compatible with left endpoint i. For a block [i,k], separate centers exist precisely when L_b(k) ≤ R_b(i) for every b. A common center exists precisely when max_b L_b(k) ≤ min_b R_b(i). The inequalities follow because distances grow with interval inclusion. A center outside the block can be moved to the nearer endpoint without increasing any error within the block.

For each i find the last feasible right endpoint k using the above test. All endpoints from i to k are feasible. Enumerate this interval, then minimize one plus the cost of covering the suffix starting at k+1. For these reachable constructions each code covers an interval. The lower bound for arbitrary outputs uses only the triangle inequality. Assigning any overlaps to the earlier block therefore loses no solution. On invented examples also enumerate unions of decoder balls directly, with no assumption on how codes are assigned.
