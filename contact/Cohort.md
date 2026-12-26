# Did the material get worse as the film dried?

A retrospective check on the [stamp replay](README.md) compares two readings of the same neural estimate. From 8 to 10 seconds the average error in the normal response rose on the jointly wet sites and fell on the same 19 affected sites tracked through both observations. The roughness response showed the same reversal. These directions are already visible in the [archive](results.txt).

## Separate the change at fixed sites from the change in membership

Let A be the jointly wet sites at 8 seconds and B the jointly wet sites at 10 seconds. Verify that B is a subset of A. For each channel take e(t,S) to be the mean error of the signed action effect at time t on set S. Include unchanged sites with zero error.

The change in the reported mean is e(10,B) − e(8,A). Split it into e(10,B) − e(8,B), which compares the same sites through time, and e(8,B) − e(8,A), which changes membership while holding time fixed. This ordering gives one descriptive decomposition. It does not attribute causality.

Replay the five archived methods on the same registered sites. Report both channels for each method. Check each total against the difference of the two published shared means within 1.01e−9, accounting for rounding. Check the neural fixed-site values against the 19-site means after accounting for the zero-error sites. Also compute the alternative split through e(10,A). The sites lost from the jointly wet set still have a well-defined material under the dry-surface convention. Verify both sums within 1e−12.

Preserve increases, decreases and ties at tolerance 1e−12. Identify any direction changes that depend on which fixed cohort is used. Do not extrapolate to empty sets at 12 seconds or to a measured material.
