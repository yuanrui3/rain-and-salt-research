# Can numerical reference choice change the preferred material?

The [crossed study](FullCross.md) varied the sampling grid and surface pattern while each forecast used its own replay as the target. The [offset analysis](CrossOffset.md) showed that forecast error can compensate for material error. Here we change only the replay target. Freeze before reading any off-diagonal resolution scores.

## Paired controls

Use the same 512 previously examined training nights, all four weather and action branches, both forecast inputs and the direct replay control. For a fixed source step (2 or 10 seconds), keep the predictions, fits, state inputs, lamps and material outputs exactly as before. Score both methods first against that step's analytic replay interaction and then against the other step's analytic replay interaction at identical phases, positions, directions and times. Check the training-prefix identities, event order, forcing, timestamps and commands across files before interpreting differences. No held-out data, new solver, tuning or models. The two resolutions are deterministic alternatives and neither is assumed exact.

Report neural minus lookup mean absolute error for assigned, four diagonal and all 16 cells separately. Average uniformly over sites and lamps inside their original groups and over the selected cells for each night. Then weight the nights equally. Retain all 36 rows. The primary question is whether changing the common target step changes the strict ranking in each fully crossed row. Report the mean absolute difference between targets as a separate scale. Use the existing 10⁻¹⁰ sign dead band.

## Switching a subset of whole nights

As an additional sensitivity diagnostic allow a separate choice of either target step for each night. A switch applies to all branches, sites, lamps, cells and methods in that row. No per-pixel or per-branch selection. For each row report the minimum and maximum possible overall gap and the fewest switches away from the original target needed to lose its strict preference and to reach a strict opposite preference. Use zero for initial loss of strict preference if initially tied, mark reversal undefined in that case, and distinguish impossible cases. This is an adversarial sensitivity analysis within each row. Optimizers can differ between rows. Neither a realistic solver nor a probability distribution is inferred.

## Audit

Sort paired changes by how much they reduce the original signed margin. For any fixed count the largest sum uses the largest favorable changes. Check both sides of each reported threshold by direct recomposition. Verify with exhaustive masks on fabricated small examples covering ties, repeated gains, zero change, both directions and impossible crossings. For every real comparison recover all original weighted gaps from the archive within 1.1 × 10⁻¹⁰. Rebuild signed interactions at the two endpoint probes by scalar sums. Check the pointwise bound on change in gap by twice the absolute target change. Verify attaining masks for each endpoint and compare with the center and radius from paired half-sums and half-differences. Require finite scores and all cells. Stop on an unexplained discrepancy and retain all negatives. No claim of convergence, visibility or generalization.
