# The saved weights failed when coverage came from predictions

The only [shared storm table](StormResolution.md) that improved all six material scores used the reference to say where ice was present. When each prediction supplied its own ice coverage, **both contrast scores became worse than the coarse solver’s**. All four individual endpoint scores still improved. This occurred with the original coefficients and with their eight-bit versions.

| Prediction | Wet roughness | Dry roughness | Roughness contrast | Wet normal | Dry normal | Normal contrast |
|---|---:|---:|---:|---:|---:|---:|
| Coarse, either coverage | 548.618 | 609.074 | 306.104 | 188.615 | 189.307 | 76.157 |
| Saved bytes, reference coverage | 534.867 | 578.125 | 292.297 | 184.913 | 182.914 | 75.154 |
| Saved bytes, predicted coverage | 544.783 | 598.814 | 307.546 | 185.142 | 184.939 | 76.685 |
| New bytes, predicted coverage | 547.835 | 601.323 | 296.987 | 185.502 | 184.975 | 75.748 |

All entries are mean errors multiplied by one million. Wet and dry indicate which spell came first. A contrast is the wet-first value minus the dry-first value. Lower error is better.

## Which input changed?

We kept the weather, solver states, material, 16 registered sites and analytic target fixed. Of 656 scheduled states, 121 fitted coverage bytes changed and 98 changes reached the shader’s coverage factor. Three coarse bytes changed but all mapped to the same factors as before. Changing only the coarse coverage therefore had no effect. See the [fixed-table plan](WitnessCoveragePlan.md) and [all four coverage comparisons](witness-coverage.txt).

## What a second search established

With the fitted predictions still fixed, a [separate search](CoverageFeasiblePlan.md) using the reference to choose new weights found [a simultaneous improvement](coverage-feasible-registered.txt). We verified the scores by scalar replay after checking the order and site alignment against the earlier table. An initial implementation interleaved histories incorrectly with a reshape. We discarded that run and used an explicit axis permutation.

We then [interpolated between the two tables](CoverageBridgePlan.md) in steps of one percent. [Fifty of 101 tables](coverage-bridge.txt) passed under both coverage policies at full precision and 49 after rounding to bytes. The first simultaneous successes were 51% and 52% of the way toward the new weights respectively.

This is a comparison of one selected fit on the same 164 inspected pairs. We did not re-evaluate the other 127 fits with predicted coverage. The search has access to both histories and the answer. These results establish no online prediction rule.

Run `python -B witness_coverage.py`, `python -B coverage_feasible.py`, `python -B coverage_bridge.py` and `python -B test_witness_coverage.py` from this directory.
