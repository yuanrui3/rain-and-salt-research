# Both roughness intervals cross the engineering allowance

[CPU comparison](compare.py) · [Numeric results](results.txt) · [Independent checks](verify.py)

On 96 reused training storms, the three-reading inverse with 128 candidate exposures required 393 physical event steps per isolated site, compared with 12,297 for 4,096 candidates. These totals include nine steps to replay the chosen site. Sharing one candidate bank across 16 observations of the same storm reduces the counts to 33 and 777 per site. Each query still needs its own byte comparisons. These are operation counts. No runtime comparison was made.

## Cost and error

For each storm, subtract the dense fit's error from the cheaper fit's error after averaging over sites and forecast orders. Positive differences indicate a penalty for the cheaper method. The table gives 95% paired percentile intervals from 5,000 storm resamples in the clean, windy condition.

| Error | Mean increase | Interval | Allowed increase | Upper endpoint below allowance |
|---|---:|---:|---:|---|
| Thickness, mm | 0.00017955 | [0.00009955, 0.00027440] | 0.001 | Yes |
| Signed order contrast, mm | 0.00003515 | [0.00001296, 0.00006246] | 0.001 | Yes |
| Neural roughness | 0.00002078 | [0.00000176, 0.00005460] | 0.00005 | No |
| Neural normal, degrees | 0.00008724 | [−0.00002560, 0.00029464] | 0.005 | Yes |
| Table roughness | 0.00002183 | [0.00000197, 0.00005678] | 0.00005 | No |
| Table normal, degrees | 0.00013299 | [0.00001109, 0.00036032] | 0.005 | Yes |

Both roughness estimates have mean penalties below the chosen limit, but their uncertainty extends beyond it. Keep the 4,096-candidate control. These results do not establish that the cheaper method violates the tolerance in the population. In still air, the single and full readings gave identical results at each resolution. True exposure recovered the physical labels exactly, as expected from using the same equations.

The tolerances were chosen after seeing the earlier training results for the neural material. The paired intervals describe sensitivity to storm sampling within one synthetic generator. They say nothing about human detection thresholds. The true coverage mask can hide state errors, and the analytic surface and frozen fitted table share a known structure. Neither weather transfer nor image quality has been tested.

## What the comparison holds fixed

The [generator](../shelter/check.py) supplies the same initial state and weather for 16 sites per storm. The query exposures are (8i + 5)/128 for i from 0 through 15. Neither midpoint bank contains them. Each estimator minimizes the sum of squared byte differences over cover, thickness and frost, using either the last hourly reading or all three. Ties select the lower median. Only the initial state, prior forcing and those readings enter the fit. Controls fix exposure at 0.5 or use the exact value.

The chosen site replays three prefix blocks and two three-block forecasts. The forecasts reverse the wet and dry blocks before a common tail. Order error measures absolute error in the signed wet-first minus dry-first thickness difference. Both the [network](../materials/ice.py) and [table](../lookup/trial.py) receive predicted frost and true coverage on the same 4 × 4 grid. The target uses the analytic surface at the true state.

For K candidates the full history compares 9K bytes and the last observation compares 3K. Both use 3K prefix steps plus nine replay steps. Each material uses 32 samples per site across the forecasts. The six intervals share the same storm draws with seed 8361. All upper endpoints must fall strictly below their respective allowances. The intervals are marginal and offer no simultaneous coverage guarantee.

## Reproduction

From the repository root run

```sh
python -B inverse-cost/compare.py
python -B inverse-cost/verify.py
```

The comparison checks the earlier [wind](../exposure/case-00.md) and [calm](../exposure/case-01.md) results. The verifier recomputes 512 selections by direct integer sums, then uses storm multiplicities to check all six intervals against the archived report. This second calculation checks the resampling and decisions using the same underlying scores. The [reference replay](../integration/README.md) separately tests sensitivity to numerical integration.
