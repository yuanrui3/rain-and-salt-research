# What can we infer from the published error summaries?

This is a retrospective audit. The [development results](results.txt) and both decisions are known. Freeze this calculation before producing new summaries. Use only the printed report and invented residuals. Do not load storm inputs, rerun the estimator for this audit, change a decision or estimate missing uncertainty from artificial data.

## Distinguish the comparisons

Read the score construction, grouping, resampling and margin checks. Identify the estimand of each published interval, its subtraction order, reference, storm unit, number of draws and seed. Check all six upper limits against the specified strict margins. Check the difference of the two printed means against the reported difference allowing for rounding of all three numbers. Do not interpret separate percentile intervals as simultaneous coverage.

## Decompose the absolute error

For the two signed prediction errors at the same site in the wet-first and dry-first branches, call the mean absolute endpoint error E and the absolute error in their signed difference D. Let C be the smaller absolute error when both errors have the same sign, zero otherwise. Verify E = C + D/2 for every integer pair from −32 through 32 and under exchange of the branches. The identity passes through a matched average, so it requires no new solver output.

Calculate C separately for the one-reading and three-reading dense fits in wind and calm under both references. For last minus history report the endpoint change, the change in C and half the change in D. Where the endpoint change is nonzero give the ratio of the change in C to the endpoint change. Bound the effect of rounding each printed mean by half a unit in its last place. Do not interpret the ratio as a frequency or causal attribution.

## Check what pairing adds

Construct two mathematical examples using only the four printed windy continuous means for the dense fits. Within each method keep E constant at its reported mean. For half of 96 invented storms use zero effect error and for the other half twice the method's mean D. Realize each score as two signed residuals E ± D/2 where D is that storm's assigned effect error. Pair the two high halves together, then pair high with low. Verify identical marginal scores, identical endpoint differences on every storm and both reported mean effect errors.

For each example enumerate the exact paired bootstrap distribution of the mean history-minus-last effect error using binomial multiplicities for 96 draws with replacement. Compute the 2.5th and 97.5th percentiles as inverse cumulative probabilities. Cross-check the weights by repeated convolution and a small exhaustive enumeration. Compare the two intervals, including whether they contain zero. Report all outcomes. These examples only match selected means. They are neither reconstructions of the original storms nor estimates of the original uncertainty.
