# A stronger bound for the average over lamps

This derivation uses the [same camera-independent lamp cone](OffsetLightPlan.md) and [slope domain](OffsetSlopePlan.md). It concerns the light average only. It does not change the planned comparisons or evaluate additional widths on fitted surfaces.

The earlier worst-case estimate controls every lamp separately. For the root mean square over the cone write ‖v‖_L² = a(v_x²+v_y²)+b v_z². Here b > a > 0. At slope s, write u = ‖s‖² and n = (s,1)/√(1+u). Every tangent vector w at n satisfies

    |w_z|² ≤ (1 − n_z²) ‖w‖² = u/(1+u) ‖w‖².

This follows by projecting the vertical axis onto the tangent plane. The derivative of the lift followed by normalization in a slope direction h has ordinary norm at most ‖h‖/√(1+u). In the lamp norm its squared magnitude is therefore at most

    F(u) ‖h‖²,    F(u) = (a + b u)/(1+u)².

Along any segment in the slope square, 0 ≤ u ≤ 1/8. The derivative of F has sign b − 2a − b u, positive throughout this interval. Integrating the derivative of the normalized direction along the segment gives a Lipschitz factor √F(1/8). Combining the four branches by the triangle inequality gives the following bound for the diffuse RMS error at each site and hence across sites.

    RMS error ≤ √F(1/8) √2 / (2 M).

All directions along these segments face every lamp, since (1 − √(1/8))/√(2(1+1/8)) > 0. The same reasoning would also bound the difference of clamped branch responses by contraction. The estimate is conservative because the largest derivative of normalization and largest tangent projection need not occur in the same direction.

At ten bits per slope, M = 511. The bound is below 0.00059, smaller than both [previous neural RMS signals](OffsetLightResults.md). At nine bits it exceeds both, giving no decision. This certifies a sufficient payload of twenty tightly packed bits for that signal comparison under exact arithmetic. It gives neither a lower bound on required precision nor a recommendation about GPU texture layouts. No ten-bit fitted output is needed for this inequality.

Run `python contact/test_slope_cone_bound.py` to check the constants and compare the local derivative against an independent matrix calculation on a grid.
