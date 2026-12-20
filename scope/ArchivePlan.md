# What if only three aggregate errors had survived?

This is a retrospective information check on [published synthetic scores](../penalties/weather.txt). The measured rankings are already known. The question is which comparisons a reader could certify if the signed interaction and the four individual coefficient magnitudes had been discarded and only the three averages in [the bounds](Margins.md) retained. Publish this rule before computing the reduced intervals. No new storms, model runs, selections or inference on natural surfaces.

## Inputs

Use every numeric `modes` row for the nine methods and the three channels ice, rough and normal. Do not use the MAEs. As in [the original scoring routine](../penalties/study.py), a normal contributes one squared Euclidean length per site. The same algebra works with this definition of mean square. The printed B, H, S, I columns are root mean squares of the four coefficients, not the three input mean squares of the bound.

First treat the four printed coefficients as exact decimal numbers. Square them to obtain B, U, V, I in the notation of the bound. Form the synthetic reduced report Q = B + U + V + I, H = 4(U + I), S = 4(V + I). Give only Q, H, S to the bound. Its feasible set permits arbitrary real residual fields on a common support. Do not impose limits based on the known physical model, unit normals, or similarities between fitted methods.

## Checks and interpretation

For each row report the interval for RMS interaction error and the printed drift. Verify by exact rational arithmetic that the interval for its square also equals [16 max(0, I − B), 16 (I + min(U,V))]. Confirm inclusion of 16I. Require the printed drift to agree with four times the printed interaction coefficient to 3 × 10⁻¹¹ absolute. This allows the rounding of both values to eleven decimal places. Stop on disagreement, missing or duplicate rows.

As a rounding check allow every coefficient RMS to vary independently by 5 × 10⁻¹², truncated below at zero. Ground this box in the four coefficient columns only. Do not use the printed drift to narrow it. Take the smallest lower and largest upper endpoint of the squared interval over all 16 corners. Verify with the explicit monotone formula above. Report these outer bounds separately. The sensitivity check varies the printed inputs, not the physical reference.

For each channel compare both against main, scaled and coarse. A strict ranking follows from reduced reporting alone if the upper bound of one method is strictly below the lower bound of the other. Report equal singleton intervals as ties and all other overlaps, including a shared boundary, as unresolved. Repeat for the rounding check. Compare against the actual printed rankings separately. Check the decisions using squared values before display rounding.

An unresolved result means this information reduction would be lossy in an unrestricted error class. It would not invalidate a measured ranking, demonstrate that all residual fields can arise in the pond, or establish that new capture data are required.
