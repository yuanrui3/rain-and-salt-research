# Do equally good fitting labels give the same action and shading forecasts?

The [threshold study](SlackResults.md) measured what collisions alone force. A separated pair can still be predicted badly. Here we keep every fitting feature and coefficient fixed while varying which side of a threshold an excluded reading falls on. Does the best attainable frost response also give the best roughness and normal responses?

## What stays fixed

Use the four existing folds of the 512 previously inspected synthetic training nights. Keep each night, both orders, actions, sites and solver steps together. For each fold reconstruct the [same cut ranges](SlackPlan.md) on the rounded arrival grid from 384 fitting nights. Use one placement per fold shared across both solver steps. Every fitting code is unchanged. Preserve the five-bit budget check. No additional evaluation data.

Use the [quadratic forecast](../forecast/Plan.md) with the canonical 19 weather inputs, the **integer code rank** and a constant zero order feature. Rank stays fixed when a cut moves within an empty gap. Decoding by the midpoint of the moving bin would change the fitting inputs, so this is a distinct experiment. Fit one model per step and fold with unit ridge penalty except on the intercept. Standardize on fitting features only. Clip the two endpoint predictions to [0,1].

For each order and step, take the predicted difference between idling with automatic defrost and remaining parked for 180 seconds. Measure absolute error in the signed frost response against the exported simulation. Use the [same registered 64 sites](../interaction/README.md) and frozen neural material on predicted endpoints. Compare to the analytic material on simulated endpoints. Subtract the two actions at each site before taking absolute roughness error and Euclidean error in normal change. Average over sites, then equally over the 2,048 combinations of night, order and solver step. Report the steps separately as well.

## A shared choice in each gap

One reading can cross at most one movable cut because the permissible ranges are disjoint. With the upper placement as baseline, each excluded observation therefore has one or two possible predictions. A gap contributes a vector of changes to the three summed losses, one vector per permitted placement. The vector changes only when the cut moves past an excluded tick. Add changes over gaps and folds without ever choosing different placements for different targets in a single replay.

For each of the three errors find its minimum and maximum. Retain the full score vector at each witness. For the frost minimum also report the smallest and largest roughness and normal errors attainable **among all exact frost minimizers**, optimizing each secondary metric separately. Use exact rational sums of the computed binary64 per-observation losses. Break remaining ties with the smallest threshold in each gap. Include upper and lower integer midpoint rules as fixed controls. Extrema deliberately use excluded outcomes and are sensitivity limits, never validation of a proposed training rule.

The primary test asks whether the best roughness error among frost minimizers exceeds the global roughness minimum by more than 1e−12 **and** the analogous normal excess exceeds 1e−12. Both must pass. Report each excess and all ties. A failure does not establish that a single table attains all three minima.

Verify extrema by direct enumeration on tiny logs and independent recomputation of each gap using label comparisons. Check all witness scores by replay. Verify the fitting labels and archived collision counts for upper and midpoint, check each forecast against augmented least squares and centered SVD to 1e−8, and compare the fixed-control scalar errors to the published lower bounds. Check the common action and site axes by swapping both actions. Stop interpretation on any failed check. No inference about cameras or other storms.

Run `python -B memory/test_transfer.py` on constructed fixtures. Only after publication run `python -B memory/transfer_score.py`.
