# Which minutes should a material check sample?

With eight readings, the best unrestricted schedule distinguished 22 of the 34 ambiguous identities. A single continuous visit distinguished 18. But when we chose the schedule without seeing either branch of the storm being scored, the contiguous visit distinguished **15 versus 9** under the earliest tie rule. Five of those six extra hits came from one storm pair. Other equally good choices on the training data could reverse the result.

## What counts as a hit?

Each of the [34 ambiguous material identities](TransferLight.md) admits two target sequences. They differ under the overhead lamp for exactly one of 184 sampled minutes. A reading queries all 16 centres at a minute. A hit means that the two candidate predictions differ in at least one reading. Identifying the true branch would also require an independent observation of the target. Comparing predictions alone cannot recover information missing from an old save.

We used one schedule for both material directions. We counted each ambiguous identity once, regardless of its family size. A window covers consecutive minutes. An unrestricted schedule may select any distinct minutes. A control spends all readings at the best single minute. All three maximize the number of hits on the available examples. Ties go to the earliest sorted schedule.

| Readings | All examples, window | All examples, unrestricted | Pair omitted, window | Pair omitted, unrestricted |
|---:|---:|---:|---:|---:|
| 1 | 4 | 4 | 0 | 0 |
| 4 | 12 | 14 | 10 | 4 |
| 8 | 18 | 22 | 15 | 9 |
| 16 | 26 | 30 | 21 | 20 |
| 33 | 33 | 34 | 31 | 22 |

Every entry is out of 34. On all examples, minute 21 alone covered four identities. Repeating a noiseless reading there adds nothing. The shortest window covering all changed minutes runs from 9 through 43 inclusive, or 35 readings. Without the contiguity constraint, 20 distinct minutes suffice.

For the last two columns we omitted one original storm pair at a time, keeping all classes from both of its rime families together. We chose the schedule on the remaining pairs and counted only hits on the omitted pair. The totals pool 13 omissions. Five pairs had no ambiguous classes. At budget eight, pair 11 contributed 12 of the 34 classes and five window hits against zero unrestricted hits. The other pairs together contributed ten versus nine. These are retrospective checks on selected synthetic examples whose changed minutes were already known.

## Equally good training schedules give different answers

| Readings | Window range | Unrestricted range | Window mean | Unrestricted mean |
|---:|---:|---:|---:|---:|
| 1 | 0–0 | 0–0 | 0.00 | 0.00 |
| 4 | 10–12 | 3–11 | 11.00 | 5.55 |
| 8 | 15–18 | 9–20 | 16.67 | 12.12 |
| 16 | 19–22 | 14–23 | 21.00 | 18.53 |
| 33 | 30–31 | 20–34 | 30.18 | 21.42 |

For each omission, consider every schedule with the highest training count. The bounds sum the smallest and largest omitted scores over folds. They describe sensitivity to tie choices. They are unavailable to a scheduler that knows only the training examples. The means give each maximizing schedule equal weight within each omission.

For unrestricted schedules, take every minute above the cutoff frequency, then choose enough minutes tied at that frequency to fill the budget. At 33 readings all 13 omissions required slots at zero training frequency. Choosing these unused minutes early can miss late events that occurred only in the omitted pair. There was no such padding at eight readings.

Overlapping ranges alone do not prove that equal scores are possible. We counted the training-optimal schedules at each omitted score and combined those counts across omissions. At eight readings the policies can tie at totals of 15, 17 or 18. Under independent uniform choices among tied schedules within each fold and policy, the window wins about 97.38% of comparisons, ties in 1.63% and loses in 0.99%. At every tested budget above one, either policy can win. These percentages concern random tie choices on a fixed table. They have no interpretation as chances of success on new storms.

## Can a single tie rule still reverse the comparison?

Yes. For eight readings we used **one common priority order** across both policies and every pair omission. For windows, use that order to choose among tied start minutes. For unrestricted schedules, use it to choose among minutes tied at the cutoff. The list below gives the priority prefix. Append every unused minute in ascending order.

| Priority prefix | Window hits | Unrestricted hits | Difference |
|---|---:|---:|---:|
| Natural order | 15 | 9 | +6 |
| 21, 29, 34, 38, 24, 28 | 15 | 20 | −5 |
| 43, 42, 40, 39, 27, 24, 23, 22 | 18 | 9 | +9 |

These are sharp extremes. Even allowing each policy and omission to break ties independently, the earlier bounds limit the difference to 15−20 through 18−9. The two fixed orders attain those endpoints. We searched for these orders using the omitted scores to test sensitivity. They would be inappropriate as evidence for a deployment rule.

[Priority plan](TransferPriorityPlan.md) · [Subset recurrence](transfer_priority.py) · [Witnesses](transfer-priority.txt) · [Independent check](test_transfer_priority.py). The recurrence tracks which minutes have already been placed. Each remaining tied selection takes its first eligible minutes until its slots are full. Orders reaching the same subset have identical remaining choices and remaining slot counts. The check selects schedules directly from each witness and recomputes the outer bounds without assuming that a common priority can attain them.

## Checks and data

* [Schedule plan](TransferSchedulePlan.md), [selection](transfer_schedule.py), [independent optimization](test_transfer_schedule.py) and [schedules](transfer-schedule.txt). Each row gives budget, omitted pair (−1 for all), policy, classes scored, analytic and learned old-label hits, and chosen minutes. The pooled rows sum omitted hits.
* [Tie plan](TransferTiesPlan.md), [cutoff calculation](transfer_ties.py), [independent recurrence](test_transfer_ties.py) and [counts](transfer-ties.txt). Per-fold rows give budget, policy, pair, number of maximizers, minimum, maximum, mean, padding flag and earliest score. Summary rows count schedule ties and varying scores, then sum the remaining fields.
* [Randomization plan](TransferLotteryPlan.md), [exact enumeration](transfer_lottery.py), [polynomial check](test_transfer_lottery.py) and [distribution](transfer-lottery.txt). Each coefficient counts ways to obtain a given total. Comparison counts are window wins, ties and losses, in that order. An independent calculation checks the degree-at-most-34 polynomials at 35 integer points.
