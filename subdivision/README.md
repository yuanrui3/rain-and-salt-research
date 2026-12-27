# The same storm gave different order effects when split into shorter updates

[Design](Plan.md) · [Replay](compare.py) · [Independent calculation](verify.py) · [Full report](results.txt)

**One call per weather block favored the learned correction on the two material errors. Eight calls favored the coarse solver on both.** The coarse solver had lower ice thickness response error at either schedule. The [continuous solution](../transition/cell.py) had lower errors than both on all three comparisons at both schedules.

This diagnostic uses the same 512 synthetic storm pairs used to fit the [existing correction](../transition/README.md). We changed only how often the update function ran within each constant weather block. Neither schedule received extra observations. Eight calls can shorten a segment to one minute, below the eight-minute minimum in the fitting data. Subdivision also changes the number of numerical steps in the coarse solver. The experiment cannot isolate the cause of any degradation.

## What changed at the common endpoint?

Each storm supplies two histories. Both start from the same state and receive the same wet and dry weather blocks in opposite order, followed by common forcing. The response is wet first minus dry first. We compare each predicted response with the same ten-second target response under both schedules. Errors below average absolute scalar differences or lengths of normal vector differences across all pairs. The normal metric measures the error of a vector change, in unit-normal coordinates.

| State source | Calls per block | Thickness response error, mm | Roughness response error | Normal response error |
|---|---:|---:|---:|---:|
| Ten-second target | 1 or 8 | 0 | 0.000041 | 0.000047 |
| 60-second replay | 1 or 8 | 0.000194 | 0.000183 | 0.000060 |
| Continuous solution | 1 or 8 | 0.000039 | 0.000064 | 0.000050 |
| Coarse solver | 1 | 0.012513 | 0.004899 | 0.000667 |
| Coarse solver | 8 | 0.003167 | 0.001012 | 0.000155 |
| Learned correction | 1 | 0.017571 | 0.002219 | 0.000305 |
| Learned correction | 8 | 0.113623 | 0.012109 | 0.001529 |

Every state source feeds the same frozen neural material, including the ten-second state control. The appearance target uses the analytic material with that ten-second state. We evaluate the same 16 UV centres at seed 100 and use the reference coverage gate separately for each branch. This isolates one way state errors can reach the surface. It does not measure an engine rendering or model the visibility of the entire pond.

The [ranking switch persists](SupportMix.md) when we change the proportions of pairs with one or two active histories. Keeping only pairs with neither history active produces a tie.

The [registration controls](Registration.md) show how two schedules can agree while both sample the wrong sites.

## Separating a shared shift from a changed response

For each storm subtract the one-call response from the eight-call response. Take the root mean square (RMS) over storms and, for surface measures, UV samples. Sum squared components before averaging vectors. This equals four times the RMS of the [history-by-schedule interaction](../scope/README.md). A common offset to both histories cancels.

| State source | Thickness drift, mm | Roughness drift | Normal drift |
|---|---:|---:|---:|
| Coarse solver | 0.028470 | 0.008946 | 0.001434 |
| Learned correction | 0.172675 | 0.022990 | 0.003459 |

A stable response can still be inaccurate. The 60-second control reproduced its own result under both schedules because all splits landed on the same step grid. It retained a thickness response error of 0.000194 mm. The continuous solver also agreed across schedules within numerical tolerance. The full report gives all four RMS components, including common bias, for both endpoints.

**Reference choice matters.** Giving a perfect predictor a ten-second target for one schedule and a two-second target for the other created 0.000101 mm of apparent RMS order drift. Using a single target for both schedules removes that artifact. Replacing both thickness targets with two-second labels preserved the coarse solver's advantage over the learned correction. These are different approximations to one equation.

## Near ties, coverage and release

- In 377 pairs the reference thickness responses were within 0.02 mm of zero. Learned response error on these pairs rose from 0.011491 to 0.101721 mm. Across all 1,024 branch endpoints, eight learned updates per block gave 32 false ice cases and 11 misses under the [specified thresholds](Plan.md). With one call per block the correction gave zero false ice cases and zero misses.
- At the common endpoint 280 pairs had active reference coverage in both histories, 42 in just one and 190 in neither. Of 677 branch-level frost bytes that changed between learned schedules, 83 changed where the gate was closed. The report retains those counts alongside surface errors.
- After the warm washout, thickness and material response errors were zero for all methods. Neither branch had active reference coverage. Subset means without samples are marked `NA`. The test makes no claim that liquid heat states were identical.

## Reproduction

Run `python -B subdivision/compare.py` and `python -B subdivision/verify.py` from the package root with Python 3.12 and NumPy. A separate scalar implementation checks 40 two-second state endpoints. A post-run audit expands the event sequence and applies a four-row sign matrix to reproduce 60 archived values for the coarse and learned updates. No new loss was trained or tuned. These training results show a measurable schedule effect. They do not establish transfer, a benefit from a new training objective or its effect on player actions.
