# A stable response can be registered to the wrong sites

[Protocol](RegistrationPlan.md) · [Run the controls](test_registration.py)

An unchanged histogram cannot establish that an effect stayed in place. A second limitation cuts the other way. Agreement between schedules cannot establish that **either** schedule sampled the right place.

Consider two histories with unit pulses on different sites. Exchanging their positions only in the second schedule preserves every history's histogram. The signed contrast changes by −2 at one site and +2 at the other. The [RMS drift](README.md) is √(8 / 8192) = 0.03125 across 512 pairs and 16 sites. Undoing the exchange restores zero. Making the same mistake in both schedules also gives zero drift, even though the history contrast disagrees with the target.

## What can detect the exchange?

We computed each surface coordinate separately, bypassing the batch layout. All 384 batched four-channel answers agreed with point calls within 1e-12. The sample includes two material modes, four frost values, three coverage values and 16 sites.

For both the analytic and neural materials, swapping the first two sites was detectable in normals alone and roughness alone for all six combinations with positive frost and coverage. The other six combinations in each mode gave identical answers after the swap. A constant surface cannot reveal this indexing error. This check shares the evaluator and weights. It tests the correspondence between coordinates and outputs, leaving the material model itself unvalidated.

The [site identity comparison](../contact/Identity.md) measures which past shifts remain distinguishable when we lose site names or stop following each site over time.

## Five changed bytes, one changed contrast

A second fixture uses the actual endpoint reporter. Five histories receive a frost byte change from 0 to 217 in the split schedule. Two changes are hidden by zero reference coverage. Two other changes are visible but identical within a pair, so they cancel in the difference between histories. The last change affects just one exposed history.

| Absolute contrast error | Only pair with one active history | All 512 pairs |
|---|---:|---:|
| Roughness | 0.402884460 | 0.000786884 |
| Normal vector length of error | 0.041989718 | 0.000082011 |

Both direct-schedule errors are zero. The 510 fully closed pairs and one fully active pair each contribute zero under either schedule. The table uses constructed states and shows how aggregation changes the apparent size of one discrepancy. It cannot estimate the frequency of registration failures in a renderer.

Run `python3 subdivision/test_registration.py` from the repository root.
