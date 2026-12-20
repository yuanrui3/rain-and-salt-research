# The first lost ranking and a complete reversal require different width errors

In this synthetic contact test, a width mismatch of **0.02869 mm** could overturn one of four material comparisons. A single pair of widths that reversed all four required a mismatch of **about 1.954 mm**. Direction mattered. When the prediction square was at least as wide as the reference square, the fitted table won all four comparisons throughout.

[Design published before the two-width calculation](https://github.com/yuanrui3/rain-and-salt-research/blob/31319b95349cf44270dc53281b12c85615ab7371/area-average/Tolerance.md) · [Earlier matched-area comparison](Results.md) · [Exact records](widths.txt)

Both square widths range from 0 to 10 mm. Each square is centred on the same site, with zero width representing a point. We compare the mean squared error in the signed change caused by stamping over all 165 interior sites. The gap is neural error minus table error. We hold the prediction width p common to both materials and the reference width q common to both scores.

## How much mismatch can we allow?

The first two numeric columns are **integer counts of 10/1,048,576 mm**. At the lower radius, the table wins strictly for every pair of widths within that distance. At the next radius, an explicit pair favours the neural material. The last two columns give that pair in millimetres, rounded for display. Use the exact rationals in the records to evaluate the signs.

| Time | Channel | Guaranteed through | Reversal by | Prediction width (mm) | Reference width (mm) |
|---|---|---:|---:|---:|---:|
| 8 s | Roughness | 204851 | 204852 | 0 | 1.953621 |
| 8 s | Normal | 28243 | 28244 | 3.953074 | 4.222430 |
| 12 s | Roughness | 54201 | 54202 | 9.483089 | 10 |
| 12 s | Normal | 3007 | 3008 | 9.971313 | 10 |

The 12-second normal comparison loses its guarantee first. The limiting mismatch lies between 0.0286769 and 0.0286866 mm. The reversal uses a reference square at the upper boundary. The 8-second normal example uses two interior widths. The certificates include the boundary in every case.

For four simultaneous neural wins we can exclude every width pair through 204851 units because the 8-second roughness result alone rules them out. At 204852 units, the same point prediction and 1.95362091… mm reference in the first row give four strictly negative gaps. This establishes the joint bracket without combining incompatible width choices.

Both contact-aware methods beat omission throughout the full square of widths at both active times. At 2, 14 and 16 seconds the differences were identically zero. The smallest witness gaps have magnitude around 10⁻¹³. Their signs are exact for the supplied binary fields. They give no evidence of a perceptible difference or of the precision of a real instrument.

## Verification

For all four neural versus table polynomials, the derivative with respect to q was strictly negative everywhere. Tensor Bernstein bounds certified the signs. The check reconstructs each bounded polynomial on a grid large enough to determine every coefficient. The endpoint derivative polynomials also passed exact univariate root counts. Thus the worst case for the table at fixed p and tolerance r lies at q = min(1, p + r) in grid units. For q ≤ p the worst case is q = p. The earlier matched-area result applies there.

We substituted the two linear pieces of the first boundary, checked strict positivity on both closed intervals at the lower radii and evaluated exact witnesses at the upper radii. Direct quadrant integration on each branch agreed at all 25 width combinations per time and channel and at the reported witnesses. The previously released matched and reference-only polynomials were recovered exactly. The [separate audit](audit_widths.py) reconstructs the boundary polynomials from the three stored coefficient columns for powers 0, 1 and 2 of q. Within each column the coefficients run in ascending powers of p. The audit checks both sides of the brackets and rejects five altered records.

From the repository root run `python -B area-average/test_strips.py` and `python -B area-average/test_widths.py` for invented inputs, then `python -B area-average/widths.py` and compare stdout with [widths.txt](widths.txt). Run `python -B area-average/audit_widths.py` for the independent checks. All conclusions concern this fixed simulation, interpolation rule and common spatial support across sites.
