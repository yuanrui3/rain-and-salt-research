# Predicting which rankings change when frost is rounded

At sixteen bits a signed interval calculation identified all nine storm pairs whose shading rankings changed and all 155 whose rankings stayed the same. At eight bits it identified only 15 of 84 changes and left 71 pairs unresolved. **Every definite decision agreed with replay on these previously examined synthetic inputs.**

## What the prediction knows

For each history, schedule and fitted arm, we know the continuous frost fraction and its rounded code. The [earlier local calculation](FrostLocal.md) knew only the maximum rounding distance. Here the signed displacement tells us which way each input moved. We froze both sets of predictions before checking the corresponding rounded shader outputs. Previous work had already revealed how many pairs changed rankings.

For each pair we compare the higher and lower training weights on drift, the RMS change in a weather contrast when an update moves. A gap above 10⁻⁹ means higher drift and a gap below −10⁻⁹ means lower drift. The closed interval between those boundaries counts as a tie. A pair changes if either the roughness or normal label differs from its continuous label.

| Bits | Group | Pairs | Actual changes | Flagged changes | Confirmed agreement | Unresolved | Unsigned agreement | Lost vs unsigned |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 8 | All | 164 | 84 | 15 | 78 | 71 | 63 | 0 |
| 8 | Active | 101 | 84 | 15 | 15 | 71 | 0 | 0 |
| 16 | All | 164 | 9 | 9 | 155 | 0 | 125 | 0 |
| 16 | Active | 101 | 9 | 9 | 92 | 0 | 62 | 0 |

Active means positive reference coverage somewhere. The unsigned control uses the same actual rounding distances with the earlier absolute derivative limits. It can establish agreement only. The signed method retained all its successes. In a follow-up, [repeats within arms](FrostCancel.md) settled 47 of the 71 unresolved byte cases. [Equal signed counts across arms](FrostShared.md) settled the remaining 24.

## How a change can be definite

For each site, bound the derivative of the neural correction over the interval between the two frost inputs. Propagate signed intervals through the two tanh layers and the clipping and coverage operations. For the unnormalized normal v, its unit direction has derivative

    v′ / ‖v‖ − v (v · v′) / ‖v‖³.

The third coordinate of v is one, so the denominator stays positive. Multiply each derivative interval by the signed input displacement. Sum those changes using the signs of the late minus early weather contrast and add them to the continuous signed field. Bound squared lengths, average over the 16 sites, take square roots and subtract the two RMS intervals.

A change is definite when either channel’s interval excludes its original label. Agreement requires both intervals to allow only their original labels. For example, a strictly positive original ranking can be ruled out even if the interval still allows both a tie and a negative ranking.

## Checks and limits

The [design](FrostSignedPlan.md) preceded this calculation. The [reader](frost_signed.py) found zero measured gaps outside the numerical intervals and zero excluded measured labels across 656 channel comparisons. The [tests](test_frost_signed.py) checked 48 continuous derivative samples against independent centered differences at 70-digit precision. Run `python -B penalties/test_frost_signed.py`.

The interval derivation assumes real arithmetic. The implementation uses ordinary floating point without outward rounding. This is a numerical check on one frozen neural material with known reference coverage. It says nothing about perception or performance on unseen inputs. A [first-order comparison](FrostPoint.md) examines what happens when a prediction must give a single answer.
