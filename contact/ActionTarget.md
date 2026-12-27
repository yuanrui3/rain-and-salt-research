# What changes when both predictors must match one response?

In the [full comparison](ActionPopulation.md) each predictor had its own observation law and its own target. We now use the analytic material for both observations and the target. Both predictors get the same correct posterior probabilities for the two candidate states. One averages their analytic effects and the other averages their neural effects. This tests the neural response with access to the analytic observation model. It does not test inference from a mismatched sensor.

At phase 142, for the action that adds eight levels, mean squared error in the roughness change was:

| Prediction and target | Mean squared error |
|---|---:|
| Neural predicting itself from its own readings | 1.552 × 10⁻⁷ |
| Analytic predicting itself from analytic readings | 1.778 × 10⁻⁷ |
| Neural predicting analytic from analytic readings | 1.136 × 10⁻⁶ |
| Always predict zero change against analytic | 3.993 × 10⁻² |

Across the two phases and four actions, the neural self-prediction score was lower for all eight roughness comparisons and four of eight normal comparisons. All twelve advantages disappeared under the common target. The other four normal comparisons stayed in the same order. The analytic posterior mean minimizes squared loss by construction. Its advantage here is expected. The eight level comparisons became ties, since both representations apply identical actions to levels. The neural prediction beat zero change in every comparison.

## How much discrepancy does averaging hide?

Write A for the analytic effect, N for the neural effect, R for the readings and D = N − A. Decompose the expected squared error using the orthogonality of the analytic prediction residual to functions of R.

    E ‖E[N | R] − A‖² = E ‖E[A | R] − A‖² + E ‖E[D | R]‖²
    E ‖E[D | R]‖² = E ‖D‖² − E ‖D − E[D | R]‖²

The last term measures how much of the discrepancy between responses cancels when predictions average over uncertain states. Across the sixteen material comparisons it removed only **0.034% to 0.068%** of the discrepancy measured with the true state disclosed. The ratio is undefined for level because its discrepancy is zero. These results use a synthetic analytic target and the two previously inspected phases. They do not establish visual accuracy or physical fidelity.

[Plan](ActionTargetPlan.md) · [Calculation](action_target.py) · [Independent scalar evaluation](test_action_target.py) · [Scores](action-target.txt)

After phase and task, the three signs compare neural self-prediction to analytic self-prediction, neural prediction on the common target to analytic prediction, and neural prediction on that target to zero change. Positive means the first error is higher. The next four columns follow the table order. The remaining columns give disclosed discrepancy, excess risk, cancelled discrepancy and the cancelled fraction.

The [observation model comparison](ActionSensor.md) changes the likelihood as well.
