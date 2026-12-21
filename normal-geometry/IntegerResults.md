# Can rounding account for the upward-axis result?

**At 5 mm.** Even the upper limit on the largest gap is below the negative threshold. Area wins across the restricted domain.

**At the centre sample.** At least one grid axis gives a loss for Area above the positive threshold.

The [earlier numerical comparison](TiltResults.md) used a fixed rounding allowance. The [independent audit](IntegerPlan.md) derives an allowance for each width from integer calculations. Both examine the same analytic stamp at eight seconds. The unrestricted comparison still [failed for the downward hemisphere](HorizonResults.md).

## What the interval means

The gap is the mean squared error of the diffuse stamp response with Area minus the error with Original. Both use 672 bytes. We bound its **maximum** over all lighting hemisphere axes at or above the equator. The comparison averages over directions within each hemisphere. Individual lamps can behave differently.

The lower limit comes from one grid direction. The upper limit covers all 16,385 sampled axes and the space between them. All four error columns are multiplied by a million and rounded outward. Decisions use the exact fractions with a threshold of 10⁻¹² before scaling.

| Width | Collected vectors | Grid index | Rounding budget | Interpolation budget | Lower | Upper | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| 5 mm | 513 | 12382 | 0.00693963 | 0.03630544 | −0.05533225 | −0.00514756 | win |
| 0 mm | 369 | 7269 | 0.00499954 | 0.02617649 | 0.03279037 | 0.06896593 | witness |

## Reproduction boundary

The [archive](integer.txt) contains the exact bounds and input digest. Each input is the exact binary64 triplet from the frozen replay, normalized in real arithmetic. A change in those bytes requires a separate check. The bounds do not cover how the original surface or the encoded bytes were produced.

The [scorer](integer_score.py) checks integer overflow before grid evaluation. A [scalar calculation](integer_audit.py) reproduces the selected integer sum and compares a direct angular evaluation at that axis with the sample interval. The [report checker](integer_report.py) reconstructs the rounding budget and recovers the same grid value from both limits.

For the full replay, run `python -B normal-geometry/integer_score.py` and compare its output byte for byte with the archive. To isolate the integer check, run `python -B normal-geometry/integer_input.py`. It verifies the [stored triplets](integer_input.csv) against the digest and reconstructs all spatial weights independently. A difference in regenerated input bytes prevents an exact replay even if the stored-input check passes. This is an offline verification on one synthetic patch. It measures neither visual quality nor runtime rendering cost.
