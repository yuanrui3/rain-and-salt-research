# Turning down the weight of the overhead lamp

With the overhead lamp weighted at one third, the maximum code difference rule gives the same counts as ignoring it. **No weight from zero through one increases the number of robustly correct decisions.** A weight just above one third already permits 12 wrong decisions.

Here the weight multiplies a residual in the decoder, after rounding. It does not change the brightness or [lamp calibration](RingSharedLamp.md). We return to independent errors of up to 1% per reading at unit gain. All other assumptions follow the [original template comparison](RingDecode.md).

| Weight | Strictly correct | Tie at worst | Wrong possible |
|---|---:|---:|---:|
| 0 through 1/3 | 356 | 28 | 0 |
| Above 1/3 through 1/2 | 356 | 16 | 12 |
| Above 1/2 and below 2/3 | 356 | 0 | 28 |
| Exactly 2/3 | 230 | 126 | 28 |
| Above 2/3 and below 1 | 236 | 70 | 78 |
| Exactly 1 | 21 | 285 | 78 |

Each row counts 96 panels under each of four actual and bank material combinations. The 384 comparisons reuse the same surfaces and histories. The [separate counts](ring-weight.txt) give the same negative result within each combination. At one third, for example, each combination has 89 strictly correct panels, seven worst-case ties and zero possible strict errors.

## Checking every real weight

For one opposing template, track its distance and the three correct-template distances. The margin against this opponent is its distance minus the smallest of the other three. Minimize over opponents. For each opponent the side and overhead readings are independent. Build one set of four distances for the side readings and another for the overhead readings.

Process one coordinate at a time. For each possible observed code update all four distances by taking coordinatewise maxima. A profile with a smaller or equal opposing distance and three larger or equal correct distances is at least as damaging as the profile it dominates. This ordering survives all future maxima and nonnegative weights. Discarding dominated profiles preserves the minimum margin.

Combine each retained side profile with every retained overhead profile. Each template distance is now max(a, wb), with a and b nonnegative integers and w the overhead weight. The sign of the margin can change only when the ordering of these constants and lines changes. Compare every relevant ratio a/b, both endpoints and a midpoint of each open interval. A tie at a breakpoint can have different counts from both neighboring intervals.

The [calculation](ring_weight.py) checks the worst margin with a separate count of integer vectors outside template balls at weights zero, one third and one. It also compares small boxes against direct enumeration. The [plan](RingWeightPlan.md) addresses this decoder on previously inspected synthetic signals. Other decision rules may behave differently.

[Summing absolute differences](RingSum.md) also permits wrong decisions.
