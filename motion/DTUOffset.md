# A shared background changes the all-on prediction

In the [nominal DTU diagram](DTULights.md), patterns 1 and 6 switch on complementary sets of lamps. If every reading includes an unknown constant background, adding those two readings counts it twice. With pattern 4 held out, **even all six other patterns together cannot determine the all-on reading**.

To see why, compare a unit background with no response to the lamps against zero background and one unit from each of two lamps, one in the top band and one in the bottom band. Every retained pattern activates exactly one of those lamps. All six readings are one in both cases. Pattern 4 gives one in the first case and two in the second. Its [brightness rank](DTUOrder.md) remains fixed whenever all seven readings differ.

## What an all-off measurement restores

Write P for a measured pattern and D for an additional all-off reading at the same point. Assume stable illumination, linear response and a single unknown additive term across all observations. Then P4 = P1 + P6 − D = P2 + P7 − D. Knowing D restores the five predictable folds of the zero-background calculation. With D unknown, P1 + P6 = P2 + P7 still determines any one of those four from the other three. For example, P1 = P2 + P7 − P6. The [earlier witnesses](DTULights.md) for patterns 3 and 5 keep the background unchanged and still apply.

The zero case fixes the background at zero. The unknown case estimates no separate dark reading. The dark case adds one measured D to the inputs. Full rank includes the target. Input rank excludes it. A dash means exact recovery is impossible for unrestricted nonnegative responses. The last column gives the smallest worst-case error multiplier for an exact linear rule when each input can have an error of up to one unit.

| Case | Target | Full rank | Input rank | Multiplier |
|---|---:|---:|---:|---:|
| zero | 1 | 5 | 5 | 2 |
| zero | 2 | 5 | 5 | 2 |
| zero | 3 | 5 | 4 | — |
| zero | 4 | 5 | 5 | 2 |
| zero | 5 | 5 | 4 | — |
| zero | 6 | 5 | 5 | 2 |
| zero | 7 | 5 | 5 | 2 |
| unknown | 1 | 6 | 6 | 3 |
| unknown | 2 | 6 | 6 | 3 |
| unknown | 3 | 6 | 5 | — |
| unknown | 4 | 6 | 5 | — |
| unknown | 5 | 6 | 5 | — |
| unknown | 6 | 6 | 6 | 3 |
| unknown | 7 | 6 | 6 | 3 |
| dark | 1 | 6 | 6 | 3 |
| dark | 2 | 6 | 6 | 3 |
| dark | 3 | 6 | 5 | — |
| dark | 4 | 6 | 6 | 3 |
| dark | 5 | 6 | 5 | — |
| dark | 6 | 6 | 6 | 3 |
| dark | 7 | 6 | 6 | 3 |

## Why smaller multipliers cannot work

The worst error equals the sum of absolute weights because each input error can take the sign of its coefficient. A matching lower bound follows from a signed test vector. If every retained row applied to that vector lies between −1 and 1, an exact combination producing target value m needs absolute weights summing to at least |m|. Exactness for nonnegative inputs implies the row identity on signed vectors by subtraction.

For target 4 with a measured dark reading, assign two to each outer band, zero to the others and −1 to the background. Every other illuminated pattern gives one, D gives −1 and the target gives three. The three-term rule attains the bound. This signed vector proves a bound on coefficients. It does not describe a physical negative background.

Run `python -B motion/test_dtu_offset.py`. The [calculation](dtu_offset.py) gives weights and witnesses for every fold. The [verifier](test_dtu_offset.py) uses individual lamps, integer minors and error corners. The [plan](DTUOffsetPlan.md) counts errors on D but excludes error on the held-out target. The dark input is hypothetical. No photographs or measured noise levels entered this analysis.
