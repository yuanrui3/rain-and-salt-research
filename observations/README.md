# Can looking in on a pond change the predicted ice?

A player checks the same pond once during a time skip. Does the prediction at the end depend on when they looked? We simulated the update calls behind such a preview. In this synthetic example **saving the intermediate prediction changed the final effect of weather order, even with two calls either way**. Keeping the preview separate prevented that dependence by construction. The read-only prediction still had error.

## Early and late checks

We took 164 training pairs with 24–56 minutes of identical weather left after the wet and dry periods. We started each order from its own ten-second replay state. We checked the pond eight minutes after the start or eight minutes before the end. Each policy used two calls, each lasting at most one solver step for the coarse model. Committing swapped the same two durations. A read-only preview left the entire block for the second call. This controls call count. Total simulated time evaluated can differ.

The response is wet-first thickness minus dry-first thickness. Drift is the root mean square (RMS) of the change in that response between early and late checks. The other columns give mean absolute error (MAE) against one ten-second reference per order. All values are in mm.

| Update | Read-only drift | Commit drift | Read-only MAE | Early commit MAE | Late commit MAE |
|---|---:|---:|---:|---:|---:|
| Continuous | 0 | 0 | 0.000003 | 0.000003 | 0.000003 |
| Coarse | 0 | 0.000410 | 0.000391 | 0.000289 | 0.000351 |
| Learned correction | 0 | 0.003428 | 0.003974 | 0.008347 | 0.008025 |

The coarse model became more accurate with either commit despite its timing dependence. The learned correction became less accurate. The two-second reference gave the same directions. The continuous solution agrees across schedules within 1e−12. Its small reference error reflects time discretization.

### What reaches the surface?

We used each branch's reference ice coverage to control where the same frozen neural material could change. An analytic material driven by the reference state supplied the target. Both branches had nonzero coverage gates in 84 pairs, one in 17 and neither in 63. We retained all 16 fixed surface coordinates on each branch.

| Update | RMS drift in roughness response after commit | RMS drift in normal response after commit | Changed frost bytes across 328 branches |
|---|---:|---:|---:|
| Continuous | 0 | 0 | 0 |
| Coarse | 0 | 0 | 0 |
| Learned correction | 0.000546 | 0.000083 | 33 |

All 33 changes occurred under open gates. Read-only drift was zero throughout. For the learned update, mean absolute roughness response error rose from 0.000503 to 0.000825 early and 0.000830 late. Mean Euclidean error of the normal response rose from 0.000095 to 0.000134 at either time after rounding. Normal differences use unit vectors, with no conversion to angles. These small changes in synthetic channels do not establish visibility in images.

## Can subdivision error persist at familiar durations?

Only common blocks of 64 and 128 minutes keep both the full and eighth durations on the original eight-minute grid. The [earlier experiment](../subdivision/README.md) also included shorter and off-grid steps. We isolated these two durations and changed the number of calls. This comparison uses unequal work and can visit unfamiliar intermediate states.

| Update | Pairs | RMS drift, one vs eight calls (mm) | One-call MAE (mm) | Eight-call MAE (mm) |
|---|---:|---:|---:|---:|
| Continuous | 56 | 0 | 0.000005 | 0.000005 |
| Coarse | 56 | 0.006219 | 0.001969 | 0.000434 |
| Learned correction | 56 | 0.066150 | 0.005223 | 0.036862 |

The learned MAE rose in both groups, from 0.003822 to 0.039094 mm for 32 pairs at 64 minutes and from 0.007090 to 0.033886 mm for 24 pairs at 128 minutes. Off-grid durations are unnecessary for this failure. These subsets cannot quantify how much they contributed to the earlier result.

## Is exact zero a useful safeguard?

The [learned update](../transition/rollout.py) explicitly restores the input at zero duration. All three updates returned the exact input then. Over all 1,024 branch starts, mean absolute distances between the learned and coarse outputs were as follows.

| Seconds | Heat (mm ice equivalent) | Rime (0–1) |
|---:|---:|---:|
| 0 | 0 | 0 |
| 0.001 | 0.021598 | 0.006214 |
| 1 | 0.021596 | 0.006212 |
| 60 | 0.021506 | 0.006140 |

At one millisecond the coarse update itself moved heat by only 0.000000072 mm equivalent on average. All positive probes here are shorter than any fitted duration. They show why the zero check alone is weak. They cannot establish the mathematical limit or explain the error on longer blocks.

## Reproduce

From the repository root run `python -B observations/study.py` and `python -B observations/verify.py`. The [plan](Plan.md) fixes the comparisons. The [report](results.txt) includes both references, counts, branch errors and maxima. The [study](study.py) checks 28 endpoints with a separate scalar solver. The [audit](verify.py) groups by duration and recomputes 43 rows using the same fit and physics. The data are training examples. We measured no player actions, real water, rendered frames or held-out performance.

[How can the same predictions change rank when the lighting measurements move in time?](CrossFittedClock.md)

[What if all paths keep the same physical steps?](Commit.md)
