# Can one time choice serve both histories and all sites?

A [later calculation](StormResolution.md) ruled out the remaining fit. Here we report the first searches.

**One fit passed, one failed, and one remained unresolved** among the three fits that passed with [independent local choices](JointBudget.md). These results narrow the number of possible successes to one or two across the original grid of 128 fits. Each storm pair may have its own blend of the early and late predictions, but that blend now applies to both histories, all 16 registered sites and both material channels. We normalize each mixed normal before scoring.

| Draw | Partition | Interaction weight | Best worst roughness excess × 10⁶ | All six scores |
|---|---:|---|---:|---|
| 18027 | 2 | Lower | −4.715 | Unresolved |
| 18038 | 1 | Higher | −13.793 | Pass |
| 18038 | 1 | Lower | +10.131 | Excluded |

## Why separate minima were misleading

We first [minimized three roughness errors separately](SharedOrderPlan.md). Each mean could beat the coarse baseline in every fit. But the preferred storm weights can conflict. For draw 18038 with the lower interaction weight, even the best compromise leaves at least one score too high. In particular, putting equal importance on wet-first error and contrast error alone certifies the failure.

For the [joint calculation](StormFeasiblePlan.md) we subtract each coarse score less 10⁻⁹ from its corresponding mean error and minimize the largest of those three excesses. The table gives the optimum. A negative value means that a single set of storm weights clears all three roughness thresholds.

At each storm we enumerate both endpoints and every zero crossing of the 48 signed residuals. Between crossings the absolute errors are linear. A weighted average of the three excesses bounds their maximum from below. We search for weights that raise this lower bound. For each choice the weighted minimum separates over storms and we check it independently with a weighted median. To obtain an upper bound we average the candidate blend coefficients and rescore the predictions directly. Both bounds agree within 10⁻¹¹. See the [individual minima](shared-order.txt) and [joint certificates](storm-score.txt).

## Adding normals

For draw 18038 with the higher interaction weight, the same coefficients also beat all three normal baselines. For draw 18027 the normal contrast error remained above baseline. Neither [interpolating toward lower normal errors](StormNormalsPlan.md) nor a [second search emphasizing the normal contrast](StormRepairPlan.md) found a simultaneous improvement. The calculated lower bounds do not establish impossibility. Both [the first search](storm-normals.txt) and [the follow-up](storm-repair.txt) retain the failure.

All choices use the reference and reuse 164 inspected pairs. This is a test of what mixtures can represent. It cannot establish an online policy, perceptual benefit or accuracy for new weather.

Run `python -B shared_order.py`, `python -B storm_score.py`, `python -B storm_normals.py`, `python -B storm_repair.py` and `python -B test_storm_score.py` in order.
