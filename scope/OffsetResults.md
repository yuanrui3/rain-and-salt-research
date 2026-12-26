# Shared input errors at aligned and staggered thresholds

The [protocol](OffsetPlan.md) holds starting codes and reachable codes fixed. A is the largest absolute contrast at aligned thresholds. M averages the two staggered maxima. The final column counts eligible cases before rounding.

| Method | Codes | M = 0 | M > 0 | Min A/M | Median | Max | 2A ≤ M |
|---|---|---:|---:|---:|---:|---:|---:|
| neural | 38, 115 | 0 | 16 | 0.009703 | 0.182405 | 0.398938 | 16 |
| neural | 38, 179 | 0 | 16 | 0.000262 | 0.200481 | 0.524548 | 14 |
| neural | 38, 242 | 0 | 16 | 0.016783 | 0.188223 | 0.632727 | 11 |
| neural | 115, 179 | 0 | 16 | 0.000961 | 0.024653 | 0.344867 | 16 |
| neural | 115, 242 | 0 | 16 | 0.001643 | 0.058690 | 0.538868 | 14 |
| neural | 179, 242 | 0 | 16 | 0.000357 | 0.023423 | 0.363909 | 16 |
| neural | All | 0 | 96 | 0.000262 | 0.099425 | 0.632727 | 87 |
| analytic | 38, 115 | 0 | 16 | 0.003721 | 0.184548 | 0.392700 | 16 |
| analytic | 38, 179 | 0 | 16 | 0.014267 | 0.209158 | 0.515983 | 13 |
| analytic | 38, 242 | 0 | 16 | 0.022358 | 0.195889 | 0.639068 | 11 |
| analytic | 115, 179 | 0 | 16 | 0.000252 | 0.028842 | 0.355385 | 16 |
| analytic | 115, 242 | 0 | 16 | 0.002388 | 0.032341 | 0.546734 | 14 |
| analytic | 179, 242 | 0 | 16 | 0.001871 | 0.020641 | 0.356222 | 16 |
| analytic | All | 0 | 96 | 0.000252 | 0.115135 | 0.639068 | 86 |
| base | 38, 115 | 0 | 16 | 0.000000 | 0.000000 | 0.000000 | 16 |
| base | 38, 179 | 0 | 16 | 0.000000 | 0.000000 | 0.000000 | 16 |
| base | 38, 242 | 0 | 16 | 0.000000 | 0.000000 | 0.000000 | 16 |
| base | 115, 179 | 0 | 16 | 0.000000 | 0.000000 | 0.000000 | 16 |
| base | 115, 242 | 0 | 16 | 0.000000 | 0.000000 | 0.000000 | 16 |
| base | 179, 242 | 0 | 16 | 0.000000 | 0.000000 | 0.000000 | 16 |
| base | All | 0 | 96 | 0.000000 | 0.000000 | 0.000000 | 96 |

The neural material met the strict majority criterion (87 of 96).

An ideal affine ramp already gives zero aligned contrast. The shared offsets and synthetic calibration sites give no estimate of how often this happens under weather changes or how visible the difference is.

Run `python scope/offset_score.py` to reproduce this table.
