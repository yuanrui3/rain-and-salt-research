# Losing a label and losing a timestamp have different effects

Suppose glass clears at 6.025 s. We want the alarm rate over the following two seconds. The images at 7 and 8 seconds have verified clear glass and both predictors supplied probabilities. **Can we score recovery?** Sometimes the answer depends on what was recorded at 6 seconds.

| Evidence in the 6 s slot | Current labels usable for scoring, out of five | Recovery comparison |
|---|---:|---|
| Uncertain glass, exposure known to end at 6.000 s | 4 | Valid, two samples |
| No image receipt, only the 50 ms slot is known | 4 | Unresolved |
| Verified clear glass, exposure ends at 6.040 s | 5 | Valid, three samples |

With the earlier exposure the shutter closed before recovery. With the later exposure it opened at 6.036 s, during recovery. Both fit the same slot. Removing the receipt makes the two schedules indistinguishable to the evaluator. At the level of these schedules the same invented alarm vectors give a paired difference of zero with two recovery samples and +1/3 with three. This construction makes no assertion about the contents of any missing message in a recording.

## The first prediction failed

The [original test](ReviewScorePlan.md) assumed that keeping the two recovery images from the complete fixture would suffice. The first run stopped when the evaluator declined such a comparison. We recorded a [follow-up explanation](ReviewClockNote.md) before counting the disagreements. The estimator, exposure rules, schedule combinations and alarm vectors stayed fixed.

For each of five slots we supplied one of six conditions. The resulting 7,776 schedules are a stress test of the interface. Their frequencies say nothing about road data.

| Original recovery images with paired support | Schedules | Result if only those rows were used |
|---|---:|---|
| Neither | 3,456 | No rate |
| Only 7 s | 1,728 | A minus B = +1 |
| Only 8 s | 1,728 | A minus B = −1 |
| Both | 864 | A minus B = 0 |

In **144 of the 864** nominally complete schedules the 6 s image receipt was missing. The original index rule disagreed with the evaluator in exactly those cases. The other four slots have 6, 2, 2 and 6 permissible choices respectively when the 7 and 8 s images must both qualify. All 720 remaining comparisons were ties. The evaluator withheld the rate for both predictors in every incomplete or uncertain case. Silently keeping a single image would favor opposite methods depending on which image survived.

Current-label coverage followed a different pattern. The counts with zero through five paired current samples were 1024, 2560, 2560, 1280, 320 and 32. A glare dispute alone preserved a known glass label but disqualified a clean control. Blade overlap or disagreement on obstruction withheld that label. A short-history image retained its assessment but had no prediction.

## Reproduction and scope

Run `python3 -IB test_review_pair.py` and `python3 -IB test_review_score.py` here. The [adapter](review_score.py) joins the [two reviews](Review.md) to the complete roster and passes only agreed glass labels into the [existing evaluator](support.py). The [test](test_review_score.py) checks the original index expectation and the separate missing-clock explanation, swapped predictors, changed identities, right censoring and an ambiguous exposure. A second manufactured replay drops a wide-camera record and verifies the following short history. No real drive was scored. The results concern a particular scheduled comparison, with independent clearance and a single transition assumed.
