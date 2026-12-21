# Does the drift ranking survive diffuse lighting?

Yes, for these four comparisons. On the 164 synthetic storm pairs with eight-bit frost, increasing the training weight on the interaction between weather order and schedule increased directional drift from 58.53 to 69.08 millionths of a unit lamp response. Dropping pair 30 from scoring still reversed the continuous-frost comparison, as in the [original normal scores](Results.md). We did not refit after removing that pair.

At a given site we used one lamp direction for both weather orders and both schedules. We measured the change across schedules in the wet-first minus dry-first response. We squared it before averaging across directions, sites and pairs, then took the square root. All 16 sites per pair were retained. The [plan](LampPlan.md) fixes the inputs, decisions and controls.

| Frost | Pairs | Lower weight | Higher weight | Difference | Unclamped difference | Decision |
|---|---|---:|---:|---:|---:|---|
| Eight-bit | All | 58.53467 | 69.07513 | 10.54046 | 10.62630 | increase |
| Eight-bit | Omit 30 | 55.96320 | 66.97162 | 11.00842 | 11.09611 | increase |
| Continuous | All | 31.94299 | 33.03162 | 1.08863 | 1.06576 | increase |
| Continuous | Omit 30 | 30.12917 | 29.95173 | −0.17743 | −0.21450 | decrease |

All scores are multiplied by one million. Differences subtract the lower-weight score from the higher before rounding. The unclamped control permits negative responses and equals the original chord drift divided by √3. Clamping at zero changed each gap but preserved its sign. The smallest signed gap in magnitude was only 0.17743 millionths. These numbers do not establish visibility, performance on new storms or the response under specular reflection, shadows or any particular sky.

## Checks

The [integral](Hemisphere.md) averages over the upper hemisphere without sampling lamps. We evaluated boundary projections and angle bisectors on separate reconstructions at 52 decimal digits. The original chord scores were recovered. The two paths agreed within 10⁻¹¹ in RMS and gave the same decisions. Recomputing the first and last sites at 72 digits gave 1,312 comparisons within 10⁻²⁵ in mean square. No negative roundoff values occurred. Each site also passed a [separate bound](LampBounds.md) based on the directions that illuminate all four normals.

Identical rankings here do not imply that lighting merely scales normal drift. A [nearly flat constructed patch](Grazing.md) has zero chord drift yet a positive directional mean square with a cubic leading term.

Run `python normal-geometry/lamp_score.py` for the [archive](lamp.txt) and `python normal-geometry/lamp_table.py` for the table. The tests in [test_lamp_decimal.py](test_lamp_decimal.py), [test_lamp_score.py](test_lamp_score.py) and [test_grazing.py](test_grazing.py) use invented inputs.
