# When a shading error offsets a forecast error

**In six of eight comparisons, approximating the analytic material reduced mean squared error in the predicted effect on shading normals. Mean distance increased in all eight.** The forecast was identical within each comparison. No change in the material could have improved the underlying frost forecast.

![For the normal-vector interaction, mean squared distance decreased in six comparisons and mean distance rose in all eight.](normal.svg)

[Fixed plan](Plan.md) · [All scores and counts](results.txt) · [Calculation](measure.py) · [Alternate shading check](check.py) · [Figure and report checks](figure.py)

## What changed

On each of 512 synthetic training nights we took the effect of idling with automatic defrost relative to parking after 180 seconds. We compared that effect between wet-first and cold-first histories. This four-way difference is the interaction. We measured it at 64 fixed coordinates, separately for roughness and tangent-space normal vectors. Distance is absolute error for roughness and Euclidean distance for the normal interaction. The vectors are differences, so an angle between unit normals would answer a different question.

Both [forecasts](../chronology/README.md) know weather and order. WeatherFlag omits arrival frost. Combined adds a four-bit frost reading. At each replay step the target uses the analytic material with that replay's own endpoint states. We compare it with the same analytic material, a fitted table and a neural material, all given identical predicted states.

## Where the offset comes from

At every point, S is the interaction error from using predicted states in the analytic material. R is the change from replacing the analytic material with a fitted one at those same states. Total signed error T equals S + R. Hence

    mean ‖T‖² − mean ‖S‖² = mean ‖R‖² + 2 mean(S · R).

A negative cross term offsets some error. Squared error falls only when that offset exceeds the squared residual. The table below shows changes in mean squared distance for the normal interaction, multiplied by one million. Counts give nights with lower, tied and higher squared error, in that order, relative to analytic shading of the forecast.

| Step | Arrival frost | Material | Residual² | Cross term | Net change | Lower / tied / higher |
|---|---|---|---:|---:|---:|---:|
| 2 s | Omitted | Table | 2.039 | −2.544 | −0.505 | 262 / 0 / 250 |
| 2 s | Omitted | Neural | 2.026 | −3.927 | −1.902 | 219 / 0 / 293 |
| 2 s | Four bits | Table | 1.845 | −2.130 | −0.285 | 237 / 4 / 271 |
| 2 s | Four bits | Neural | 2.009 | −1.872 | +0.137 | 178 / 4 / 330 |
| 10 s | Omitted | Table | 2.055 | −2.714 | −0.659 | 274 / 0 / 238 |
| 10 s | Omitted | Neural | 2.050 | −4.158 | −2.108 | 225 / 0 / 287 |
| 10 s | Four bits | Table | 1.860 | −2.242 | −0.382 | 243 / 4 / 265 |
| 10 s | Four bits | Neural | 2.023 | −2.010 | +0.013 | 184 / 4 / 324 |

The two-second neural result without the arrival reading illustrates the distinction. Mean squared distance fell 0.393%, although 293 of 512 nights got worse. Mean distance rose 0.386%. Squaring gives larger errors more weight. In only two of eight comparisons did squared error fall on a majority of nights. Percentage changes are descriptive summaries of the planned measurements.

All eight roughness cross terms were positive. Every fitted material increased roughness mean squared error. Across both channels, the ordering of the two fitted materials by mean squared residual always matched their ordering by total mean squared error. The neural material had lower squared error for normals with WeatherFlag at both steps. The table had lower squared error in the remaining six comparisons. This check found no ranking reversal.

A [comparison of shared and independent material choices](MaterialChoice.md) holds the distribution at every forecast endpoint fixed. Six apparent improvements in squared normal interaction error disappear when a separate material is drawn on each branch.

## Verification and limits

Run `python cancellation/measure.py` from the repository root. The script checks each point and the aggregate, computes the cross term again by polarization and reproduces the earlier neural distances. It checks analytic shading with scalar equations at the first and last probe and an alternate arrangement at every point. The network is evaluated again with transposed matrices and the table with a dense basis. The [figure script](figure.py) checks the printed identities, decisions and counts using decimal arithmetic.

These are small differences on four synthetic surfaces. Both steps reuse the same training nights. The conditions are neither independent trials nor tests of visible quality. The table design uses knowledge of the analytic target. A lower total error here gives no evidence of better physical calibration, natural ice rendering or player preference.
