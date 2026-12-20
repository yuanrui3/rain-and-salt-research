# What could a player see between saved states?

**Question fixed before calculating the new scores.** When a model fits only every tenth pass as closely as possible, are intervening observations compatible with one such history? A separate question is what to display at intermediate times when many histories fit. The [synthetic return example](../trampling/Return.md) motivates this distinction. Here we use measured surface volumes and impose shape restrictions on them. This tests interpolation given both ends, not forecasting from the past.

## Prior knowledge and input

This is a retrospective diagnostic. We know the [dense and sparse fit errors](../traffic/README.md) and the [direction analysis](../pass-direction/Results.md). No withheld observations, significance tests or claims of generalization. The new quantities are compatibility costs with the coarse allowance fixed, the range of possible returns and the error of one reconstruction chosen from coarse observations alone.

Reuse the [Table 9 transcription](../traffic/volumes.csv) from M. Ferenčík, Z. Dudáková, M. Kardoš, M. Sivák, K. Merganičová and J. Merganič, [Forests 13, 976 (2022)](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the [original conversion and limits](../traffic/README.md#attribution). Convert m³ to litres. The primary interval extends half a unit of the last printed digit to either side. Repeat on the printed values alone. Neither convention accounts for field uncertainty.

Use passes 0, 10, 20, 30 and 40 as anchors. Query passes 1, 5, 15, 25 and 35 where recorded, omitting HSM at 35 entirely. Never impute a missing observation. Keep each plot separate. The queried passes all end in the opposite direction from positive anchor passes. We cannot attribute any discrepancy to the timing of observation alone. Do not add a direction parameter or use the prior offset estimates. No ranking machines, equating volume to mass or inferring a physical recovery law.

## Fit and freeze

Use nonincreasing volume, with convexity as an additional restriction in the primary analysis. Convexity requires successive slopes to be nondecreasing on the actual pass grid. Include the baseline in the same error rule. Repeat without convexity. Compute the smallest common extra interval radius d on anchors alone and check against the published ten-pass fit. Freeze those expanded anchor intervals. Allow all compatible anchor values, without committing to one fitted curve for the compatibility tests.

At each query, calculate the full attainable interval [L,H] **without its recorded value**. Use only anchors and the query times to choose a single shape-constrained reconstruction with the smallest worst possible absolute error across queries and all feasible histories. Resolve ties by the greatest feasible curve in the optimal bands. The [proof and synthetic checks](Centre.md) specify the choice. Record its query values, the guaranteed radius R, and whether simply taking all pointwise midpoints would be feasible. Lock these outputs before supplying any query intervals to the scorer.

## Scoring

Expand the recorded query intervals by the same d. Measure three additional tolerances in litres, always holding the anchor allowance fixed.

1. P is the greatest distance between each expanded query interval and its own attainable interval, with zero for overlap. Each query may use a different compatible history.
2. J is the smallest extra radius on all query intervals that admits one compatible history for every query together.
3. E is the greatest distance from the chosen reconstruction to the corresponding expanded query interval. No adjustment of the reconstruction is allowed.

The primary question is whether **J exceeds P** on any of the three rounded convex cases. Report a null if none does. Always report J − P and E − J. The first measures a conflict between separate explanations, the second the cost of the fixed choice relative to a hindsight fit. Neither is the earlier increase from fitting the dense grid with one allowance on every observation. Publish all twelve cases, zeros, query bounds, chosen values, discrepancies and the first binding pair or chord in lexicographic order with pairs first. For J = 0 omit the witness.

## Exact checks before interpretation

Use rational arithmetic. For each pair or chord constraint compute its positive excess at the fixed allowance. Divide by the sum of coefficients on query bounds moved by the extra radius. A positive excess with zero such coefficient is a failed anchor fit. Take the maximum with zero. Verify every optimum with both a binding constraint when positive and an independently constructed feasible curve. Check 0 ≤ P ≤ J ≤ E, E − J ≤ R and J at least the published dense allowance minus d. Audit the query ranges, centre, agreement with saved fits, midpoint feasibility and invariance to translating every volume. Changing the query observations alone must not affect the reconstruction. Check irregular spacing, zero widths, missing interior queries, genuine joint conflicts and accidental equality on invented data. Stop before interpretation on any failed check.
