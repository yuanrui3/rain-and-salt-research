# An unloaded sample can precede release by almost a second

**At 16 ms spacing, all 16 starting phases reported release too early when the first unloaded sample counted as release.** Requiring clearance instead eliminated early estimates without adding missing estimates. One phase matched the dense release tick and the other 15 lagged by at most 15 ms. This passes the [primary comparison](SamplingPlan.md).

The [isolated pilot](PilotResults.md) first showed sustained clearance at tick 1507, after the last loaded interval at 1499. Sampling changed only which observations the reader received. No simulation was repeated.

## What the sample clock hid

At 9 ms spacing, no phase saw an unloaded reading between two loaded readings. One phase sampled load at ticks 556 and 565 and then sampled no further load. It would declare release at 574, **933 ms early**. The other phases missed the brief interruptions. At 8 and 10 ms every phase saw an interruption. Seeing no interruption provides little evidence of smooth contact when the observation clock follows the interruption period.

| Spacing (ms) | Phases seeing interruption | Early through 1499 | Early 1500–1506 | Exact | Late | Largest non-early delay (ms) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 | 0 | 0 | — |
| 8 | 8 | 8 | 0 | 0 | 0 | — |
| 9 | 0 | 1 | 6 | 1 | 1 | 1 |
| 10 | 10 | 10 | 0 | 0 | 0 | — |
| 16 | 16 | 16 | 0 | 0 | 0 | — |
| 17 | 17 | 17 | 0 | 0 | 0 | — |
| 33 | 11 | 11 | 5 | 0 | 17 | 25 |
| 50 | 50 | 50 | 0 | 0 | 0 | — |

The timing columns describe the first unloaded sample after observed loading. A dash means every estimate was early. No hit estimate was missing under any rule. Both miss runs correctly produced no release estimate.

For **both clearance rules**, every spacing k gave zero early estimates, one exact estimate, k − 1 delayed estimates and a maximum delay of k − 1 ms. The retrospective rule requires three clear observations and backdates to the first. Its reported timestamp is not the time at which a live observer could confirm it.

The [reader](sampling.py) and a separate sample-index calculation agreed on all phases in all four histories. The storage variants matched exactly and are counted once. These are clock offsets on one inspected synthetic history, not independent trials or estimates of sensor performance. The original records remain nonpublic. The public fixtures check the reader but cannot reproduce these counts from raw data. Given the published totals and timing statements, a [separate calculation](SamplingSummary.md) reproduces every row without those logs.
