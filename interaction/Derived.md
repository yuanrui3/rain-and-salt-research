# Can a derived label reverse the ranking of a history predictor?

## Design before calculation

Use only invented positive masses per area and layer heights. No natural measurements, new storm groups or fitting. Take base-two logs in fixed units. With mass per area M, height H and derived bulk density D = M/H, use A − B − C + D₄ for the signed weather-by-action contrast in each log variable, in [the same branch order as the balance test](Balance.md). The fourth branch D₄ is distinct from the density symbol. Score errors in those contrasts. Compare equal sums of squared errors over (log M, log H) and (log M, log H, log density). Do not retune weights. Also check the squared norm after accounting for the exact covariance induced by independent unit-variance primitive contrast errors. Use the Moore–Penrose inverse on the two-dimensional support. Reject a contrast outside this support instead of projecting away an inconsistency.

## Complete finite check

Enumerate the 81 points (m,h) in {−4,…,4}², in units of 1/16 log₂, as primitive contrast errors. Construct them by shifting only branch A. Baseline log₂ M values are (2,1,3,1) and log₂ H values are (1,0,1,1). Derive density from the positive quantities on every branch. Independently verify the log contrast by a ratio of products. Compare all unordered pairs of distinct points. Report strict reversals, ties unique to each score, ties in both and strict agreements. Report the maximum ratio of the larger primitive loss to the smaller in a strict reversal and the first maximizing pair in lexicographic enumeration, if any. Use exact integer loss units with direct pair enumeration and an independent tally by grouped scores. Check the covariance result numerically by SVD and the identity on every point to absolute tolerance 1e−10 in log units. Test an extra 1/16 added only to the derived contrast at every point. Require rejection of each incompatible triple. Retain all failures.

## Interpretation

This checks weighting for a derived target under specified units and noise assumptions. It cannot estimate empirical frequencies or decide a user's utility for density. Treat a separately measured quantity or a proxy from a different plate as a different observation model.
