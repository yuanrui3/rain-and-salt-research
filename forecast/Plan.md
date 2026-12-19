# Does separating a pair help predict the response to defrost?

## Scope and decision

The [arrival-code bounds](../memory/README.md) were computed on previously inspected training nights. A threshold table built using every pair can separate them with five bits. We now test whether a table built without each forecast pair helps a fixed predictor. This is exploratory cross-fitting within the original training sample. No new storm family, external validation, tuning or deployment inference.

Primary comparison at five bits per branch: adaptive thresholds versus uniform bins. Require fewer collisions and strictly lower mean absolute errors for the scalar action response, its weather interaction, and both registered material action responses. Require no increase in pooled scalar endpoint error. Require all conditions in both the two-second analysis and a separate ten-second repetition. Otherwise report failure and retain the uniform control. Test the order-aware code against uniform by the same rule, independently. Report eight-bit comparisons as sensitivity only. Compare unrounded means, with differences within 1e-10 treated as ties. No ranking by a combined score.

## Inputs and splitting

Read only training pairs 0–511. Check common initial conditions, swapped wet and cold blocks, identical ending and the two 180-second alternatives using the [earlier checks](../interaction/contrast.py). Use four folds indexed by floor(night ID / 4) modulo four. Keep both orders and actions together. Each fold excludes 128 nights, 32 per material phase. Refit the encoders and forecasters separately for each fold and each numerical replay. No thresholds, normalization, fitted coefficients or labels from other folds can enter a fit except through its own 384 training pairs. Never use the previous all-pair cut locations. Use no post-arrival observations as predictors.

Every model gets the initial temperature and all six fields of each weather block in canonical wet, cold, common order, without chronology. This side information is identical within a pair and is outside the storage budget. All code inputs come from the arrival state and, where specified, the historical order flag. Sample identifiers, file order and phase are excluded from the scalar regressors.

## Codes

* For b = 5 and 8, uniform uses b bits. Encode by the same saturating floor rule and decode by bin midpoint.
* Adaptive uses the same b bits. On the fitting pairs only, greedily cut at the earliest upper endpoint of each as yet unseparated interval in increasing upper-endpoint order. Skip exact ties. If required cuts exceed capacity, report infeasibility. Until there are 2^b − 1 cuts, bisect the widest remaining bin, choosing the leftmost on a tie. Use the number of thresholds less than or equal to the reading as the code. Decode by the midpoint between consecutive boundaries including 0 and 1. Record greedy cut counts and the cost of the full shared table of double-precision thresholds per fit.
* Ordered uses one bit for wet-first versus cold-first and b − 1 uniform bits for the scalar. Charge both bits and thresholds separately. All order-blind controls receive zero in place of the order feature.
* Additional controls use the exact scalar alone, exact scalar plus the order flag, and retaining the exact arrival value for both actions with no fit.

## Forecast and checks

Use the same feature map for every fitted method. Concatenate canonical conditions, decoded scalar and order feature (+1 wet first, −1 cold first when available). Standardize columns using the fitting branches' population moments, replacing standard deviations below 1e-10 by one. Append every quadratic product including squares once, plus an intercept. Fit the parked and idling labels jointly by minimizing the sum of squared errors plus a unit squared coefficient penalty excluding the intercept. Clip forecasts to [0,1]. No search.

Check the normal-equation predictions against augmented least squares before clipping with absolute tolerance 1e-8. Require identical predictions to 1e-10 for tied complete inputs, exact fold coverage, valid codes, and separation of all distinct fitting pairs by adaptive cuts. Independently reconstruct adaptive fitting thresholds and test on constructed boundary examples. Require the earlier collision counts and scalar bounds for uniform eight-bit coding. No outcome interpretation on a failed check.

## Metrics

Use idling with automatic defrost minus parked. Report equal-night mean scalar endpoint absolute error pooled over both orders and actions, mean absolute error in the signed action response across orders, and absolute error in the wet-first minus cold-first difference of these responses. Report the number of indistinguishable pairs and the corresponding all-night scalar bound from the earlier study. Disambiguating the orders alone cannot certify forecast accuracy.

Apply the same frozen neural material to every forecast at the original 64 registered points, full support, seed 100 + night ID modulo four. Compare to the analytic target driven by reference states. For each order report error in the roughness response and Euclidean distance between predicted and reference changes of normal vectors, then average over locations, orders and nights. Check unit normals and a scalar implementation of the reference. Also score the neural material given true future states as a diagnostic only. These numerical comparisons establish no perceptual threshold, performance advantage or transfer to a new surface.
