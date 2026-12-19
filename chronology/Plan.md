# Which part of the five-bit forecast carries the response?

## Scope

The [original forecast](../forecast/README.md) and [sign diagnostic](../forecast/Signs.md) motivate this exploratory ablation. We know the results of those arms. Freeze this extension before computing the new controls. Restrict all calculations to the original 512 training pairs. Do not open another group or change the predictor.

## Matched inputs

Keep the earlier four whole-night folds, feature scaling on the fitting branches, quadratic ridge regression, two endpoint outputs, unit penalty except on the intercept and clipping to [0,1]. Refit separately with the two-second and ten-second exports. Preserve 21 input columns, replacing missing fields with zeros before normalization.

| Name | Canonical weather and initial temperature | Arrival frost | Earlier order |
|---|---|---|---|
| Weather | Yes | None | None |
| Flag | No | None | Wet first or cold first |
| WeatherFlag | Yes | None | Wet first or cold first |
| WeatherFrost | Yes | 4 uniform bits | None |
| Combined | Yes | 4 uniform bits | Wet first or cold first |
| Swapped | Yes | 4 uniform bits | Reverse the flag at evaluation only |

Use the old four-bit bin midpoints. Combined must reproduce the prior five-bit order-aware results. Use exactly the Combined fit for Swapped and preserve arrival, weather, actions and labels. This deliberately inconsistent input is a dependence check. It cannot identify a physical intervention. Flag is an intercept and order shortcut. WeatherFlag can modulate that shortcut with conditions. The comparisons remove inputs without spending the freed bits elsewhere.

## Scoring and decisions

For each order take idling with automatic defrost minus parked after 180 seconds. Interaction means this response under wet first minus the response under cold first. Compute mean absolute errors in scalar endpoint, action response and interaction. Compute interaction errors at the same 64 locations in the frozen neural material relative to the analytic target under reference state. Subtract normal vectors in a common tangent frame before Euclidean distance. Average within each night then over nights. Use the [fixed direction groups](../forecast/Signs.md) for both steps. Report interaction errors and predicted positive, negative and zero counts for each group, including unresolved nights. Report balanced accuracy on resolved signs with zeros counted as misses.

What does adding four frost bits to WeatherFlag buy? Report Combined minus WeatherFlag. Also compare WeatherFlag minus Flag, Combined minus WeatherFrost, and Swapped minus Combined. Call a joint error gain only when all three interaction errors decrease by more than 1e-10 and endpoint and action errors do not increase by more than 1e-10, at both steps. Report every exception. No new acceptance rule for the original forecast. No new significance or generalization claim.

## Independent checks

Check fitted predictions with augmented least squares and a separate centered singular value decomposition. Verify complete pair exclusion, exact agreement of the order-blind Weather arms, and the intercept-plus-flag prediction from training means and ridge shrinkage. For WeatherFlag, verify the reduction to separate regressions on common and signed components before clipping. Recompute material interaction with the alternate rendering routine. Check all class counts and weighted means against aggregate scores and Combined against previously recorded means and signs. Withhold interpretation on any discrepancy.
