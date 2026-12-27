# A peak-angle guarantee for pairs that fit

After [four motions missed the angle target](MotionTransfer.md), we reduced the slope interval from ±1/8 to ±15/128. The 46-bit transported pair still uses two 10-bit center slopes and two 13-bit tangent components. Each tile shares a 12-bit header across 16 pairs. **If the coordinates fit**, the maximum endpoint angle error is below 0.01° in real arithmetic. The narrower interval can reject inputs that the old one accepted. On the same training fields, [roughness](RoughPair.md) took another 22 bits per pair at the narrowest tested range.

All 40 previously inspected motion, policy and field combinations fit. The largest observed angle was 0.009413° rounded upward and relative drift stayed below 5.72%. Compared with the original transported result, chord jump RMS fell in 31 comparisons and rose in nine. Peaks fell in 25 and rose in seven, with eight unchanged at reported precision. Sixteen retained paths ended with a nonzero return discrepancy. This adjustment addresses endpoint accuracy. It does not ensure continuity.

## Bounding both errors

Use local coordinates in the frame decoded from the header. Both sides use that same orthogonal frame. Write p for the two center slopes, m for normalized (p,1), k for vertical, and v for the transported chord with zero last component. Define

    P = √2 (15/128), V = √2 / 32, Z = 1/√(1+P²)
    A = √(1+(P/(1+Z))²), B = 1/(1+Z) + P/(1+Z)².

The original and rounded slopes lie in the same box, as do the tangent components. Their respective error norms are at most P/1022 and V/8190. Along any segment of slopes, normalization has derivative norm at most one because the unnormalized vector has length at least one. Thus the midpoint change is at most the slope error.

Write H(m)=(m+k)/(1+m·k). Its last component is constant, the horizontal numerator has length at most P, and the denominator is at least 1+Z. Thus ‖H‖≤A and the quotient difference gives ‖ΔH‖≤B‖Δm‖. The transported-back chord is v−(v·m)H(m). For fixed v its change is at most V(A+PB)‖Δm‖, since |v·m|≤VP. Each endpoint is √(1−‖v‖²/4)m plus or minus half that chord.

For fixed midpoint, transport is an isometry on the tangent plane. Differentiating this endpoint with respect to v gives an orthogonal sum of the radial and tangent changes. The operator norm is bounded by 1/(2√(1−V²/4)). Change one input at a time and add the two bounds. The Euclidean endpoint error is at most

    E = (1 + V(A+PB)/2) P/1022 + V/(8190 × 2√(1−V²/4)).

The angle is at most 2 asin(E/2), about 0.0096704° rounded upward. An [exact rational comparison](test_slope_bound.py) verifies E below the chord for 0.01°. The [boundary checks](slope_bound.py) cover [194,481 cases](slope-bound.txt), including rounding ties. The calculation assumes the same decoded header and exact rotations. Floating-point engine error is outside the guarantee.

The [plan](SlopeGuardPlan.md) fixes the narrower interval after earlier observations. An initial implementation used a transpose with the wrong dimension and misclassified the resulting exceptions as rejected fields. Those rows were discarded. The [corrected run](slope_guard.py) handles overflow separately and reports [all paths](slope-guard-checked.txt).
