# O1x · What additional evidence could help in both settings?

January 1, 2027, before calculation. Follow-up to the [cause swap](Cause.md). Keep the exact stationary A, B and iid C laws and the clearance event in [O1w](CausePlan.md). This deliberately changes the observation model. No real sensor, measured error rates or road records. The purpose is to specify what a putative extra observation would have to do.

## One additional bit per frame

Alongside the disturbance Y, observe a hypothetical optical cue Z. Given current glass state X, Z equals X with probability 3/4, with errors independent over time and independent of the nuisance. Only current and one preceding half-second sample may be used. Both primary arms get the same current data. No labels, generator identity or eventual clearance enter predictions.

The calibrated current probability c is zero if Y is zero. Otherwise it is 4/5 for Z=1 and 4/13 for Z=0. The previous calibrated probability is the persistence control. The history rule adds 1/16 times F to c, where F = Y_now Y_prev (Z_prev − 15/28). The centering constant is the expected cue conditional on the previous flag being positive. The small fixed step is chosen to avoid clipping and crossing the 1/2 decision threshold. This is a probability experiment.

When the previous flag was positive, a positive previous cue favors prior glass obstruction and makes a prior nuisance less likely. We predict a gain in A through the persistent glass and in B through the persistent nuisance. Freeze the same step and rule in both environments. An improvement requires strictly lower exact stationary Brier loss than both current and persistence in each of A and B. No gain is expected in C. Equality or reversal in either primary comparison fails the claim.

## Stress controls and reporting

As negative controls replace only the earlier cue in the correction by an independent Bernoulli(15/28) draw, then by a 3/4 accurate indicator of the nuisance G instead of X. Preserve the current cue and comparator. Include a zero-step identity check. Do not retune. Report any advantage of the controls. Check analytically whether the direction holds on a neighborhood of the chosen coefficient using the first and second moments of F against the current residual.

Report exact loss, misses among obstructions, false alarms among clear samples, four event-conditioned alarm rates at steps 0 through 3 and their mean for all five predictors and three environments. Report the event probabilities. Alarms include ties at 1/2. Distinguish improved calibration scores from changed alarms. Compare rates within each environment only. Use rational arithmetic, check total masses, calibration and probability bounds, and independently reconstruct all scores before interpretation. Retain all nulls, failures and counterexamples. A hypothetical cue with known specificity cannot establish feasibility on a real drive or imply a driving benefit.
