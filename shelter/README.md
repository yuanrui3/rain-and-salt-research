# When does earlier pond ice reveal wind shelter?

**Earlier observations helped only when wind exposed differences among the candidate sites.** With a windy three-hour history, the simple physical fit using all three observations reached the minimum attainable mean absolute thickness error on this finite population to the printed precision. A learner given the same information has no demonstrated accuracy advantage to pursue here. With a calm history, every exposure value produced identical observations. More samples of the same calm conditions could not distinguish the sites in this model.

[Frozen design](Plan.md) · [Implementation](check.py) · [Complete report](results.txt) · [Input digests](../SHA256SUMS)

## What the fit observes

For each of 96 synthetic training weather templates, we varied a fixed wind exposure factor across 17 equally likely values. Known information included starting heat and rime, offshore position and meteorology. The visible samples were three successive hourly triplets of 8-bit cover, thickness and frost. We matched the triplets to candidate simulations, selected the lower median exposure among exact matches, and advanced that state through both weather orders to a common final segment. Nothing observed after the skip entered the fit. A second run of each template set only the preceding wind to zero.

| Pre-skip wind | Input to estimator | Unique exposure | Thickness MAE (mm) | Absolute order-effect error (mm) | Gated neural roughness MAE |
|---|---|---:|---:|---:|---:|
| Calm | Last or all samples | 0% | .06495 | .01256 | .001956 |
| Windy | Fixed midpoint | — | .07271 | .01399 | .002435 |
| Windy | Last sample | 33.2% | .01907 | .00603 | .000695 |
| Windy | All three | 65.4% | .00860 | .00529 | .000510 |
| Windy | True exposure | — | 0 | 0 | .000214 |

For windy prefixes, using all observations reduced thickness MAE by 0.01048 mm (54.9%). The paired 95% bootstrap interval for the difference, history minus last, was [−0.01416, −0.00715] mm across weather templates. Against two-second simulator references the respective errors were .00863 and .01910 mm. The improvement is smaller than one 10/255 mm thickness code. The other two byte channels can also reveal changes. These values have no calibrated perceptual interpretation.

In 53.1% of calm histories, equally compatible sites differed in future thickness by over 0.2 mm for at least one event order. That figure was 4.35% when all three windy samples were available. The lower bound is the mean error around the median future thickness in each indistinguishable group, evaluated separately for each order. Future values enter this diagnostic alone. It applies only to this exact grid, prior and noiseless evidence.

## What reaches the material

The same frozen network and quadratic approximation sampled 16 fixed coordinates with a common mask from the reference cover. The all-history estimate reduced gated network roughness error by 26.5% versus the last sample. Normal error moved from .01659° to .01565°. With no masking the roughness errors were .000849 and .000607 respectively. The fitted quadratic's gated normal error increased slightly from .122897° to .122903°. A mask can conceal a state mistake and the analytic appearance function is synthetic. These checks do not establish a visible gain, generalization across surface families or any GPU performance benefit.

## Decision and cost

All six [screening conditions](Plan.md) passed. This permits development work only. Before learning, compare off-grid exposure, uncertainty from quantization and a continuous or denser inverse fit. Require either lower error with additional legitimate observations or reduced cost at matched accuracy. Include still-air ambiguity as a failure control. The earlier action study remains separate. No training or validation/test generation occurred during this check.

Each all-history inversion needs up to 51 cell advances for the prefix and three more to forecast one order from the selected state. The reported sweep caches all candidate paths for all methods and diagnostics. It computes 29,376 constant-block advances, a separate two-second replay of the same paths and 1,880,064 total point evaluations across masks, state sources, analytic targets and the two material approximations. These are workload counts. They exclude engine rendering, actual runtime and memory transfers.

## Reproduce

From the repository root run the following with Python 3.12 and NumPy 2.3.5.

```sh
python3 shelter/check.py
python3 shelter/verify.py
```

The [standalone cell](../transition/cell.py) implements the thermal equations in NumPy. The verification script checks candidate selection and the error bound by enumerating tied examples independently.
