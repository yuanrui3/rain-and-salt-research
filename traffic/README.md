# Inspecting only every tenth pass hid a rise in measured volume

On the LKT plot, the observations every ten passes from pass 0 through 40 were consistent with a volume that never rose. The volume at pass 25 was 1.569 m³ and at pass 30 it was 1.577 m³. To fit a nonincreasing series across that 8 L rise, the smallest uniform tolerance is **4 L**. Even allowing for the printed precision leaves a minimum of 3.5 L. The ten-pass record alone requires none.

![Three separate field plots with the ten-pass observations filled in and the additional observations drawn as open circles. An LKT dip at pass 25 is hidden between passes 20 and 30.](volumes.svg)

[Design](Plan.md) · [Transcribed data](volumes.csv) · [All exact results](results.txt)

## How much adjustment does each history need?

Each entry gives the smallest extra tolerance in litres at every observation, allowing half the last printed decimal first. The first rule allows level or falling volume. The second also requires loss per pass to stay level or diminish. The column labelled odd omits baseline and retains only observations after odd numbers of passes. Each plot has its own area and reference elevation, so read across rows.

| Plot | Rule | All reported | Every tenth | Odd | Extra tolerance hidden by thinning |
|---|---|---:|---:|---:|---:|
| HSM | Nonincreasing | 35 | 11.5 | 35 | 23.5 |
| HSM | Also convex | 41.78 | 15 | 39.04 | 26.78 |
| LKT | Nonincreasing | 3.5 | 0 | 3 | 3.5 |
| LKT | Also convex | 17.04 | 8 | 9.46 | 9.04 |
| UAT | Nonincreasing | 26.5 | 9.5 | 26.5 | 17 |
| UAT | Also convex | 32.5 | 9.5 | 26.5 | 23 |

Thinning reduced the required tolerance in all six comparisons. Only LKT under the first rule changed from incompatible to compatible with rounding alone. On HSM and UAT the largest rises persisted within the odd passes. The two travel directions alternated, so thinning also changed the mix of directions. The HSM reconstruction at pass 35 was missing and stayed missing.

A rise can reflect movement of material, differences in the path, or survey error. The analysis cannot identify the cause. It measures the discrepancy a simple accumulation model must tolerate to fit **the observations**. It does not measure mass loss, validate individual track profiles or test whether simulation updates compose correctly across a time skip.

## Verification

The [scorer](measure.py) finds the pair or three-point chord requiring the largest adjustment. The [independent check](verify.py) builds a feasible curve at the same tolerance using running minima or a lower convex hull. Both use exact fractions. All 36 fits and 12 thinning differences agreed. The [output](results.txt) includes both printed and rounding-adjusted cases, with pass numbers for every positive discrepancy.

Run from the repository root in the [documented environment](../README.md).

```sh
python -B traffic/test_support.py
python -B traffic/test_measure.py
python -B traffic/measure.py
python -B traffic/verify.py
python -B traffic/figure.py
```

## Attribution

Adapted from M. Ferenčík, Z. Dudáková, M. Kardoš, M. Sivák, K. Merganičová and J. Merganič, [Table 9, Forests 13, 976](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The publisher HTML and PDF text agreed on all 29 volumes, decimal precision, pass numbers and the missing entry. The CSV keeps cubic metres, uses the header plot and retains the dash for missing data. We converted to litres, subtracted each baseline for the figure and computed the shape constraints.
