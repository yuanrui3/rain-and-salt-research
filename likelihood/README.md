# Which noisy readings are possible?

[Design](Plan.md) · [Reproduction code](check_noise.py) · [All 18 conditions](results.txt)

The earlier [off-grid experiment](../exposure/README.md) estimated local exposure by minimizing squared errors in simulated ice readings. But the simulation adds **bounded** integer noise and clips to the byte range. A fit with small residuals can still require a noise value the simulator could never produce.

With ±1 noise, observing 0 from an underlying 0 is twice as likely as observing 0 from 1. Both −1 and 0 produce a clipped zero from 0. For an observed triplet (0,10,10), the candidates (1,10,10) and (0,11,11) therefore have likelihoods 1/27 and 2/27, whereas their squared errors are 1 and 2. This constructed reversal motivated a comparison on fresh synthetic training storms.

## Primary result

We used all three pre-skip triplets and 4,096 candidate exposure values with wind and ±1 noise. Mean absolute thickness errors include both future orders and all sites.

| How we ranked candidates | Thickness MAE (mm) |
|---|---:|
| Minimum squared error | 0.01472023 |
| Any candidate consistent with the noise bound | 0.01248092 |
| Maximum likelihood including clipping | 0.01251614 |

Against squared error, likelihood reduced error by 0.00220409 mm, about 15.0% (paired 95% interval for the difference −0.00392421 to −0.00096364 mm). It changed 1,274 of 1,536 selections. Against feasibility alone it changed only 46 and increased mean error by 0.00003521 mm. That secondary difference is descriptive. **Accounting for the noise bound reproduced the gain.** We have no evidence here that the extra boundary weighting is necessary.

## Controls and limits

The three rules use the lower median among tied indices. If all candidates have zero probability, both alternatives use the original fit. No primary observation required this fallback. On the 17-point bank 237 of 1,536 windy sites needed it at ±1 and 716 needed it at zero noise. All methods agreed in every clean and still-air control. Conditions reuse the same 96 storms and 16 sites per storm. Only storms are resampling units.

Run `python -B likelihood/check_noise.py` from the repository root with NumPy. The output reports counts of fallback observations and changes in the likelihood choice against each comparator. Wind 0 means a calm prefix. The last four values are likelihood minus squared-error MAE, its two interval limits and likelihood minus feasibility MAE, all in mm. The same simulator supplies the data and candidates. Neither noisy sensors in nature, material appearance nor player perception was tested.
