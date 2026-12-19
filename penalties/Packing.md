# Does the increase in material drift depend on rounding frost?

This follow-up uses the 164 previously examined training pairs only. The published eight-bit drift increase motivated this diagnostic. Fix the comparison before computing unrounded drift. Leave all original decisions, predictions and files intact.

## Single change

Reuse the [audited run](Inputs.md). Hold both weather histories, both schedules, physical predictions, ten-second reference cover gates, 16 coordinates, surface instance 100 and neural material fixed. Compute the continuous frost signal immediately before rounding from the scored state. Use the original smoothstep of ice thickness divided by 1.6 mm, multiplied by rime and 0.85. Compare nearest-byte frost divided by 255 with that continuous signal. Only the input to the material changes. Keep zero-support samples.

## Readouts

For main and both, measure the late minus early change in the wet-first minus dry-first response. Include scaled and coarse as controls. For roughness use the signed scalar and for normals use the three-component vector. Compute RMS over pairs and sites with the same weights as the published comparison. For each method and channel report both RMS values and the exact decomposition of packed mean square into continuous mean square, mean square of the rounding residual and twice the mean inner product of the continuous change and the residual. The residual is packed drift minus continuous drift at each site, before taking norms. It can cancel or reinforce the continuous signal.

Reproduce the packed drift to 1.01e-9 absolute tolerance against the earlier report. Require the squared decomposition to close within 1e-14. Check byte codes against the recorded material calls, recompute both RMS values by a separate loop over four-cell contrasts and verify zero rounding residual when feeding grid values. Include the coarse control even if its printed byte drift is zero.

## Interpretation

Classify both minus main separately by channel. Differences within 1e-9 RMS count as ties. If an increase remains with continuous frost, rounding is unnecessary for that direction. If it disappears or reverses, label the increase conditional on packing in this experiment. A sign difference alone does not imply that the continuous version is more accurate. No new fit, threshold tuning, visibility judgment, replacement of a failed result or claim about other materials.
