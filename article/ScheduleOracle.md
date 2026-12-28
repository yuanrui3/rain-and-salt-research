# What changes if we choose the update time separately for each storm?

[Plan](ScheduleOraclePlan.md) · [All timing bounds and pair counts](schedule-oracle.txt) · [Replay](schedule_oracle.py) · [Independent checks](test_schedule_oracle.py)

A common update time favored the coarse solver over every fitted correction on both shading errors. With the answer available in advance, choosing early or late separately for each storm pair let five corrections beat the solver on roughness and four on normals. **Thickness stayed worse even if we could also choose a different correction on every pair.**

We used the original 164 inspected synthetic pairs, ten-second reference coverage and byte frost. Each error compares predicted and reference wet-first minus dry-first contrasts, with absolute differences for scalars and Euclidean distances for normals. For shading we average the distances at all sixteen sites before choosing a time. The same schedule applies to both histories.

## Two different timing questions

Each entry is fitted minus coarse mean error in millionths of the corresponding dimensionless measure. Negative favors the fitted model. The [fit names](../penalties/objective.py) identify training weights. The higher interaction penalty is **both** and the lower is **main**.

| Fit | Roughness, common | Roughness, per pair | Normal, common | Normal, per pair |
| --- | ---: | ---: | ---: | ---: |
| endpoint | +96.522 | −13.169 | +8.817 | −1.656 |
| history | +85.932 | −31.797 | +9.747 | −1.920 |
| schedule | +61.120 | −55.932 | +7.322 | −3.305 |
| both | +105.248 | −50.020 | +11.677 | −1.669 |
| main | +121.690 | +7.299 | +11.395 | +1.404 |
| scaled | +104.042 | −12.902 | +9.967 | +0.427 |

Let A and B be the two errors on a pair. Choosing one time for everyone minimizes the mean of A − B over the two times. Choosing within each pair averages the minima of A − B instead. Allowing separate times for the two models averages min A − max B. The latter two scores agree for shading because the coarse solver produced the same material at both times. Each shading column here optimizes one channel. A [joint calculation](ScheduleJoint.md) tests whether one choice can help both.

For the higher penalty, even the normal error gain hides frequent reversals. With pair-specific timing, 30 pairs favored the correction, 103 tied within 10⁻⁹ and 31 favored the solver. The sizes of those errors determined the mean.

## How far can hindsight go?

We also minimized over all six corrections and both timings on each pair and forced the solver to take its worse timing. Mean thickness contrast error still exceeded the solver’s by **0.00057362 mm** against the ten-second reference and **0.00057242 mm** against the two-second reference. These strengthen the [aggregate comparison](Schedules.md) on this sample. The archive gives all selection counts. We assigned exact ties to the first listed fit and then the earlier time. The selector uses reference errors that a running simulation would have to predict.
