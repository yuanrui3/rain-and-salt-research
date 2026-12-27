# Which brightness rankings survive an unknown tone curve?

At one fixed point, compare all seven [nominal DTU patterns](DTULights.md) in one channel. Even without a calibrated response curve, **six of the 20 strict rankings allowed by lamp inclusion are impossible** under a shared additive lighting model. All other 14 have positive examples. These are counts of possible orders. We did not score photographs.

## Two comparisons must agree

Suppose lamp contributions are nonnegative and stable. Add the same background to every reading and apply one strictly increasing function. Consider only cases with seven distinct outputs.

Lighting more lamps without turning any off cannot lower the reading. This gives two increasing chains, 1 to 2 to 3 to 4 and 7 to 6 to 5 to 4. Interleaving the two triples before their common maximum gives 20 rankings.

Going from 1 to 2 adds the same middle band as going from 7 to 6. Before the tone curve, the difference between 1 and 7 therefore equals the difference between 2 and 6. After the curve their signs must still match. A ranking of 1, 7, 6, 2, 3, 5, 4 from darkest to brightest obeys both chains but violates this condition.

The [calculation](dtu_order.py) gives explicit positive responses for the five bands for every order satisfying both tests. For example, assign totals 1, 1, 1, 1 and 4 from top to bottom. Patterns 1, 2, 3, 7, 6, 5 and 4 then have responses 2 through 8 in that order. A common offset or monotone remapping preserves this order.

## If one reading is missing

Remove one pattern. Count distinct orders of the six remaining readings that extend to a strict seven-pattern order. Count how many force a unique insertion rank for the missing reading and the largest number of possible ranks for any one retained order.

| Missing | Inclusion orders | Unique | Max ranks | Additive orders | Unique | Max ranks |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 4 | 4 | 10 | 7 | 3 |
| 2 | 10 | 4 | 4 | 9 | 4 | 2 |
| 3 | 10 | 4 | 4 | 7 | 3 | 4 |
| 4 | 20 | 20 | 1 | 14 | 14 | 1 |
| 5 | 10 | 4 | 4 | 7 | 3 | 4 |
| 6 | 10 | 4 | 4 | 9 | 4 | 2 |
| 7 | 10 | 4 | 4 | 10 | 7 | 3 |

Pattern 4 must rank highest, although [an unknown background](DTUOffset.md) can leave its exact linear value ambiguous. Conversely, adding information can reduce the number of uniquely placed cases because some retained orders cease to be possible. The denominators matter.

Run `python -B motion/test_dtu_order.py`. The [independent check](test_dtu_order.py) scales every strict gap to at least one by multiplying the band responses by a common positive factor. It then eliminates variables from the inequalities with integer arithmetic and tries every insertion into every permutation of the retained readings. The [plan](DTUOrderPlan.md) excludes ties, clipping and changing gains. A violation calls at least one assumption into question. Agreement at a single point does not calibrate the camera or certify joint consistency across points. A [two-point example](DTUShared.md) passes both local checks but violates a shared response.
