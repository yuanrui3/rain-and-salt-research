# Stable continuation for the two remaining outputs

Under the [six-time assumptions](Memory.md), the smallest possible saved-state gains for groundwater and cumulative release are **0.94261806** and **0.02532189** respectively, rounded to eight places. This is within the affine class with exact global cubic recovery and nonnegative effective sample coefficients. The continuation can use the known initial state. It does not have to be an additive physical restart.

Use the coordinate z and cubic g from the soil argument. Let m and d be the vectors of forcing responses to g by noon and midnight. Define a and b analogously for the quadratic z(2z−1), which equals one at midnight and zero at noon and 18 h. Indices 1, 2 and 3 denote soil, groundwater and release. A row w on the three noon estimates must satisfy

    m·w = dᵢ
    a·w ≤ bᵢ

The slack in the second line is exactly the direct weight on the last reading. Using only the first saved component at gain dᵢ/m₁ violates that inequality for both remaining outputs.

Set D = a₁m₂ − a₂m₁. Take α = (a₁−a₂)/D and β = (m₁−m₂)/D. The vector αm − βa has first two coordinates exactly one. Its third is between zero and 0.01. Since β is positive, every feasible row satisfies

    sum of absolute coefficients ≥ (αm − βa)·w ≥ αdᵢ − βbᵢ.

For equality set the third coefficient to zero and satisfy both constraints with equality. This gives w₁ = (bᵢm₂−a₂dᵢ)/D and w₂ = (a₁dᵢ−bᵢm₁)/D. Both are positive. For each remaining afternoon cardinal quadratic, subtract the weighted morning response from the full response. These direct coefficients at noon and 18 h are both positive. The midnight reading receives zero weight for these two components. As in the soil argument, subtract the known homogeneous morning response before applying w and add the known full-day homogeneous response. The cardinals together with g span the cubics. Combining these rows with the stable soil rule therefore preserves the sample-error guarantee component by component.

[Interval arithmetic](check_dual.py) checks the determinant sign, dual feasibility, positive candidate coefficients and gain rounding. The morning weights are positive by the [clock calculation](Clock.md). This bound concerns additional independent errors in the three saved estimates, with all readings fixed. It does not guarantee conservation for corrupted saves or exactness for separate morning and afternoon storms.
