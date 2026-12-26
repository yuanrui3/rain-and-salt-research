# Comparing roughness bounds on the calibration grid

The neural material met the strict majority criterion (48 of 48 finite positive cases).

The [protocol](MaterialBoundPlan.md) compares the separate RMS bound with the exact factor for independent input changes. Ratios use only finite positive cases. The final column counts ratios of at least 1.25 before rounding.

| Method | Anchors | Infinite | Zero | Finite positive | Min | Median | Max | ≥1.25 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| neural | 0.15, 0.45 | 0 | 0 | 16 | 1.414218 | 1.416131 | 1.428134 | 16 |
| neural | 0.15, 0.70 | 16 | 0 | 0 | — | — | — | 0 |
| neural | 0.15, 0.95 | 0 | 0 | 16 | 1.414227 | 1.416284 | 1.477060 | 16 |
| neural | 0.45, 0.70 | 16 | 0 | 0 | — | — | — | 0 |
| neural | 0.45, 0.95 | 0 | 0 | 16 | 1.414214 | 1.414385 | 1.450350 | 16 |
| neural | 0.70, 0.95 | 16 | 0 | 0 | — | — | — | 0 |
| neural | All | 48 | 0 | 48 | 1.414214 | 1.416012 | 1.477060 | 48 |
| analytic | 0.15, 0.45 | 0 | 0 | 16 | 1.414214 | 1.416185 | 1.427525 | 16 |
| analytic | 0.15, 0.70 | 16 | 0 | 0 | — | — | — | 0 |
| analytic | 0.15, 0.95 | 0 | 0 | 16 | 1.414236 | 1.416492 | 1.479434 | 16 |
| analytic | 0.45, 0.70 | 16 | 0 | 0 | — | — | — | 0 |
| analytic | 0.45, 0.95 | 0 | 0 | 16 | 1.414214 | 1.414267 | 1.452120 | 16 |
| analytic | 0.70, 0.95 | 16 | 0 | 0 | — | — | — | 0 |
| analytic | All | 48 | 0 | 48 | 1.414214 | 1.416143 | 1.479434 | 48 |
| base | 0.15, 0.45 | 0 | 0 | 16 | 1.414214 | 1.414214 | 1.414214 | 16 |
| base | 0.15, 0.70 | 16 | 0 | 0 | — | — | — | 0 |
| base | 0.15, 0.95 | 0 | 0 | 16 | 1.414214 | 1.414214 | 1.414214 | 16 |
| base | 0.45, 0.70 | 16 | 0 | 0 | — | — | — | 0 |
| base | 0.45, 0.95 | 0 | 0 | 16 | 1.414214 | 1.414214 | 1.414214 | 16 |
| base | 0.70, 0.95 | 16 | 0 | 0 | — | — | — | 0 |
| base | All | 48 | 0 | 48 | 1.414214 | 1.414214 | 1.414214 | 48 |

The exact decimal 0.70 lies at the threshold between codes 178 and 179. A jump there makes the proportional bound infinite even for bounded outputs. These worst cases use fixed coverage and shared synthetic sites. They give no estimate of typical drift or visibility.

Run `python scope/material_bound.py` to reproduce this report.
