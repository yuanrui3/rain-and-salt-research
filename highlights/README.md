# When interpolation gets the brightness right for two different reasons

[Design](Plan.md) · [Scorer](study.py) · [Independent arithmetic](audit.py) · [All metrics](results.txt)

**A stationary reference panel can miss local changes in light.** We constructed two sequences that give the camera exactly the same intensities at every position and time. In one the surface response changes. In the other the surface stays fixed and the local light changes. Both have a perfectly stable reference panel. No statistic of these observations alone can distinguish these two explanations.

This is a synthetic check of the [proposed melt diagnostic](../flash/README.md). No photograph was used. Each sequence has 100 frames, a fixed 64-sample patch and a separate 16-sample panel. We fit on 70 frames and omit two five-frame buffers around the 20-frame evaluation window. All samples are visible and unclipped.

## Patch errors

Values are mean absolute errors in linear intensity. The last column subtracts the smaller of the mean-image and nearest-frame errors from the interpolation error. A negative value favors interpolation. Scores summarize a whole window.

| Case | Mean image | Nearest | Interpolation | Difference |
|---|---:|---:|---:|---:|
| Static | 0 | 0 | 0 | 0 |
| Changing surface response | 0.009656 | 0.008774 | 0 | −0.008774 |
| Changing local illumination | 0.009656 | 0.008774 | 0 | −0.008774 |
| Changing uniform illumination | 0.018239 | 0.016572 | 0 | −0.016572 |
| Transient inside the gap | 0.003906 | 0.003906 | 0.003906 | 0 |
| Changing surface scored by rank | 0.009656 | 0.009012 | 0.001777 | −0.007236 |

**Drift and prediction error answer different questions.** Under uniform lighting change the mean absolute difference from the panel’s initial intensity was 0.019325. Interpolation predicted the panel perfectly. A check of prediction residuals alone would miss this drift. Even an explicit drift check on the panel cannot detect the patch-only lighting change constructed here.

**The clock matters.** When the sampling interval varies, interpolating by frame number introduces error even though the patch intensity is linear in elapsed time. The bright sets still have intersection over union of one for every method in this case. The rank run uses exactly the same values as the surface run. We count these two runs as one sample.

**A tie can conceal an event.** The transient affected four samples for ten frames. All predictors saw exactly the same fitting observations as in the static case. Each missed the entire change. In the ten affected frames bright-set intersection over union was zero. In the other ten both sets were empty. Static data produced 20 empty unions. We exclude these from the average and report their counts separately.

## Numerical checks

Run `python -B highlights/study.py` from the repository root. A second implementation uses exact fractions to compute predictions, percentile thresholds, bright sets and errors. Replacing every evaluation and buffer sample by a missing value leaves all predictions and thresholds unchanged.

Three results can also be checked directly. For rank r between 40 and 59 the linear interpolation error of the quadratic clock is (r − 34)(65 − r). Multiply its average by the mean slope 9/64 and divide by 16,384 to obtain 1,863/1,048,576 in intensity. The mean panel drift under uniform illumination is the average of r(r + 1) divided by 8 × 16,384, giving 2,533/131,072. The missed transient costs (4/64) × (10/20) × (1/8) = 1/256.

These examples do not measure the frequency of lighting changes in a real scene. They motivate checking local illumination, reporting absolute errors alongside relative gains and comparing matched histories with and without an intervention. Estimating surface normals or roughness still requires independent evidence about lighting and geometry.
