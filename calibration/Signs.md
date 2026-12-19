# A clipped highlight can hide the sign of an interaction

Consider two weather histories, A and B. In each, measure the same patch with an action present and omitted, in that order. Compare the two differences after dividing each by its own shared reference panel value. A positive interaction means the action increased normalized light more, or reduced it less, after A.

## One reversal

Suppose the four radiances are (24, 8, 12, 4). With both panel readings equal to 10 the true interaction is (16−8)/10 = +0.8. The main exposure saturates at 12. Treating its readings (12, 8, 12, 4) as exact gives (4−8)/10 = −0.4.

The correct conclusion from the main exposure alone is **unresolved**. Either saturated value can rise without bound. A simultaneous half exposure reads (12, 4, 6, 2). The first radiance is still censored but now at least 24. The third is exactly 12. Even allowing each panel to vary from 8 to 12, the interaction is at least 16/12 − 8/8 = 1/3. The sign is positive, although the upper bound is infinite.

## Complete constructed check

The [fixed design](Clipping.md) uses 1,296 ordered radiance tuples and a noiseless sensor. Only the inputs come from the grid. Inference allows any nonnegative radiance consistent with the readings.

| Exposures | Positive | Negative | Exactly zero | Unresolved | Both bounds finite | Strict signs lost if panels treated separately |
|---|---:|---:|---:|---:|---:|---:|
| Main | 244 | 244 | 9 | 799 | 81 | 94 |
| Main and half | 495 | 495 | 25 | 281 | 625 | 258 |

The last two columns are separate diagnostics. For example, the main exposure identified 488 strict signs although only 81 tuples had finite bounds on both sides. With both true panel readings fixed at 10, treating the main readings as exact reversed 60 signs, invented 48 nonzero signs and missed 162 nonzero signs. The other 1,026 classifications agreed. These counts depend on the invented grid and repeated observations. They estimate no field rate.

## Why a shared panel matters

For each radiance, intersect the constraints from all exposures. An unsaturated reading fixes the radiance in this idealization. Saturation sets a lower bound. Within one history, subtract the off interval from the on interval before dividing by the common positive panel interval. The minimum and maximum of each finite endpoint divided by the panel occur at 8 or 12. Subtract the resulting B interval from the A interval. Each bound is sharp because the two histories have independent panels and the radiances have no further constraints. Allowing separate panels for on and off admits combinations that one shared reference could never produce.

Run `python calibration/clipping.py` for the [report](clipping.txt). A separate check projects candidate endpoints through the sensor, enumerates panel corners and identifies which saturated inputs permit unbounded changes in either direction. It agreed with interval arithmetic. Inclusion of the generating value, reversal of histories and nesting under added observations passed throughout. Three contradictory exposure pairs were rejected.

This check uses no lake measurements. Real captures would require a calibrated linear response, temporal stability, spatial registration and uncertainty bounds. The diagnostic leaves clipped values outside the original point-error score. It does not turn a sign into a normal or roughness estimate.
