# Does mean preservation survive the material function?

Use only the invented records and the nine quarter-code values in [Offset.md]. Evaluate [the analytic and frozen neural materials](../materials/ice.py) on the 16 cell centres of a 4 × 4 uniform grid, training phase zero, coverage one, input frost x/255. No new weather groups, fitting, ranking of materials or real image claims. Retain both roughness and the three-vector normal in tangent coordinates. Do not renormalize a mean normal.

For each channel and record report the RMS over sites of the difference between the offset-mean signed contrast and the continuous-input signed contrast. Count records above 1e−12 RMS and give the maximum and the pooled RMS. Also report the pooled square root of the mean squared deviation from the offset mean. Treat the four observations with one shared offset. Compare the result with using independent offsets. Report lower, tied and higher counts with a 1e−12 tolerance on RMS. Compute vector lengths before averaging squares.

Check the shared mean and variance two ways. Enumerate offsets exactly on the quarter grid. Independently use linear interpolation between adjacent code outputs for the mean, and the covariance between step indicators for the variance. Check the independent formula by direct enumeration of all four independent offset slots on the two specified example records. Check a linear control, all equal records and integer codes. Require absolute agreement of means and mean squares to 1e−12. Withhold interpretation on mismatch.

These calculations test mathematical sensitivity to representation at a fixed phase. They leave the observed 164-pair comparison untouched. No selection of a favourable offset or claim about error against nature.
