# Can spatial variation undo a directional gain?

The [common-direction experiment](DirectionalResults.md) found positive gains along every shared axis. A curved surface can map one world direction to different local directions. Here we allow one unit axis per registered site. Freeze before computing site spectra. The aggregate spectra are known. No new training, test histories or renderer captures.

## Registration and loss

Keep all [directional inputs and groups](DirectionalPlan.md). A site is the pair (night index modulo four, sample index within that surface). The four jittered grids in the [surface code](../coupled/run.py) have distinct locations and material phases. Do not merge equal sample indices across surfaces. Hold each site's axis fixed across nights, orders, actions and forecasts within a comparison.

At site s form D_s, the mean difference of error outer products (uniform minus ordered) over both orders and all included nights visiting s. Weight each site by its fraction w_s of all observations. Thus each of the 64 sites on a surface with n of N nights has weight n/(64N). Omit unvisited surfaces and report the four night counts. The weighted matrix sum is the earlier D.

## Exact stress test

The smallest possible gain is G = sum_s w_s λ_min(D_s). Each term is minimized by its own lowest eigenvector, and no choice couples sites. Compare G with the minimum C for one common direction and the analogous per-surface minimum F (pool matrices within each surface before minimizing, then weight by night counts). Report G, F, C, and the number of sites with minimum below −1e-12 for every group and material.

Primary decision on the 121 two-second collisions: require G above 1e-12 for both materials. A value below −1e-12 exhibits a reversal for that material. Otherwise treat values within tolerance as unresolved. Report the other groups separately. A minimizing field is an adversarial mathematical construction. No claim that it is smooth, occurs in the engine or corresponds to clamped lighting.

## Limited variation

Also report a sufficient angle in degrees. For an axis q_s within acute axis angle θ of a common q, the difference of the two unit projectors has eigenvalues ±sin θ and zero. Its trace product with D_s is therefore bounded in magnitude by the spectral range of D_s times sin θ. Define R as the weighted mean spectral range. Then gain is at least C − R sin θ. If G exceeds tolerance, report 90 degrees. Otherwise report arcsin((C − 1e-12)/R) in degrees, clipped to [0,90] after clamping the ratio to [0,1]. Interpret this as a sufficient open interval below the reported boundary, never an optimized failure angle. Require positive C and handle zero R via the constant case.

## Checks

Recover archived common spectra and direct pooled matrices, verify G ≤ F ≤ C, and project original errors onto the minimizing axes to recover G and F within 1e-12. Verify weights sum to one. Test unequal surface counts, a reversal despite positive pooled gain, identical isotropic matrices and a rotated projector inequality on constructed data. Any failed check blocks interpretation.
