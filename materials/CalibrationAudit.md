# What does the calibration error measure?

The network predicted shading on **four new synthetic phase patterns at intermediate frost levels**. The 65,536 evaluations per method reuse 16,384 UV positions across four states. Treating these rows as independent measurements of real surfaces would overstate the evidence.

| Input | Fitting | Evaluation |
|---|---|---|
| Phase IDs | 0–15 | 100–103 |
| Frost | 0.10, 0.25, 0.40, 0.60, 0.80, 1.00 | 0.15, 0.45, 0.70, 0.95 |
| Phase and level combinations | 96 | 16 |
| Distinct UV pairs | 24,576 | 16,384 |

The input streams shared no exact binary64 coordinate pairs, phase IDs or levels. Each test level lies strictly between training levels. The generator, wave vectors, feature map and response formula stayed fixed. All methods received identical test sites and full coverage.

We traced the fitting code up to target construction, stopping before optimization, and separately traced the scoring calls. This checks what the published code supplies. It cannot recover the history of the archived weights. Independent reconstruction of both random streams and scoring from the same evaluator reproduced all **75 reported score cells** to seven decimal places. For the 915-parameter network, mean absolute normal angle error was 0.0492933°, roughness error 0.0007067 and error in the signed roughness change from 0.15 to 0.95 was 0.0011977. The last metric takes the absolute value after differencing. See the [original scores](results.txt).

### Who supplies the ice boundary?

Here the calibration score uses a mask of one. Separate zero-mask checks exercise an explicit gate. In the [pond timing study](../penalties/study.py), inputs computes the reference with ten-second steps. The main routine derives a smooth gate from the first packed reference channel and the scoring function tiles that same gate across both prediction schedules. Frost can differ while coverage stays fixed. The [coverage comparison](../coverage/measure.py) separately varies this choice. An exact base material outside supplied support does not demonstrate learned ice extent.

[Audit plan](CalibrationAuditPlan.md) · [Trace and scorer](calibration_audit.py) · [Output](calibration-audit.txt) · [Rejection tests](test_calibration_audit.py) · [Do the normals imply height?](NormalField.md)
