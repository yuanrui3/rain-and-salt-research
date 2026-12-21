# Does the 5 mm improvement survive a change of width?

**The [primary test](WidthPlan.md) passed.** At the original analytic placement, Area had to give strictly lower mean squared lighting response error than Original at every width from 4 through 6 mm under both groups of lights. Each texture kept the same 672 bytes at every width.

Across the three materials and sixteen placements, 76 of the 85 [earlier wins](RefineResults.md) at 5 mm survived the entire interval. These are repeated measurements of one synthetic stamp. The range is a sensitivity test and has no camera calibration.

![Error ordering by square width for each light group, material and texture placement](width.svg)

## The original analytic placement

* **In-plane lights** passed the width test. Equality over 0 to 10 mm — 0.1015285 mm (multiplicity 1), 9.8170677 mm (multiplicity 1).
* **Off-plane lights** passed the width test. Equality over 0 to 10 mm — 1.9557574 mm (multiplicity 1).

Equality locations above are midpoints of certified intervals rounded to seven decimal places in millimetres. The decisions use the unrounded brackets and exact endpoint tests.

## All placements

Each row covers 16 placements. Retained counts prior wins that survived from 4 through 6 mm. The two interval columns count all strict wins on those closed intervals. The next two columns count differences between the earlier RMS tolerance and the exact signs. Roots counts cases with at least one isolated equality on 0 to 10 mm. Flat counts cases tied throughout.

| Material | Lights | Prior wins | Retained | 4–6 | 0–10 | Changed at 0 | Changed at 5 | Roots | Flat |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| analytic | plane | 13 | 11 | 11 | 0 | 0 | 0 | 16 | 0 |
| analytic | outside | 15 | 13 | 13 | 4 | 0 | 0 | 12 | 0 |
| table | plane | 16 | 16 | 16 | 3 | 0 | 0 | 13 | 0 |
| table | outside | 13 | 12 | 12 | 2 | 0 | 0 | 13 | 0 |
| neural | plane | 15 | 12 | 12 | 4 | 0 | 0 | 12 | 0 |
| neural | outside | 13 | 12 | 12 | 1 | 0 | 0 | 14 | 0 |

The [archive](width.txt) lists material, offset, lights, old and exact decisions at 0 and 5 mm, both interval decisions, open-interval signs, root brackets with multiplicities and polynomial coefficients in ascending order. Negative favours Area. The width variable is in units of 10 mm. Each bracket spans at most 10 / 2²⁴ mm. The certificates apply to the computed binary light values and centred bilinear averages. Neither hardware interpolation nor human perception was evaluated.

Run `python -B hodge/width_score.py` and `python -B hodge/test_width_report.py`.
