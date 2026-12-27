# Which weather event benefits most from smaller steps?

**With an hourly step limit, refining the dry event alone saved the most thickness contrast error.** At the ten-second reference it saved 3.198 µm versus 3.084 µm for the initial preparation. Yet the [whole prefix](Results.md) saved 14.430 µm. The savings from separate repairs do not add up. A [single omitted storm pair](EventInfluence.md) could reverse the ranking of the dry spell and preparation.

The [design](EventRepairPlan.md) keeps 164 previously examined synthetic storm pairs. Each pair sees the same preparation P, then wet W and dry D in opposite orders, then a shared interval S. Repairing W means using smaller steps for the wet event in both histories, even though its chronological position changes. We always measure wet-first minus dry-first thickness. The loss is the mean absolute error in this contrast against an unsplit fine reference, with equal weight on the early and late schedules and on each pair.

## What depends on earlier repairs?

With hourly coarse steps the dry event saved error under every combination of earlier repairs, for all three references. Each other event could help or hurt. At the ten-second reference, refining just the wet event saved 0.113 µm. Refining it after all three other events saved 11.820 µm.

With a 60-second coarse limit, only preparation saved error when refined alone. The wet event then had the largest average saving over repair orders. In this control, preparation always helped and the other three events could help or hurt. A rule based on the hourly result would therefore choose the wrong first event for this setting.

All entries below are in micrometres. Alone compares each repair to no repairs. The order average gives each of the 24 permutations equal weight, the Shapley allocation. The last columns give the smallest and largest marginal savings over all sets of previously repaired events. Negative values mean the loss grew.

| Fine / coarse | Event | Alone | Order average | Minimum | Maximum |
|---|---|---:|---:|---:|---:|
| 10 s / 1 h | P | 3.084253 | 2.401275 | -0.220135 | 3.084253 |
| 10 s / 1 h | W | 0.112839 | 5.365361 | -0.161319 | 11.820320 |
| 10 s / 1 h | D | 3.198207 | 6.944348 | 0.095313 | 11.844188 |
| 10 s / 1 h | S | -0.047872 | 0.039546 | -0.285375 | 0.320352 |
| 2 s / 1 h | P | 3.089866 | 2.407610 | -0.218675 | 3.089866 |
| 2 s / 1 h | W | 0.107462 | 5.378290 | -0.170157 | 11.856232 |
| 2 s / 1 h | D | 3.188705 | 6.952765 | 0.081659 | 11.875184 |
| 2 s / 1 h | S | -0.048679 | 0.039807 | -0.286428 | 0.321905 |
| Continuous / 1 h | P | 3.091271 | 2.409193 | -0.218311 | 3.091271 |
| Continuous / 1 h | W | 0.106113 | 5.381520 | -0.172375 | 11.865214 |
| Continuous / 1 h | D | 3.186325 | 6.954870 | 0.078240 | 11.882940 |
| Continuous / 1 h | S | -0.048880 | 0.039872 | -0.286693 | 0.322292 |
| 10 s / 60 s | P | 0.043844 | 0.044166 | 0.009811 | 0.063811 |
| 10 s / 60 s | W | -0.016663 | 0.088374 | -0.021491 | 0.216198 |
| 10 s / 60 s | D | -0.014364 | 0.082605 | -0.047542 | 0.202764 |
| 10 s / 60 s | S | -0.010161 | -0.000742 | -0.012720 | 0.012883 |

## Mean contrast error for every repair set

| Finer events | 10 s / 1 h | 2 s / 1 h | Continuous / 1 h | 10 s / 60 s |
|---|---:|---:|---:|---:|
| None | 14.750530 | 14.778472 | 14.785456 | 0.214403 |
| P | 11.666278 | 11.688605 | 11.694185 | 0.170560 |
| W | 14.637691 | 14.671010 | 14.679343 | 0.231066 |
| PW | 11.827596 | 11.858763 | 11.866560 | 0.190044 |
| D | 11.552323 | 11.589767 | 11.599131 | 0.228768 |
| PD | 11.570965 | 11.606946 | 11.615945 | 0.218102 |
| WD | 3.090706 | 3.103871 | 3.107164 | 0.076166 |
| PWD | 0.320352 | 0.321905 | 0.322292 | 0.012883 |
| S | 14.798402 | 14.827151 | 14.834336 | 0.224564 |
| PS | 11.951652 | 11.975034 | 11.980878 | 0.181273 |
| WS | 14.599001 | 14.632206 | 14.640511 | 0.241722 |
| PWS | 11.844188 | 11.875184 | 11.882940 | 0.202764 |
| DS | 11.600185 | 11.637557 | 11.646903 | 0.226010 |
| PDS | 11.820320 | 11.856232 | 11.865214 | 0.216198 |
| WDS | 2.873101 | 2.884739 | 2.887649 | 0.063811 |
| PWDS | 0.000000 | 0.000000 | 0.000000 | 0.000000 |

The [calculation](event_repair.py) uses a tree of partial replays and checks all four archived cases. The [second traversal](test_event_repair.py) reads each event from the wet-first history and explicitly reverses W and D for the other history. The two routes agreed on the final branch states to 10⁻¹⁰ absolute. Both use the same solver. Equal weighting by size of the previously repaired set reproduced the permutation averages. The allocations sum to the loss reduction within 10⁻¹² mm.

Event lengths and solver costs differ. These results describe numerical error, without measuring runtime, material fidelity or the physical importance of dry weather.
