# Sensitivity to where a fixed site is placed

This is a retrospective check after seeing the nominal [tilt comparison](Results.md). In [§3.2 of the source](https://arxiv.org/pdf/2207.02897#page=9), uncertainty about the crater centre motivates an estimated radial position error of 0.3 cm. We borrow only the scale. In particular, it is neither a deterministic bound nor a distribution of errors for a later camera.

For a separate map query along one ray, freeze both displacement fits. Move all eight final sites by the same amount, −0.3, 0 or +0.3 cm. At each query use the same coordinate in both models and recompute the inverse. If either fit lacks a valid inverse on [7, 14] cm, record missing support without extrapolation. At supported sites retain the original comparison and tolerance. Report whether the two families agree on the larger difference and whether the sign within a family changes between any two supported queries. Do not infer stability between the three offsets.

Verify each noncentral site by the independent fixed-point and tangent checks at both step sizes. Recover the nominal comparisons exactly from the archive. Verify the supported interval from the two image boundaries. These checks do not move the observations used for fitting, change coefficients or model the joint effect of origin errors during calibration.

## Result

[All queries](offsets.txt) · [Code](offsets.py) · Run `python -B transport/offsets.py` from the repository root.

At 8 cm the two models disagreed at the nominal site. At 7.7 cm both gave the larger difference to omitting motion. At 8.3 cm both gave it to changing fits. At 13.5 cm omitting motion gave the larger difference under both models, yet moving either way by 0.3 cm reversed both rankings. The five sites from 9 through 13 cm favoured changing fits throughout the sampled shifts.

The 7.2 cm query was outside the common support. That leaves 23 supported locations out of 24 queries, with two comparisons each. Each cell in the output lists power first and exponential second. A zero in the change column at 7.5 cm compares only the two supported queries. Lack of coverage cannot establish stability.
