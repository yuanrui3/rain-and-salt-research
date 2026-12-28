# Mean roughness contrast rose while no retained site increased

[Design](Plan.md) · [Code](compare.py) · [Report](results.txt)

On the [constructed stamp and wash](../footprint/README.md), roughness contrast averaged 0.031143 at eight seconds and 0.040203 at ten seconds. Yet among the 110 points with film under both orders at both times, contrast **fell at 41 and remained unchanged at 69**. The 39 points leaving the shared film set changed the mean enough to reverse its direction. No points entered.

## Separating changes at a point from changes in membership

Subtract the early mean from the late mean. First remove departing points from the early mean. Then compare the same points at both times. Finally add arriving points to the late mean. Values below are rounded independently.

| Contrast on shared film | Total change | Remove exits | Within the same 110 sites | Add entries |
|---|---:|---:|---:|---:|
| Absolute thickness difference (mm) | +0.024390 | +0.024390 | 0 | 0 |
| Absolute roughness difference | +0.009061 | +0.011041 | −0.001981 | 0 |
| Normal vector distance | +0.001639 | +0.001372 | +0.000268 | 0 |

The signed physical contrast over all 221 anchors stayed at 0.046380 mm. The normal vector distance increased at 22 retained points, decreased at 19 and stayed unchanged at 69. Averaging over changing support and comparing the same sites answer different questions. Neither measure can establish an improvement in image quality.

After complete clearing there is no common film. Both later comparisons with an empty endpoint retain the physical state result and withhold the material decomposition. The same rule applies to disjoint sets. Missing or nonfinite values on an eligible point invalidate the decomposition instead of changing its denominator.

Run `python -B support/compare.py` from the package root using NumPy. The script checks the archived means, fixed event replays, alternative stratum calculation, reversal and missing-data controls. This descriptive analysis reuses an open synthetic example with known earlier means. It supplies no estimate of the size or frequency of the effect in a game or in photographs.

[How a one-step registration error can reverse the count](JoinBounds.md) · [Single swaps](JoinSensitivity.md)
