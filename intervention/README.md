# What a perfect-looking mask can hide

[Plan](Plan.md) · [Matched-pair code](pair.py) · [Constructed examples](test_pair.py) · [Full report](results.txt)

This is a test of the scoring procedure. We chose all the values. We did not run a heater, measure real ice, fit a model or generate new weather. No new photographs, engine frames or holdout groups were used.

## The example

A common weather history ends with a 180-second interval. The only permitted change is switching on a heater in that interval. We check the initial-state identifier, ordered forcing, individual time steps, terminal time, camera, stage, site and lighting. The [fixed-state preflight](../observability/README.md) runs once inside each branch, using the same diagnostic views in both. The branches may have different final state and coverage. Their spatial anchors must stay fixed.

Eight reference points were deliberately chosen to differ in usability. One point met all the [channel criteria](../calibration/README.md). Two showed either a physical response alone or an image response alone. Missing material data, clipping and occlusion excluded three more. One point lost support and one was clear in both branches. This leaves three clear endpoints over the two branches. We kept these endpoints in a separate check.

| Deliberate candidate | Absolute error in signed thickness effect, mm | Normal change vector error | Roughness effect error | Linear-light effect error |
|---|---:|---:|---:|---:|
| Exact copy | 0 | 0 | 0 | 0 |
| No response | 0.75 | 0.632456 | 0.25 | 0.125 |
| Reversed response | 1.50 | 1.264911 | 0.50 | 0.250 |

The reference thickness falls from 1 to 0.25 mm at the eligible point. With no response, the effect is zero. Reversing the response doubles the error. The normal score is the Euclidean length of the difference between two changes of unit vectors, so it retains direction. For the no-response control its analytic value is √0.4. The angular threshold for deciding whether a reference change is measurable uses degrees separately.

**Two invented stale predictions were invisible after masking.** Adding 0.5 mm to the raw predictions on two of the three clear endpoints left the joint comparison perfect. Mean absolute error in the signed thickness effect across all eight locations rose to 0.125 mm. Both false positives vanished under the supplied mask. A separate fault allowed one through. The checker counts the reported post-mask values separately. A real test still requires independently recorded shading buffers to verify that masking happened.

A [separate material check](ClearMaterial.md) holds thickness and light readings fixed and examines normal and roughness errors on each clear endpoint before and after masking. It includes a case where the number of errors stays fixed while the affected site changes.

## What could invalidate the comparison?

The eligible set was fixed before considering any of ten candidate variants. Missing, nonfinite and clipped predictions at the eligible point withheld the joint average and retained the failure. Missing a hidden state withheld the all-anchor physical score while leaving the visible-point comparison possible. Full washout, missing depth and no effect each produced an unavailable joint score. None was scored as zero error. Twenty-seven mismatched or invalid pairs were rejected, including an extra action, a reordered forcing history and an altered integration schedule. A [separate audit](MaterialValidity.md) identifies supplied material values outside the checks needed for this joint score.

These counts describe fixed examples. They estimate neither error prevalence nor detectability. Digest checks establish consistency of supplied records. They cannot prove that a simulator produced them. This case makes no claim about a real intervention, the material quality in motion or the success of any model. A physical experiment needs an independent reference and live checks of the actual readouts.

## Reproduction

From the package root run `python -B intervention/test_pair.py` with assertions enabled. The top-level runner compares all reported rows with the saved synthetic report. The fixture uses the local visibility and calibration checks. No external services or recordings are needed.
