# When less stable shading also became less accurate

**Five of 164 synthetic storm pairs showed all six changes.** With a higher training weight, the predicted effect of weather order on ice thickness became steadier and more accurate. At the same time, the roughness and shading normal contrasts both became less stable and less accurate.

The [earlier analysis](JointAccuracy.md) identified nine pairs with the first four changes, before checking shading accuracy. In the primary comparison, both material errors rose on five of those nine, both fell on three, and roughness error fell while normal error rose on one. The same direction of drift can therefore accompany either direction of error.

## What was compared

The [retrospective plan](AccuracyTransferPlan.md) keeps both schedules, all 16 sites and the original cross-fitted predictions. For each schedule, subtract dry-first from wet-first at the same site. Compare the result with the corresponding contrast from the analytic material driven by the ten-second reference simulation. Use absolute error for roughness and Euclidean distance between contrast vectors for normals. Average these distances over sites and schedules. The signed contrasts themselves can cancel if averaged first.

Drift measures the effect of moving the update. A prediction can change a great deal between schedules while staying close to the reference on average. We compare the higher weight with the lower weight, using a tie band of 10⁻⁹ in each quantity’s own units. All results here use eight-bit frost. The target is fixed throughout.

## Keeping the original nine pairs

Both weather histories had positive reference coverage in all nine pairs. None had coverage in just one or neither history. The table crosses the prediction material with the source of its ice coverage. Reference coverage was supplied separately for each history. Predicted coverage came from the predicted state for each history and schedule.

Each group of three numbers gives counts with **lower, tied and higher normal error**, in that order. The column identifies the direction of the roughness error change.

| Prediction material | Coverage | Lower roughness error | Tied roughness error | Higher roughness error |
|---|---|---|---|---|
| Neural | Reference | 3 / 0 / 1 | 0 / 0 / 0 | 0 / 0 / 5 |
| Neural | Predicted | 3 / 0 / 1 | 0 / 0 / 0 | 0 / 0 / 5 |
| Analytic | Reference | 4 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 5 |
| Analytic | Predicted | 4 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 5 |

## Checking all 164 pairs

Both drift increases refer to roughness and normal drift. The six-change count also requires lower thickness drift and error and higher roughness and normal errors.

| Prediction material | Coverage | Both drift increases among nine | All six among nine | All six outside nine | All six overall |
|---|---|---:|---:|---:|---:|
| Neural | Reference | 9 | 5 | 0 | 5 |
| Neural | Predicted | 9 | 5 | 0 | 5 |
| Analytic | Reference | 9 | 5 | 0 | 5 |
| Analytic | Predicted | 9 | 5 | 0 | 5 |

The pattern occurs even with the analytic material on predicted inputs. Its occurrence does not require a neural material. Matching counts alone cannot tell us whether the same five pairs qualified in every condition. A [direct comparison of the input keys](Membership.md) found that they did. The four conditions reuse the same storms and the original nine were selected for their drift directions. These proportions do not estimate rates on new storms. Neither the simulated target nor these numerical comparisons establish what a player would see. A [schedule breakdown](TimingMix.md) checks whether averaging the two errors matters.

## Verification

Run `python -B penalties/accuracy_transfer.py` for the [replay](accuracy_transfer.py) and [counts](accuracy_transfer.txt). The program checks the [old transitions](../coverage/PairResults.md), [pooled errors](../coverage/results.txt) and original nine against the same four-cell predictions. The [second calculation](response_error.py) forms errors separately for the two weather histories before subtraction. Run `python -B penalties/test_response_error.py` for the [constructed examples](test_response_error.py) and `python -B penalties/test_accuracy_transfer.py` for [table checks](test_accuracy_transfer.py).
