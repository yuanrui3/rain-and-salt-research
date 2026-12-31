# A shared operator passes the smooth-input screen and misses storm timing

The [frozen pilot](Plan.md) used six ordinary quadratics and a separate pair of cubic histories with identical sensor values. Each history contributed 24 hourly reports. The [independent audit](AuditPlan.md) passed, including a scalar QR reconstruction, reference agreement and all three terminal [allocation bounds](Allocation.md).

## Error by input group

Mean absolute errors and peak absolute total balance defects are in mm. Invalid counts refer to hourly reports. The individual PINN fits each case separately using the true forcing at the residual nodes. Only the operator shares one fit across histories. Sensor-exact solves the quadratic reconstructed from the operator's three readings.

| Group | Method | Soil | Groundwater | Release | Peak defect | Invalid |
| --- | --- | --- | --- | --- | --- | --- |
| Ordinary | persistence | 3.13909501 | 2.68748337 | 0.992213121 | 24 | 0 |
| Ordinary | Euler | 0.0279130714 | 0.0261641381 | 0.00185618113 | 0.00486111111 | 0 |
| Ordinary | PINN | 0.000210341155 | 5.53467415e-05 | 3.06341775e-06 | 0.00105421679 | 0 |
| Ordinary | operator | 0.000210341155 | 5.53467415e-05 | 3.06341775e-06 | 0.00105421679 | 0 |
| Ordinary | sensor-exact | 1.48029737e-16 | 9.86864911e-17 | 3.94745964e-16 | 1.42108547e-14 | 0 |
| Aliased | persistence | 2.65476162 | 2.60366 | 0.991578378 | 12 | 0 |
| Aliased | Euler | 0.0236230791 | 0.021857688 | 0.00176539108 | 0.00520833333 | 0 |
| Aliased | PINN | 0.00088877495 | 6.31340625e-05 | 2.91849711e-06 | 0.00197438606 | 0 |
| Aliased | operator | 0.687449466 | 0.179098525 | 0.00157105918 | 1.50000107 | 0 |
| Aliased | sensor-exact | 0.687449466 | 0.179098525 | 0.00157097802 | 1.5 | 0 |

On the six ordinary histories, hourly Euler had about 133 times the mean absolute soil error of the shared operator. The operator also improved the other two errors, with peak defect below 0.01 mm and no invalid reports. That passes the ordinary screen only. The exact quadratic reconstruction was more accurate. [Affine equivalence](Structure.md) explains why the individual and shared fits agree here. For the aliased pair the operator and exact sensor reconstruction both miss the timing. On these two histories, operator soil error was about 29 times the hourly Euler error. Euler saw the true rate at each hourly midpoint and the individual fit saw it at the residual nodes. Only the operator and sensor-exact comparison share the three-reading restriction. The contrast with Euler therefore combines approximation and input information.

The [prefix check](Causality.md) changed only the afternoon forcing between A and B. B has the same sensor vector as C, so its estimate uses the response to C. True noon storage differs by 0.441938287 mm between A and C and is identical for A and B. The predicted noon soil shifted by −0.441361748 mm, exceeding the 0.0000001 mm tolerance. The absolute noon errors for A, B and C were 0.000055618, 0.441417 and 0.000521 mm. This rules out using this whole-day operator unchanged for a prefix-only physical prediction.

## Reproduction

Run [the table check](check_report.py) to regenerate both tables and the prefix diagnostic. It uses the same settings and reads this article. The [independent numerical audit](audit.py) separately reconstructs the fit and checks the decision. For portability, the table check allows the larger of 5 × 10⁻⁹ mm absolute and 5 × 10⁻⁸ relative for the displayed table cells. Counts and the two screen outcomes must match exactly. Prefix values allow the displayed rounding and 5 × 10⁻⁹ mm. These reporting tolerances do not change the original tests.

## Residual check

The [supplement](ResidualAuditPlan.md) passed at both resolutions. The last three columns use mm. Reconstructed compares to the quadratic seen through the sensors. Aliased compares to the actual manufactured cubic. The bound measures an allowance and can exceed the observed error.

| Method | Target | Cells/h | Max component error | Max final bound | Max curvature allowance |
| --- | --- | --- | --- | --- | --- |
| PINN | ordinary | 32 | 0.0009960452775 | 0.007331740988 | 0.00111912149 |
| PINN | ordinary | 128 | 0.0009960452775 | 0.006281477463 | 6.994509311e-05 |
| operator | ordinary | 32 | 0.0009960452775 | 0.007331740988 | 0.00111912149 |
| operator | ordinary | 128 | 0.0009960452775 | 0.006281477463 | 6.994509311e-05 |
| PINN | aliased | 32 | 0.001930713865 | 0.01507855757 | 0.001161813362 |
| PINN | aliased | 128 | 0.001930713865 | 0.01398801195 | 7.261333514e-05 |
| operator | aliased | 32 | 1.321582286 | 1.500680905 | 0.0001220689291 |
| operator | aliased | 128 | 1.321582286 | 1.500575867 | 7.629308069e-06 |
| operator | reconstructed | 32 | 7.598501839e-05 | 0.001097697915 | 8.137882493e-05 |
| operator | reconstructed | 128 | 7.598501839e-05 | 0.001021324796 | 5.086176558e-06 |

Refining by four reduced the curvature term sixteenfold. The large error against the cubic persisted even though the error against its reconstruction was small. No deployment, runtime advantage, game measurement or learned planning benefit follows. A follow-up would need variable starting stocks, active saturation and runoff, prefix-safe inputs and the exact discrete update as a comparator.
