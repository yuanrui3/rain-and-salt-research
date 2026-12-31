# Prospective audit of the fitted trajectories

Supplement to [H1](Plan.md). Preserve all original training, tests and gates. This diagnostic only follows successful numerical verification of the original report and controls. It is useful even if the deployment screen fails. The mathematical error enclosure below is in exact arithmetic. An ordinary binary64 implementation will be a consistency check, without directed rounding or a machine-verified certificate.

For each of the eight fixed histories and both neural methods, recover the fixed time coefficient matrix after combining branch features. Check its hourly trajectory against the original predictor within 1e−8 mm. Use actual forcing and report the operator against its inferred quadratic separately for the two aliased histories. Require the reconstructed comparison to use its own continuous reference. Do not infer accuracy for the true history from that comparison.

## Error propagation

Let e be predicted minus reference state. Let d be predicted time derivative minus the equation right hand side at the prediction. The homogeneous flow has nonnegative entries with columns summing to one because the generator A has nonnegative off-diagonal entries and zero column sums. Therefore at time T, the sum of the positive entries of e is bounded by the time integral of the sum of the positive entries of d. The initial error vanishes. The same argument applies to the magnitudes of negative entries. This is stronger than controlling signed total mass. The bound holds for each component and any subset sum.

## From point values to an integral

Use equally spaced cells with 32 and 128 cells per hour, separate from the training points. For spacing h in hours, evaluate d at both endpoints of each cell. If |dⱼ''| ≤ Mⱼ, the discrepancy from the linear interpolant at offset t in the cell is at most Mⱼ t(h−t)/2. Integrating this bound gives Mⱼ h³/12. The positive part of the interpolant is bounded by the line through the positive parts at both ends by convexity. Thus a trapezoidal sum of positive parts plus that error allowance per cell bounds the integral. Apply separately to negative magnitudes. Include the allowance even if sampled residuals vanish.

With z in [0,1], let H = tanh(3(z−j/7)). Its first three derivative magnitudes in z are bounded by 3, 18 and 54. For the last bound use |(1−H²)(1−3H²)| ≤ 1. Then |(zH)''| ≤ 24 and |(zH)'''| ≤ 108. The first basis function z has zero second and third derivatives. Let W be the vector of sums of absolute nonconstant feature coefficients multiplying zH for each state after combining branches. A valid componentwise bound in hours is

    M = 108 W / 24³ + abs(A) (24 W / 24²) + (2|a−2b+c| + 6|d₀|, 0, 0) / 24².

Here abs(A) is entrywise and d₀ is the cubic coefficient of forcing. Its basis z(1−z)(2z−1) has second derivative 6−12z. This estimate is deliberately conservative in the presence of cancellation.

## Reporting and controls

At hourly reports compare both accumulated bounds against the corresponding sums of signed error magnitudes from the reference. Reject the numerical check if a computed bound undershoots by more than 1e−8 mm or a value is nonfinite. No tolerance changes. Report maximum absolute component error, largest of the two final bounds and maximum final curvature contribution across cases, separately by method and ordinary, aliased true or aliased reconstructed histories. Show both spacings. Require the curvature allowance alone to drop sixteenfold on refinement, with absolute tolerance 1e−10 mm. Check that pointwise positive and negative trapezoidal sums agree with a direct signed integration upon subtraction. Use the nonnegative polynomial t(h−t) on one cell as a control where omitting the curvature term gives zero and the corrected bound is exact.

A small sampled residual, a loose bound and an inaccurate trajectory are different findings. The check does not replace the state, physical range or mass tests. No application inference or new deployment criterion.

Clarification before computation. The two audit grids are finer than the training grid and actually contain all 32 original collocation nodes. They are separate evaluations of the time trajectory, with no independent test-set interpretation. The interpolation bound controls points between grid nodes mathematically. It does not rely on the audit nodes being disjoint from training.
