# Which linear measurements of ice inherit the stability result?

In the [original comparison](../penalties/Path.md), thickness drift fell while rime drift rose. [Reassigning the folds](../fold-choice/Results.md) preserved the direction for thickness but changed the material rankings. Before evaluating the joint state on those assignments, we ask how much stability can be guaranteed **before** nonlinear shading. All histories and the original component scores have been inspected. This is a retrospective diagnostic with a fixed plan for a new quantity.

## A family of outputs

[Becker and Rannacher](https://doi.org/10.1017/S0962492901000010) motivate the use of output-specific error measures in finite element analysis. Our simpler question concerns ordering two empirical RMS drifts. We have no adjoint estimate of the error in a physical simulation.

For each of the [33 fixed assignments](../fold-choice/Plan.md), use exactly the released main and both fits, and the 164 training storms with equal weights. Keep all fitted features, updates and clipping. Use the two-component state (thickness in mm divided by 1.6 mm, rime fraction). This length is the existing material's depth scale. Keep the unclamped ratio. Use no additional weather, labels, models, parameter selection or holdout. The zero point of an affine output cancels. Up to scale, every nonconstant affine output with nonnegative slopes has weights (1−t, t), with 0 ≤ t ≤ 1. This is a diagnostic projection. It omits the actual nonlinear material and coverage.

For each pair take the late minus early change in its wet-first minus dry-first state. Form the second moment of these two-component drift vectors separately for the two fits. Let G be the higher-weight moment minus the lower-weight moment. For v = (1−t, t), the signed difference in **mean squared** output drift is vᵀGv. Its sign also ranks the two RMS values. We use exact signs of the polynomial on the evaluated binary states. Zero is a tie. No tolerance-based decision from another study is changed.

## Questions and fixed checks

1. Report all three entries of G for every assignment. Classify whether all nonnegative directions improve strictly, all worsen strictly, both signs occur, or equality lies on a one-sided or constant range. Check the unconstrained signs too, allowing slopes of either sign. Keep assignment 0 separate from counts over 1–32.
2. Starting at t = 0, what is the first weight where strict improvement fails in **any** of the 33 assignments? Report the limiting assignment(s) and a bracket of width at most 10⁻⁸ with strict improvement everywhere below the lower endpoint. If there is no failure, say so. Also report lower, tied and higher counts at t = 0, 1/2, 1. No extrapolation to other folds.
3. Convert each post-clipping binary component to an exact rational before forming differences. Use 8/5 for the scale. Check all thickness RMS values against the earlier table in mm and both original rime RMS values against the stage archive within 1.01e−9. Compare the polynomial at 0, 1/4, 1/2, 3/4 and 1 to a direct projection of the four cells before differencing, with absolute agreement within 10⁻¹². Independently reconstruct the coefficients from direct projections at 0, 1/2 and 1. Verify the strict prefix using exact maxima over the certified interval and verify a limiting tie or loss inside the bracket. Test manufactured constant, tangent, endpoint and two-root cases. Stop interpretation if any required check fails.

These statements apply only to the particular computed states. A guarantee for these affine measurements would give no general guarantee for the sign of a nonlinear shader comparison, accuracy against a reference or perceptual visibility.
