# Were the changed rankings ties?

[Plan](DriftOrderFilterMarginPlan.md) · [Every signed gap](drift-order-filter-margin.txt) · [Integer reduction](drift_order_filter_margin.py) · [Checks](test_drift_order_filter_margin.py)

No. The smallest absolute gap across all six paths and all 33 assignments was about 8.52 times the tie limit. This follow-up concerns only [2 × 2 filtering](DriftOrderFilter.md) on the power grid at 16 bits per coordinate and its unquantized control.

Each entry below is the stronger penalty’s RMS normal drift minus the lower penalty’s RMS drift, in units of 10⁻⁹. The decision treats magnitudes up to one such unit as ties. Minima include the original assignment.

| Path | Original gap | Minimum magnitude | Assignment at minimum | Changed reassignments |
| --- | ---: | ---: | ---: | --- |
| target | 3630.88 | 10.51 | 22 | none |
| ideal | 698.07 | 27.22 | 14 | 16, 17, 24 |
| sites | 3601.93 | 8.52 | 22 | none |
| codes | 696.03 | 28.56 | 14 | 16, 17, 24 |
| direct | 3647.06 | 15.11 | 30 | 22 |
| rebuilt | 3586.64 | 9.73 | 22 | none |

| Assignment | Target | Ideal | Codes | Direct |
| --- | ---: | ---: | ---: | ---: |
| 16 | −230.09 | 59.04 | 68.40 | — |
| 17 | −338.42 | 96.36 | 100.06 | — |
| 24 | −1015.41 | 175.72 | 187.51 | — |
| 22 | −10.51 | — | — | 24.17 |

Dashes omit unchanged directions. Averaging nonlinear coordinates before decoding reversed the same three assignments even without integer rounding. The one change from [encoding the uncompressed block direction](DriftOrderLevel.md) occurred at the smallest reference gap. A gap outside this arithmetic tie band need not be perceptible or statistically reliable.

We expressed the computed binary64 coordinates as integers in units of 2⁻¹⁵³. Contrasts and squared sums are exact for those inputs. We used 70 decimal digits for division and square roots. This checks reduction precision only. The filters themselves still use the stated floating-point operations.
