# How close is a normal to the reporting threshold?

The [clear material control](ClearMaterial.md) compares an angle in degrees to 1/64°. That is an artificial test tolerance. Its six examples have normal errors of zero or about 36.87°. Here we deliberately challenge the much narrower numerical boundary without changing those records.

Two effects matter. Storing a vector with fewer digits can move the angle across the threshold. Computing the angle from unchanged components can also produce a different decision from exact comparison. We test both separately.

## Constructed inputs

The [design](PrecisionPlan.md) specifies 129 pairs, clustered around the tolerance in three orientations. We encode both vectors without repairing their lengths. The existing validator accepts a normal only if its length differs from one by strictly less than 10⁻¹⁰. The last column counts exact angle classifications that changed from the original binary64 vectors, even for pairs rejected by that validator.

| Encoding | Pairs | Rejected for length | Changed side |
|---|---:|---:|---:|
| Round-trip JSON | 129 | 0 | 0 |
| Nine significant decimal digits | 129 | 128 | 59 |
| Binary32 | 129 | 129 | 59 |
| Binary16 | 129 | 129 | 63 |

Among accepted inputs, no encoding changed the side. Only one of the 387 reduced-precision pairs passed. This illustrates a mismatch between the strict synthetic unit-vector check and those storage formats. It gives no population rejection rate. A different capture format needs a specified decoding and calibration procedure before evaluation.

## Could a different decoder recover the original decision?

We asked this question after inspecting the results. Group inputs by their two stored vectors. A mixed group contains original angles on both sides of the threshold. Any deterministic rule that sees only these vectors and must choose a side makes at least as many errors in each group as there are examples on its less frequent side. The last column sums those counts over all 129 inputs per format.

| Encoding | Distinct stored pairs | Mixed groups | Inputs in mixed groups | Minimum forced errors |
|---|---:|---:|---:|---:|
| Round-trip JSON | 129 | 0 | 0 | 0 |
| Nine significant decimal digits | 17 | 3 | 115 | 56 |
| Binary32 | 13 | 3 | 119 | 58 |
| Binary16 | 5 | 3 | 127 | 62 |

For example, the two axial rotations offset by ±10⁻¹³ degrees produce the same binary32 pair. Even exact arithmetic after decoding cannot recover which rotation occurred. The length check rejected every mixed group, so these lower bounds apply only if a decision is forced. A decoder allowed to abstain or use additional information faces a different problem. These counts depend on the deliberately concentrated inputs.

## Two numerical disagreements

On the original run the floating-point half-angle calculation disagreed with exact classification twice, both on round-trip JSON. In the axial example the computed angle equalled the threshold while the stored vector lay just above it. In the second orientation, moving the first component down one representable step gave a computed angle of 0.01562500000000114° while the exact angle lay below the threshold. Both exact angles were within 10⁻¹² degrees of the boundary. This diagnostic band contains 105 of the 129 JSON inputs by design. It is not a proposed physical tolerance.

The [first check](normal_precision.py) brackets π with alternating arctangent sums, then brackets the sine and cosine of each small angle by Taylor sums. It compares the exact squared normalized dot product of the stored vectors with a bracket for the squared cosine of the threshold. All dot products are positive. The [second check](test_normal_precision.py) instead finds the sign of cos(5760θ) by repeated angle multiplication on rational intervals. All tested angles lie between zero and π/5760 radians, so this cosine changes sign just once, at 1/64°. The two methods agreed on all 516 encodings. Direct squared-length comparisons also reproduced the acceptance decisions.

Run `python -B intervention/normal_precision.py` and `python -B intervention/test_normal_precision.py`. The test allows platform-dependent floating-point disagreements only within the diagnostic band. No rule for the original fixture changed. These cases cannot certify an error bound on other inputs.
