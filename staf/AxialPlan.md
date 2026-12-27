# Can a prediction-optimal choice lose arbitrarily much lateral precision?

This is a constructive follow-up to [choosing four observations](KeepFour.md). Use a new analytical family of invented directions with equal independent noise, known gains, true unit normal and prediction target both (0,0,1), unit diffuse albedo and a free three-component scaled-normal fit. Keep four of five distinct unit lights.

* A and B are (±5/13, 0, 12/13).
* C and D are (0, ±s, c), with s = 2t/(1+t²) and c = (1−t²)/(1+t²).
* E is (0, 4/5, 3/5).

Use 0 < t ≤ 1/10. Prove every four-light design has rank three. Compare prediction precision using the axial information before and after accounting for lateral nuisance parameters. Check whether dropping E uniquely minimizes prediction variance. Compare its lateral y variance to that of a feasible alternative using A, B and E. Derive the resulting lower bound on the standard error ratio to the best four-row design. State whether the denominator is controlled, and distinguish a single prediction direction from a full directional test.

Check t = 1/10, 1/100, 1/1000 and 1/10000 with exact rational Gram inverses for all five omissions and independent QR on the rectangular matrices. Report exact winning sets, axial and y standard errors for prediction-optimal designs and y ratios to the attainable minimum. Require agreement on variances to relative and absolute tolerance 1e-8. Preserve any failure and avoid a uniform stability claim for nearly coplanar panels.
