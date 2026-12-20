# The best direction offset changed sign on the same plot

On the LKT plot, adding one fixed amount to the predicted volume after uphill passes helped explain rises in the measurements. **The sign of that amount depended on the assumed shape of the damage curve.** If the underlying volume could only fall or stay level, every optimal offset was negative. If the volume loss per pass also had to diminish or stay level, the unique optimal offset was positive.

![The nonincreasing fit has a flat minimum between minus 8 and minus 1 litres. Adding convexity places the minimum at plus 7.675 litres.](offset.svg)

The offset is a fitting parameter. Its sign cannot be read as evidence that uphill traffic physically raised or lowered the surface. The same measurements support different signs when we change the rule for how damage accumulates.

[Design fixed before calculating offsets](https://github.com/yuanrui3/rain-and-salt-research/blob/4b0d374dce6d179fae8119dbf93aff50cc92f649/pass-direction/Plan.md) · [Exact results, offsets and witnesses](results.txt) · [Earlier survey comparison](../traffic/README.md)

## How much of the discrepancy remains?

Every error below is the smallest extra allowance in litres per recorded observation after allowing half a unit of its last printed digit. We use all reported positive pass counts. The untrafficked baseline has no direction. The HSM volume at pass 35 was missing. Plot areas and reference elevations differ, so compare methods within a row.

| Plot | Underlying volume | Pooled | Direction offset | Separate curves | Offset minus separate | Optimal offset in L |
|---|---|---:|---:|---:|---:|---:|
| HSM | Nonincreasing | 35 | 35 | 35 | 0 | −10 to 61 |
| LKT | Nonincreasing | 3.5 | 3 | 3 | 0 | −8 to −1 |
| UAT | Nonincreasing | 26.5 | 26.5 | 26.5 | 0 | −4 to 38 |
| HSM | Also convex | 41.778 | 39.042 | 39.042 | 0 | 12.3125 to 47.1875 |
| LKT | Also convex | 17.038 | 13.775 | 9.458 | 4.317 | 7.675 |
| UAT | Also convex | 32.5 | 26.5 | 26.5 | 0 | 30 to 38 |

The primary question was whether one offset ever costs more error than two independent curves under the convex rule. It did on **one of three plots**. On LKT the extra cost was 259/60 L. Under the nonincreasing rule the single offset reached the separate-curve bound in all three plots. Neither rule explained any plot with rounding alone.

Including the baseline with the even-pass reference changed no optimal offset or error in any comparison. Removing the rounding allowance changed some errors and offset ranges. The strict gap on LKT under convexity and its change of sign between rules remained. The sign change is a descriptive observation after scoring.

## Why the LKT offset is unique under convexity

Let b be the uphill offset and δ the common error allowance. The chord through passes 1 and 25 must reach the lower limit at pass 10. The chord through 25 and 40 must reach the lower limit at 35. These requirements impose opposite bounds on b.

    δ ≥ 159/16 + b/2
    δ ≥ 49/3 − b/3

They meet at b = 307/40 and δ = 551/40. Any smaller or larger b raises at least one bound. A feasible nonincreasing convex curve attains that allowance on the entire observation schedule.

## Scope and verification

The input is a small, previously inspected series of photogrammetric volumes above a fixed datum. The [source study](https://www.mdpi.com/1999-4907/13/7/976) alternated forward uphill with backward downhill passes. Travel direction, pass order and other changes cannot be separated here. These fits measure compatibility with a simple observation model. They do not predict a held-out pass, estimate lost mass or validate a time-skip solver.

The [scorer](study.py) eliminates b and compares with a search over breakpoints. The [checker](check_results.py) reads the printed observations independently in half-litres. For each of 24 comparisons it checks a lower witness, constructs feasible curves at both ends of the optimal range, and verifies tight inequalities that forbid extending the range. In the [record](results.txt), each comma-separated tuple names a pair or chord by pass number. A vertical bar separates two opposing restrictions. The offset endpoints are inclusive.

Run from the repository root with assertions enabled. The final command emits the chart, whose vertices are checked against the independent construction.

```sh
python -B pass-direction/test_offset.py
python -B pass-direction/test_report.py
python -B pass-direction/study.py
python -B pass-direction/check_results.py
python -B pass-direction/figure.py
```

Adapted from M. Ferenčík, Z. Dudáková, M. Kardoš, M. Sivák, K. Merganičová and J. Merganič, [Table 9, Forests 13, 976](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We reused the [volume transcription](../traffic/volumes.csv), converted to litres and computed shape-constrained fits and offset ranges.
