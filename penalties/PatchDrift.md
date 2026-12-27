# A steadier thickness contrast still gave a less stable highlight

We took the [original training comparison](../article/ShortPaper.md) through a [specular response](PatchLightPlan.md) that uses the normal and roughness together. The higher training penalty reduced thickness drift in that study. Here it **increased RMS lighting drift from 0.03021 to 0.04298** with floating predictions. Of 164 storms, 7 improved, 136 tied and 21 worsened. Deleting any single pair left a positive RMS difference, ranging from 0.00711 to 0.01403.

We subtracted dry-first response from wet-first response at each site under the same light. Drift measures how much that contrast changed when we moved the intermediate update. Contrast error measures deviation from the floating analytic contrast. Endpoint error measures deviation in each history separately. All three columns use RMS over storms, sites and lights. The two errors pool both schedules.

| Output | Predictor | Drift | Contrast error | Endpoint error |
|---|---|---:|---:|---:|
| Float | Higher | 0.042977 | 0.041282 | 0.037785 |
| Float | Lower | 0.030209 | 0.040505 | 0.037459 |
| Float | Coarse | 0 | 0.034603 | 0.029401 |
| Signed | Higher | 0.102072 | 0.161270 | 0.128271 |
| Signed | Lower | 0.083348 | 0.159966 | 0.127915 |
| Signed | Coarse | 0 | 0.155304 | 0.126310 |
| Unsigned | Higher | 0.099607 | 0.174855 | 0.303245 |
| Unsigned | Lower | 0.081166 | 0.173432 | 0.303582 |
| Unsigned | Coarse | 0 | 0.162840 | 0.302769 |

The drift and contrast error rankings held for both [24-bit slope formats](PatchEffects.md) and after removing the overhead light in all three formats. Endpoint error reversed between the learned predictors only for unsigned slopes with overhead included. The coarse solver had the smallest error in every condition. Zero lighting drift here means no measured change after the material inputs were rounded. It does not prove the solver returned identical physical states.

Excluding overhead light cut the floating drift to 0.002189 and 0.001934 for the higher and lower penalties respectively. The absolute scale depends heavily on lighting. Each test kept all 16 original sites, material instance 100 and the common reference coverage. We reused the training data and fits. These retrospective synthetic comparisons establish neither perceptual significance nor transfer to unseen weather.

[Plan](PatchDriftPlan.md) · [Calculation](patch_drift.py) · [Independent check](test_patch_drift.py) · [Results](patch-drift.txt)

Result rows give output format, overhead exclusion flag, predictor (both for higher and main for lower) and the three table metrics. Paired rows count lower, tied and higher drift under the higher penalty, with a 1e−10 tie band. The omit row gives the smallest and largest difference after deleting one storm. A [lighting analysis](PatchMixture.md) separates random directions from simultaneous illumination.
