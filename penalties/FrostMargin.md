# How far were the rankings from a tie?

At sixteen bits, 155 of 164 synthetic storm pairs retained both continuous drift rankings. **A bound using the change in the signed fields proved agreement for 140 of those 155 pairs.** Comparing drift magnitudes separately proved two more. The remaining thirteen agreed even though neither bound established that they would.

## A sufficient test

For each arm let C be its continuous late minus early change in the weather contrast and B the corresponding field with rounded frost. Use the RMS norm over registered sites with vector components summed within each site. Write the continuous gap as higher-weight drift minus lower-weight drift. Let g be this gap and h the rounded gap.

    |h − g| ≤ sum over arms of |‖B‖ − ‖C‖|
            ≤ sum over arms of ‖B − C‖.

The first inequality follows by subtracting the two changes in magnitude. The second follows from the reverse triangle inequality. If either bound is strictly below the distance from g to the nearest boundary of the tie interval [−10⁻⁹, 10⁻⁹], then the label must agree. The test can be inconclusive even at exact equality. Both bounds require access to continuous outputs. A [global derivative bound](FrostInputBound.md) and a [local alternative](FrostLocal.md) use the continuous outputs without evaluating the rounded fields first.

| Frost bits | Channel | Agreed | Field bound | Magnitude bound | Unproven by either |
|---|---|---:|---:|---:|---:|
| 8 | Roughness | 80 | 64 | 64 | 16 |
| 8 | Normal | 84 | 67 | 67 | 17 |
| 8 | Both | 80 | 64 | 64 | 16 |
| 16 | Roughness | 157 | 146 | 146 | 11 |
| 16 | Normal | 157 | 140 | 143 | 14 |
| 16 | Both | 155 | 140 | 142 | 13 |

## Size of the disagreements

Each number below is a maximum in millionths of its channel’s units. The first two columns use all disagreements. The last restricts to switches from strictly lower to strictly higher or vice versa. Maxima in different columns can come from different pairs.

| Frost bits | Channel | Absolute gap change | Absolute continuous gap | Absolute continuous gap on reversals |
|---|---|---:|---:|---:|
| 8 | Roughness | 1943.495162152 | 429.360452367 | 167.505713722 |
| 8 | Normal | 311.151530920 | 72.437934311 | 27.505267830 |
| 16 | Roughness | 5.186178008 | 3.104803159 | 3.104803159 |
| 16 | Normal | 1.379028440 | 0.664436206 | 0.664436206 |

The [design](FrostMarginPlan.md) followed the [precision sweep](FrostDepth.md). The [calculation](frost_margin.py) checks both inequalities and every label and certificate against separate 160-digit arithmetic on the same fields. The planned 60-digit calculation agreed on all storm data but rounded the square root of the squared binary threshold slightly upward in a constructed exact tie. Increasing precision resolved that control. The decision threshold and storm results stayed unchanged. Run `python -B penalties/test_frost_depth.py` for both tables. These are numerical checks on reused synthetic storms with fixed reference coverage. The margins do not measure perceptual differences.
