# Does the forecast gain reach new lighting directions?

## Question fixed before scalar shading scores

We know the [forecast errors](../chronology/README.md), the [material errors](../cancellation/README.md) and the [noise diagnostic](README.md). The latter uses an invented local derivative model. We now propagate the two existing forecasts through a nonlinear shading calculation at the original registered sites. Use only the 512 training nights, the existing four whole-night folds and their fixed predictions. No tuning or new fitted model. Keep both replays separate.

## Rendering

For each step use its own two endpoint labels under each order. Retain WeatherFlag and Combined. Include the exact replay as a control. For each state source evaluate the analytic, fitted table and frozen neural material at the same 64 probes in the common tangent frame used by the cancellation check. Do not change coverage. Use the Full synthetic layout from the noise test. Split its twelve lights into the first eight planar directions and the last four outside that plane. All use the same overhead view. No directional response is used in fitting. These are evaluation probes, not an independent capture or a learned lighting extrapolation task.

Let n and r be a unit normal and roughness. Map roughness to p = 2/r² − 2 for this synthetic calculation only. Use the same diffuse and highlight amplitudes as the noise study. The scalar signal is

    I = max(0,n · L) [0.3 + 0.5 max(0,n · h)^p]

where h is the normalized sum of the lamp and view directions. Require 0 < r < 1. Report any clipped dot products and keep them in the scores. Evaluate endpoints before taking differences. This is a declared proxy without physical calibration. Do not infer human visibility from the previous noise threshold.

## Comparisons

Form the action difference as idling with automatic defrost minus parked at 180 seconds. Subtract the cold-first action difference from the wet-first difference. For each replay, light group, state and material report mean absolute endpoint error and mean absolute interaction error against the analytic material at replay states. Average over sites and directions within a night before averaging nights, with equal weights. Report the mean absolute target interaction as the zero-interaction baseline.

For each material and light group compare Combined with WeatherFlag. Record a gain only when both errors decrease by more than 1e-10 at both steps. For each state source compare table and neural interaction errors at each step and light group. Record the lower error or a tie within 1e-10 and whether this choice changes from the exact-state comparison. Report every exception. No significance, transfer to new scenes, or generalization claim.

## Verification

Check the scalar signal against an independent half-angle implementation at the first and last probe on every night, action, order, material and state. Recompute interactions as signed four-term sums and check zero interaction for identical orders. Require agreement within 1e-10. Reproduce the previous scalar forecast interaction errors and both neural material interaction errors. Preserve exact zero for the reference control. Stop interpretation on any discrepancy.
