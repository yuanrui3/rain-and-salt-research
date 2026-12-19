# When can a physical change be seen in a registered view?

18 December 2026. This follow-up to the [registration preflight](../observability/Plan.md) is fixed before any development render. The CPU check uses constructed numbers only. A pass establishes that the decision procedure works on its controls. All real thresholds remain unset.

## Design before requesting imagery

One calibration covers one predeclared measurement configuration. Record engine build, projection and inverse, depth conversion, output encoding, resolution, exposure, camera range and incidence ranges, light, antialiasing, temporal warm-up, footprint size and the reference material. Lock these in a setting digest. Calibrate separately for near and far ranges and different view regimes. Out-of-range captures are ineligible. Do not borrow whichever calibration accepts a particular comparison.

Assign complete weather and intervention histories, surface instances and camera trajectories to three nonoverlapping lists before recording. Keep every repeat, order, physical branch and shader variant of the same source together. Reserve at least three independent groups for fitting and three others for verification per configuration. This is an engineering minimum for checking the pipeline. It gives no probabilistic coverage guarantee. A separate evaluation group cannot contribute even a null repeat. For each camera and group, use identical settings and matched temporal resets. Record a locked replay and a return to the same pose. Where conditionally active, retain history before and after the skip. Defer the comparison if the controls exceed the capture budget.

At the same authoritative state, check each view pair's hashes, anchor identities, shared support, camera projection and linear axial depth, following the [metadata rules](../observability/README.md). The earlier validator's synthetic epsilon stays unchanged. Real measurement adapters must provide independently observed residuals before applying a calibrated bound. The registration checks below apply **within** one branch. Compare physical effects **across** two branches only at the same terminal hour, forcing tail, camera, build and reference lighting. Verify that the only intervention or order difference matches the planned contrast. Do not demand that post-intervention states or masks agree.

## Units and controls

For each group, use the largest absolute null-repeat residual over the predeclared anchors and views for each channel. Measure the weakest correctly directed control over the same anchors and views in separate known perturbations. Retain the sign of the response. Report one record per group and channel. Missing samples must be explicit. Never silently drop a failed anchor. For depth and pixel coordinates use the maximum absolute residual relative to independent geometry or fiducials. For signals, compare registered values over the same sampled support.

| Channel | Residual | Verification challenge |
|---|---|---|
| Axial depth | Linear metres along the camera forward axis, measured minus projected | Two known occluder offsets, in front and behind, including a same-surface depth error |
| Image position | Euclidean projection error in pixels | Known fractional displacement in both axes, take the smaller measured magnitude |
| Physical state | Signed difference in reference ice thickness, mm | Separate known positive and negative changes to an isolated readout. Include the repeat discrepancy between converged step sizes in the null bound |
| Normal | Angle in degrees between unit normals in one common surface basis | Known rotations about two tangent axes, take the smaller angle |
| Roughness | Signed scalar difference before tone mapping | Positive and negative control changes within the unclipped physical range |
| Image contrast | Signed difference in mean scene-linear luminance on identical registered patches with locked light and exposure | Brighter and darker calibration patches. Do not normalize each frame separately |

Before recording, specify the smallest physical or visual perturbation the intended claim needs to resolve and each channel's positive rounding allowance from the measurement encoding. Compute each bound as the largest absolute null in the fitting groups plus its rounding allowance. Verify **all** independent nulls are at or below that bound and the weakest required positive and negative responses are strictly beyond it in the specified direction. Unsigned channels need only the positive response. Also require that the predeclared challenge size itself exceeds the bound. Do not change a threshold after observing verification. Distinguish a missing channel from a failed null, wrong sign or unresolved challenge. Counts of anchors and frames are not independent trials.

## Decision for a future pair

Select the scoring set from the independent reference before revealing candidate predictions. Require a successful depth and image-position calibration, both geometry residuals within their bounds, unambiguous surface ID and no clipping for an image comparison. Never compare the device depth buffer directly to metres. Use actual relative light measurements, locked exposure and paired views. Reflectance changes from moving the camera require a separate return-to-pose or controlled light comparison. The signed physical contrast must exceed the corresponding bound before assigning a direction. Continue to report continuous state errors and near-zero effects outside this subset.

For fixed positive coverage, evaluate normal and roughness separately. A channel failing its controls cannot support a claim on that channel. A response detectable in a material buffer can remain undetectable in the image. A change in mask support is a separate boundary endpoint. Where both masks are zero, measure stale state and shader leakage, including the prediction before gating. No common positive support never counts as perfect attachment. Report eligible counts, losses of coverage and exclusions by group and by cause. A lack of usable observations is not evidence for equivalence. A measured signal above repeat noise is not a human perception threshold.

## Scope of this CPU check

Test the aggregation and channel decision on synthetic grouped summaries. Require collisions in any grouping axis, setting mismatch, duplicate records, invalid units and nonfinite numbers to fail closed. Exercise the exact threshold, a noisy null, a missing readout, wrong sign, unsupported image change, action-only change, support transition and zero-support controls. Swapping an evaluated candidate must have no effect on eligibility because the API receives no candidate values. The CPU check does not derive physical tolerances or certify real camera and measurement transforms, and it provides no new intervention outcomes.
