# How does the weighting of signs change the comparison?

This is a post hoc check of [released class counts and errors](results.txt). We know that adding arrival frost recovers some negative signs, loses positive signs and improves balanced accuracy. The counts already imply seven fewer correct predictions across the resolved nights at each replay step. We will quantify the trade-off without generating a new prediction or changing any study decision.

## Comparison

Keep the [fixed classes](../forecast/Signs.md), two replay steps, and WeatherFlag and Combined fits from the [input comparison](Plan.md). Predicting zero counts as a miss on a resolved night. Use all 512 nights for mean absolute error, including four unresolved interactions. Use only the 508 resolved nights for sign accuracy. Give every night one vote for pooled accuracy. Give the two signs equal total weight for balanced accuracy. Keep the steps separate because they use the same nights.

For each fit and replay, check totals, reconstruct balanced sign accuracy and recompute the reported scalar, roughness and normal interaction errors from the class means. Allow 1.01e−10 absolute discrepancy for printed rounding. Report every sign count and group error, including any increase. Compute the contribution of each group to the overall change in each of the three errors as the class mean change times its fraction of all nights.

For a fixed weight w on the negative group, score each fit as (1 − w) times its positive recall plus w times its negative recall. Find the weight where the fits tie, or report there is no unique tie. Check that the computed crossing agrees with direct counts at the empirical weight and with the published balanced score at one half. Confirm the crossing independently by enumerating the sign of the score difference on a 0.01 percentage point grid.

This exercise changes how already observed errors are summarized. It cannot estimate the frequency of negative signs in nature, select a deployment threshold or establish a gain on unseen nights. The combined predictors under the two numerical references were fitted separately. Marginal counts do not identify all night-by-night reversals.
