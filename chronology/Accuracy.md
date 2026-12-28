# A better estimate can get the direction wrong more often

**Adding an arrival frost reading reduced the average error in how weather order changed the effect of defrost. It also produced seven fewer correct signs out of 508 resolved nights.** Both results held at the two replay steps. The same nights appear at both steps, so this is one comparison with a numerical check.

[Post hoc rules](Weights.md) · [Original scores](results.txt) · [Independent calculation](weights.py) · [All group contributions](weights.txt)

## What changed?

We compare the same quadratic forecast with weather and order alone (WeatherFlag) and with four additional bits of arrival frost (Combined). The response is the frost level after 180 seconds of idling with automatic defrost minus the level after parking for the same time. We subtract the cold-first response from the rain-first response. A positive interaction means this signed difference is positive. It does not imply that idling increased frost.

The [reference sign rule](../forecast/Signs.md) classified 486 nights as positive, 22 as negative and four as unresolved. It uses the two-second reference and its discrepancy with ten seconds. Zero predictions count as misses on resolved nights. All 512 nights contribute to absolute errors.

| Replay | Arrival frost | Correct positive | Correct negative | Correct overall | Overall accuracy | Balanced accuracy |
|---|---|---:|---:|---:|---:|---:|
| 2 s | Omitted | 486/486 | 0/22 | 486/508 | 95.67% | 50.00% |
| 2 s | Four bits | 465/486 | 14/22 | 479/508 | 94.29% | 79.66% |
| 10 s | Omitted | 486/486 | 1/22 | 487/508 | 95.87% | 52.27% |
| 10 s | Four bits | 466/486 | 14/22 | 480/508 | 94.49% | 79.76% |

At two seconds the reading recovered 14 negatives. It lost 21 positives, reversing 17 and predicting zero on four. At ten seconds it gained 13 correct negatives in aggregate and lost 20 positives. The class totals alone cannot tell us whether the single negative already correct at ten seconds stayed correct. [Matching the nights](Joint.md) showed that it did.

## Why the scores disagree

Overall accuracy gives the negative group a weight of 22/508, or 4.33%. Balanced accuracy gives it 50%. If w is the weight on negative nights, the change in accuracy at two seconds is

    (1 − w) × (−21/486) + w × (14/22).

This crosses zero at 11/173, or 6.36%. At ten seconds the changes are −20/486 and +13/22, giving a crossing at 220/3379, or 6.51%. Above each crossing the extra reading wins under that weighting. The crossings summarize these fixed predictions. They are neither estimates of real weather frequencies nor settings for the forecast.

## How much did error change?

At two seconds the mean absolute error of the scalar interaction fell by 0.110789 frost units. Positive nights contributed 0.090496 of that reduction, negative nights 0.020123 and unresolved nights 0.000171. Each contribution is the change in its group mean times the group's share of all 512 nights. Positive nights contributed the most even though their sign accuracy fell. A smaller error in magnitude can coexist with crossing zero.

Across all nights the roughness and normal interaction errors decreased at both steps. There was one group-level exception among the three metrics. At two seconds the mean distance between predicted and reference normal interactions on the four unresolved nights increased from 0.0204676 to 0.0206978. We keep these nights in the overall error calculation.

Run `python -B chronology/weights.py` at the repository root. The program uses only the published class summaries. It checks weighted means, class sizes, the original balanced scores and both exact crossings against 10,001 weights each. The comparison changes no fitted predictions, sign definitions or earlier decisions.
