# A better difference can come from two worse predictions

One of the 128 fits in the [mixture study](Blend.md) admitted a common weight that beat the coarse solver on roughness and normal contrasts. At the recorded weight, **both wet-first and dry-first predictions were less accurate than the coarse solver in both channels**. The mixture improved on the unblended fit in all four comparisons.

| Channel | Prediction | Wet-first error | Dry-first error | Error in their difference |
|---|---|---:|---:|---:|
| Roughness | Coarse | 548.618 | 609.074 | 306.104 |
| Roughness | Fitted | 815.045 | 881.685 | 355.808 |
| Roughness | Mixture | 800.323 | 870.029 | 305.743 |
| Normal | Coarse | 188.615 | 189.307 | 76.157 |
| Normal | Fitted | 203.032 | 207.679 | 80.427 |
| Normal | Mixture | 201.701 | 207.661 | 75.276 |

The table multiplies mean absolute roughness errors and mean Euclidean normal errors by one million. Coarse and fitted scores average the two schedules. The mixture gives the late prediction weight 0.93169223978939. Normalizing the blended normals preserved every ranking. The largest length deficit before normalization was about 8.41 × 10⁻⁸.

## What subtraction hides

If both predictions move by the same vector, their difference stays fixed. For wet-first and dry-first errors a and b at a registered site, the following identity separates shared error from error in the difference.

    (‖a‖² + ‖b‖²)/2 = ‖(a+b)/2‖² + ‖a−b‖²/4

The identity concerns squared errors. The table above uses unsquared distances. We checked the identity separately at every site and kept the root mean square diagnostics in the [record](blend-endpoint.txt).

## Could another weight have rescued the endpoints?

For this particular fit, even [choosing separately at each site](EndpointFloor.md) could not bring either roughness endpoint below the coarse score. Across other fits the answer varied.

This [follow-up](BlendEndpointPlan.md) used the same 164 synthetic pairs and 16 sites. We fixed the mixture after inspecting contrast scores and before computing its endpoint scores. The example makes no claim about unseen storms. Run `python -B blend_endpoint.py` to regenerate the table.
