# Does extra weight on the interaction help?

## The question and its limits

Does penalizing a change in the predicted wet-first minus dry-first response between two update schedules improve that response and its registered material detail without costing absolute accuracy? This is an exploratory experiment on previously inspected synthetic training pairs. The [four-cell identity](../scope/README.md) predicts how a loss weights errors. It gives no answer about accuracy on excluded pairs.

Freeze this design and the objective checks before fitting any weather examples. Preserve the [original update](../transition/README.md) and its failed comparisons. All new fits are separate. Use no development or reserved group, no new weather and no parameter search. Cross-fitting here cannot restore independence from earlier analyses.

## Matched block

Reuse the [preview comparison](../observations/Plan.md) on 164 of the 512 training pairs. The common block lasts D = 24, 32, 40, 48 or 56 minutes. Both orders start from their own ten-second reference states immediately before that block. Use the same forcing throughout. Advance the hourly coarse solver twice, first for 8 minutes then for D − 8, or in reverse. Every duration lies on the original grid. Both schedules have two steps, no new observation and the same target. This tests how well a correction preserves a difference already present at the start of the block. It cannot establish how well a model learns that difference from raw events.

Group by D and by whether the wet segment was cold. Within each group assign pairs in original index order to folds 0, 1, 2, 3 cyclically, starting at 0. Keep both orders, both schedules and all sites of a pair together. For each fold fit on the other three and predict the excluded pairs once. Score all pairs equally after restoring their original order. Print fold sizes and verify one prediction per cell. Never select an arm by fold.

## Predictor

Correct only the final coarse endpoint. The first step remains physical in every arm. This choice makes the readout a convex fit with an exact solution and keeps all inputs fixed. It is narrower than fitting a recurrent update.

For each cell concatenate the two coarse midpoint state values, the 11 fields of the remaining event and the two final coarse state values. Use the [transition feature recipe](../transition/rollout.py) on these 15 columns. Standardize by fitting rows only with population deviation floored at 1e−10. Use those columns, a constant and 96 fixed tanh features. Reset the NumPy default random generator to 18023 per fold. Draw the 15 × 96 weights with standard deviation 1/√15 and 96 offsets with standard deviation 0.3 from centred Gaussians. Share this matrix across all arms. Give the model no order label, fold identifier, final reference or future state as input.

The two correction targets are reference minus coarse heat and rime. Fit the two columns independently with identical weights, units as stored and a shared matrix solve. At inference add the correction, retain signed heat, clip rime to [0,1] and set it to zero whenever heat is nonnegative. Compute thickness as the positive part of negative heat. The training objective precedes clipping and the nonlinear material conversion.

## What changes between arms

Order cells as wet early, dry early, wet late, dry late. For each pair and channel, project the four prediction errors onto the following rows divided by two. These are twice the mean coefficients B, H, S and I in the earlier paper, so the baseline is a sum of squared cell errors.

    B   + + + +
    H   + − + −
    S   − − + +
    I   − + + −

Sum the weighted squared projections over pairs and channels and add 0.05 times the sum of all squared coefficients, including intercepts. Use exactly these six weight vectors. Each arm has a 112 × 2 readout and one ridge solve per fold. No iterative stopping or timing claim.

| Arm | B | H | S | I |
|---|---:|---:|---:|---:|
| endpoint | 1 | 1 | 1 | 1 |
| history | 1 | 5 | 1 | 5 |
| schedule | 1 | 1 | 5 | 5 |
| both | 1 | 5 | 5 | 9 |
| main | 1 | 5 | 5 | 1 |
| scaled | 5/3 | 25/3 | 25/3 | 5/3 |

The primary comparison is **both versus main**. Only the interaction weight changes. The first four arms implement the earlier endpoint, history and schedule loss combinations. The scaled control multiplies every main weight by 5/3 to match the total weight of both. This checks whether changing the strength of the ridge relative to the whole data term could explain an improvement. It cannot make all designs equally conditioned. Also report the uncorrected coarse solver, aligned 60-second replay and continuous solution on both schedules.

## Independent checks

Use one ten-second reference per branch, held across schedules. Repeat thickness contrast errors against a two-second replay from the same starts. Check the first and last eligible pair of each duration in both orders with the separate scalar two-second calculation to absolute tolerance 1e−10. Check 60-second and continuous schedule agreement to 1e−12. For every fit independently solve an augmented least-squares problem formed from direct cell differences. Require prediction agreement to 1e−9 absolute before clipping. Verify that reordering both histories or both schedules in a pair leaves the objective unchanged. Check the four squared components against direct endpoint, response and drift calculations to 1e−12. Record any failure before changing code.

## Endpoints and decision

- Report endpoint mean absolute error (MAE) in heat, rime and thickness, MAE of the signed thickness response, and RMS change of that response between schedules. Count large false ice (>0.2 mm on a clear reference) and misses (zero where the reference exceeds 0.2 mm). Report response MAE separately on near ties (absolute reference response at most 0.02 mm). Retain all pairs.
- Use the [existing material interface](../shelter/check.py), 16 fixed UV centres, phase 100, predicted packed frost and the same ten-second reference coverage gate for each branch. Use the analytic material at reference frost as target and the same frozen neural renderer for every prediction. Report mean endpoint and signed response errors for roughness (absolute) and shading normal (Euclidean vector distance). Report RMS drift of both responses. Count shared, one-sided and absent support and changed frost bytes under closed gates. Verify clear sites output the base. This holds shading fixed to test the state correction. It does not compare rendering architectures.
- Report each schedule and their equal average for endpoint and response errors. Report the RMS of the original B, H, S and I coefficients for thickness, roughness and normal residuals across pairs and sites. Sum squared vector components before averaging. Include signed paired differences in average errors for both minus main, both minus scaled and both minus coarse. A change smaller than or equal to 1e−9 in magnitude counts as a numerical tie, with no perceptual interpretation.
- Require strictly lower thickness response drift and strictly lower mean thickness response error under both reference spacings. Require strictly lower mean roughness and normal response errors. Neither schedule may worsen any endpoint MAE, material endpoint error, material drift or false or missed ice count. Apply these rules separately against main and scaled. Failure against either leaves the interaction advantage unestablished. Report every failed condition and apply the same rule separately against coarse for practical context. Never infer that lower drift alone indicates better state. Retain faster or stronger physical alternatives even if an arm passes.
- These checks are descriptive. They cannot demonstrate generalization, real visibility, a player intervention effect or a reason to replace a known physical law. They leave all independent data closed.
