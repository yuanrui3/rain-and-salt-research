# Should every night use the same reference step?

When we averaged all 16 surface combinations, **all twelve material rankings survived a uniform change of reference**. We kept the forecasts and both materials fixed. Only the analytic replay used for scoring switched between two-second and ten-second integration. Changing the reference separately for selected nights could reverse one of those twelve rankings.

## Why a common change can miss a reversal

Consider the two-second forecast with an arrival frost reading under the four lights outside the viewing plane. The score is neural minus lookup mean absolute error in the signed effect of weather order on the response to defrost. A negative score favors the neural material. We compare the same predictions with two different analytic targets, averaged over all patterns and sampling grids.

| Choice of reference | Gap in millionths of signal |
|---|---:|
| Two seconds throughout | −5.55 |
| Ten seconds throughout | −4.57 |
| Smallest possible gap with one choice per night | −10.82 |
| Largest possible gap with one choice per night | +0.70 |

The network won with either uniform reference. Some nights shifted toward the network and others toward the table. Switching the **35 most influential nights** toward the table was enough to reverse the ranking. No set of 34 nights sufficed. We selected these nights using their scores. This is a worst case, with no probability assigned to the selection.

Each change applies to both methods, every pattern, grid, lamp and site and the entire weather and action contrast for one night. To find the minimum switch count, sort the shifts toward the competing method from largest to smallest. At a fixed count, replacing a smaller shift with a larger one cannot weaken the challenge. For the unrestricted extremes, choose each night’s smaller or larger gap independently. Different comparisons may require different choices.

## All exceptions across surface weightings

The [three surface weightings](FullCross.md) reuse the same 512 synthetic training nights. Each row below admits a reversal by changing whole nights. In the other 30 comparisons, even the most unfavorable mixture retained the original strict preference. The last two columns give the effects of switching every night together and the minimum number of selected nights needed to reverse the preference. The minimum for losing a strict preference was the same here.

| Source step | Lights | Arrival frost | Surface weighting | Uniform switch reversed | Fewest nights |
|---|---|---|---|---|---:|
| 2 s | Outside | Included | Assigned | No | 13 |
| 2 s | Outside | Included | Diagonal | No | 12 |
| 2 s | Outside | Included | Full | No | 35 |
| 10 s | Plane | Omitted | Diagonal | No | 23 |
| 10 s | Outside | Included | Assigned | Yes | 4 |
| 10 s | Outside | Included | Diagonal | Yes | 5 |

[Plan](CrossReferencePlan.md) · [Complete scores](reference_switch.txt) · [Why target choice matters](CrossOffset.md)

Run `python -B availability/test_reference_switch.py` and `python -B availability/reference_switch_score.py`. In the output, matched and alternate refer to the original and exchanged reference steps. The target distance is the mean absolute change in the analytic interaction. Low and high use a separate choice for each night. Lose and reverse use a sign tolerance of 10⁻¹⁰. A, D and F denote the assigned, diagonal and full weightings.

We matched training IDs, initial conditions, ordered forcing with durations, coarse outputs and the endpoint columns in both files. The parked and idle commands and the 180-second observation time follow the [export schema](../DATA.md). There is no independent command clock in these files. The two numerical references need not bracket the true response. This exercise cannot establish physical accuracy, convergence or visible differences.
