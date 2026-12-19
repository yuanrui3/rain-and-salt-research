# Does reference time resolution explain the history advantage?

[Comparison](replay.py) · [Independent recurrence](audit.py) · [Full report](results.txt)

**Under wind, the difference persisted.** On 96 reused training storms, the three-reading physical fit reduced thickness error by 0.00963818 mm relative to the last reading when scored against the continuous cell solution. With two-second labels it reduced error by 0.00963744 mm. The gains over a fixed exposure of 0.5 were 0.05869112 and 0.05868933 mm respectively. In still air the last-reading and three-reading estimators tied exactly under both references, at both grid sizes.

## One change in the experiment

We inferred each exposure once from the same noiseless pre-skip triplets. The 16 underlying training exposures fall between candidate points. We held all predictions fixed. We then replayed the initial state, three hourly blocks and both weather orders at true exposure with two-second steps. The signed order effect is wet-first thickness minus dry-first thickness. The error is the absolute difference from that signed reference contrast. The final weather matches across the two orders.

| Windy prefix, 4,096 candidates, three readings | Continuous reference | Two-second reference |
|---|---:|---:|
| Thickness MAE, mm | 0.009803637 | 0.009804337 |
| Signed order-effect MAE, mm | 0.005281282 | 0.005280888 |
| Neural roughness MAE | 0.000535352 | 0.000536136 |
| Neural normal angle, degrees | 0.015632592 | 0.015630506 |
| Table roughness MAE | 0.000352081 | 0.000353654 |
| Table normal angle, degrees | 0.010481998 | 0.010478204 |

With exact exposure the continuous prediction matched the continuous target. Its absolute thickness difference from the two-second target averaged 0.000037809 mm in wind. This discrepancy captures numerical integration in a single synthetic equation. Both calculations could share the same physical error.

Each reference supplied its own true coverage to both materials and its own packed frost to the analytic target. Predictions used their original packed frost at the same 16 surface coordinates. In wind, 6 of 3,072 branch endpoints changed their cover byte and 6 changed their frost byte. In calm air the counts were 11 and 4. No endpoint switched between active and inactive support. The two counts can overlap. A stable support mask does not guarantee that fine detail looks stable to a viewer.

## Decision and uncertainty

The continuous dense history fit reduced mean thickness error by 49.57% against last alone. Its paired 95% storm interval for history minus last was [−0.012979, −0.006652] mm. This check uses seed 41904 and 5,000 resamples. The earlier exposure report used seed 7411 for a slightly different percentile estimate on the same storms. Neural roughness error fell by 0.000172268. The screen required gains over the last reading of at least 0.005 mm and 10%, an interval upper bound below zero, lower neural roughness error, lower thickness error than fixed exposure and both thickness gains to persist under replay. All conditions held. Keep the dense control because both [cheaper-fit roughness margins](../inverse-cost/README.md) remain unresolved. No player intervention, images or held-out data entered this experiment. The continuous results were known before this check.

## Reproduction

Run `python -B integration/replay.py` from the repository root. The script checks the continuous scores against the [six archived metrics](../inverse-cost/results.txt) and the earlier four state and neural metrics. A separate scalar recurrence checks heat and rime at 32 endpoints to absolute tolerance 1e−10. This crosses storms 0, 31, 64 and 95 with sites 0 and 15, both forecast orders and both wind conditions. Direct scalar sums check the dense history fit's two physical scores on all 96 storms per condition.
