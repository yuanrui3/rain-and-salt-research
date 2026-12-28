# A nonlinear grid recovered weak changes but overstated some of them

[Plan](DriftOrderPowerPlan.md) · [All assignments](drift-order-power.txt) · [Encoder](drift_order_power.py) · [Rational checks](test_drift_order_power.py)

At 12 bits per coordinate, the nonlinear grid preserved every tested normal ranking, joint decision and zero status. This was the smallest successful width we tested. The [linear grid](DriftOrderFixed.md) lost 30 occurrences even at 16 bits. Yet the nonlinear grid more than doubled the magnitude in 11 of the recovered cases. [Check the recovered magnitudes](DriftOrderRatio.md) before drawing conclusions about fidelity.

We stored the signed square root of each scaled coordinate on a uniform grid and squared its magnitude on decoding. That places more values near zero where [partial coverage](DriftOrderGate.md) can make a change tiny. Both grids use ±1/8 and reconstruct positive z in binary32. All coordinates fit.

## Reassignments 1–32

Direction and joint count assignments that changed relative to binary64. Lost and new count nonzero pair drifts that disappeared and zero drifts that became nonzero. Recovered and extra compare loss sets against the linear grid at equal width. Counts pool both arms over the same 164 pairs under 32 fits. Vector and RMS are the largest vector error and the largest absolute error in a pair’s RMS drift.

| Bits per coordinate | Grid | Direction | Joint | Lost | New | Recovered | Extra | Vector | RMS |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | linear | 11 | 5 | 73 | 0 | 0 | 0 | 6.887219e-04 | 9.052830e-04 |
| 8 | power | 11 | 5 | 34 | 0 | 43 | 4 | 8.054568e-04 | 8.431037e-04 |
| 10 | linear | 1 | 0 | 34 | 0 | 0 | 0 | 1.708906e-04 | 2.303823e-04 |
| 10 | power | 2 | 1 | 11 | 0 | 23 | 0 | 2.018210e-04 | 2.225908e-04 |
| 12 | linear | 0 | 0 | 30 | 0 | 0 | 0 | 4.273062e-05 | 6.230698e-05 |
| 12 | power | 0 | 0 | 0 | 0 | 30 | 0 | 4.833627e-05 | 4.440976e-05 |
| 16 | linear | 0 | 0 | 30 | 0 | 0 | 0 | 2.674016e-06 | 2.666805e-06 |
| 16 | power | 0 | 0 | 0 | 0 | 30 | 0 | 3.016729e-06 | 1.455858e-06 |

At 8 bits the nonlinear grid recovered 43 occurrences and lost four that survived linear encoding. At 10 bits it lost fewer occurrences but changed more rankings. Maximum vector error increased at every width.

## Original assignment

Both grids retained all decisions. At 8 bits the nonlinear grid recovered the only two linear losses. No other zero status changed. The following maxima use the same units as above.

| Bits per coordinate | Linear vector | Power vector | Linear RMS | Power RMS |
| --- | ---: | ---: | ---: | ---: |
| 8 | 6.886570e-04 | 8.054568e-04 | 7.716523e-04 | 9.106800e-04 |
| 10 | 1.708906e-04 | 2.018210e-04 | 2.053521e-04 | 2.121809e-04 |
| 12 | 4.258407e-05 | 4.833627e-05 | 5.062479e-05 | 3.348214e-05 |
| 16 | 2.667979e-06 | 3.016729e-06 | 2.043864e-06 | 1.221397e-06 |

These retrospective results cover a single synthetic material and repeated fits on the same storms. They establish neither visible quality nor savings in packed texture memory.

[Does averaging encoded coordinates preserve the comparison?](DriftOrderFilter.md)
