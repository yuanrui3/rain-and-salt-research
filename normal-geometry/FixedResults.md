# Three rankings held for every high lamp. One depended on direction.

In the primary comparison, raising the interaction weight made the weather response **less stable under every lamp within 45 degrees of vertical**. The same result held after omitting pair 30 from scoring, and with continuous frost on all pairs.

The exception was continuous frost with pair 30 omitted. Averaging over the upper hemisphere had favored the higher weight. A lamp directly overhead favored the lower weight. Moving it 45 degrees toward negative x reversed the ordering again. The normal fields stayed fixed. Both lamps faced every tested normal, so cutting negative intensities to zero cannot explain the reversal.

![Three uniform increases in drift and one direction-dependent result](fixed.svg)

## Comparison

The [earlier study](LampResults.md) averaged a squared change in diffuse response over the upper hemisphere. Here the same **single** lamp illuminated every history, update schedule, site and storm in a comparison. We subtracted the lower-weight mean squared drift from the higher-weight one. Positive means more drift under the higher weight. The sign agrees with an RMS comparison at a given direction, but the gap itself has squared response units.

The two lamp coordinates x,y specify the direction (x,y,1) normalized to unit length. Each proof covered the entire disk x²+y² ≤ 1. The two counts are the total boundary nodes visited over both signs for each reconstruction. Missing means no checked direction of that sign. A uniform certificate also rules out such a direction anywhere in the disk.

| Frost | Pairs | Gap sign | Can oppose hemisphere mean? | Positive example | Negative example | Nodes |
|---|---|---|---|---|---|---:|
| Eight-bit | All | positive | no | (0, 0) | missing | 8 / 8 |
| Eight-bit | Omit 30 | positive | no | (0, 0) | missing | 8 / 8 |
| Continuous | All | positive | no | (0, 0) | missing | 8 / 8 |
| Continuous | Omit 30 | mixed | yes | (0, 0) | (-1, 0) | 8 / 8 |

These are example gaps, not estimates of the most extreme values. The two input reconstructions agree to the precision shown.

| Frost | Pairs | (x,y) | First path | Second path |
|---|---|---|---:|---:|
| Eight-bit | All | (0, 0) | +2.592022e-12 | +2.592022e-12 |
| Eight-bit | Omit 30 | (0, 0) | +2.607924e-12 | +2.607924e-12 |
| Continuous | All | (0, 0) | +2.261674e-13 | +2.261674e-13 |
| Continuous | Omit 30 | (0, 0) | +1.510366e-13 | +1.510366e-13 |
| Continuous | Omit 30 | (-1, 0) | -1.368355e-11 | -1.368355e-11 |

## Checks and scope

We followed the [disk protocol](FixedLampPlan.md) on the same 164 previously inspected storm pairs, or 163 after the scoring omission. Every normal passed the angle check. The four initial quadrant tests per sign sufficed without recursive subdivision. Both paths certified the positive sign in the first three comparisons. In the last, neither uniform sign passed and the two explicit directions established opposite signs. An inconclusive bound alone would not have established a reversal.

The [audit](fixed_audit.py) checks each quartic representation at five rational points, enough to identify its coefficients. The [direct calculation](fixed_score.py) evaluates the four original lighting responses at 52 decimal digits for every reported example. Six additional lamp settings check all six independent entries of each symmetric matrix. We recovered the original chord drift from the matrix traces.

As a post hoc check, the first three gap matrices on both paths remained positive definite after subtracting the rounding margin times the identity. The [figure code](fixed_figure.py) checks all three leading principal minors with rational arithmetic. In the mixed comparison the approximating quadratic has a negative definite horizontal block. Completing the square gives the ellipse drawn for the first path. Its displayed boundary is approximate. The signs at the two example lamps use the full rounding allowance.

These are small changes on a synthetic surface. The comparison establishes no visibility threshold, uniform result below the chosen lamp elevation, specular response or performance on unseen storms. See also a [constructed reversal](FixedExample.md) with two simple normal pairs.

## Reproduction

Run `python normal-geometry/fixed_score.py` to regenerate [the exact rational archive](fixed.txt). Run `python normal-geometry/fixed_audit.py`, `python normal-geometry/fixed_table.py` and `python normal-geometry/fixed_figure.py` for the checks, tables and figure. The release checks exact archive reproduction. A change in upstream numerical reconstruction can change a fraction even when the sign stays the same. Certificates refer to the recovered binary inputs. The [field tests](test_fixed_matrix.py) and [disk tests](test_fixed_disk.py) use invented examples.
