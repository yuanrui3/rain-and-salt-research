# Adjacent frost codes at arbitrary common coverage

Test whether one frost level suffices to guarantee at most one roughness and one normal-component byte of deviation for every common gate in [0,1]. Fix codes 0 through 217, all 217 adjacent pairs, phases 100, 0, 142, 251, the 16 registered centres and the neural and analytic materials. No weather selection. Report failures without changing inputs.

For each material and phase recover unit-gate slopes and affine roughness coefficients. Verify clipping is inactive. Bound raw byte changes by 255 times the largest adjacent roughness coefficient difference and 127.5 times the largest Euclidean slope difference using nonexpansion of normalization for lengths at least one. Translate the latter chord bound to degrees. Require both raw byte bounds below one by more than 1e-9 for the sufficient test. An inconclusive bound alone does not establish a violation.

Independently recompute coefficients from scalar waves and check direct evaluations at common gates 0, 0.37 and 1. Scan all 256 coverage-byte smoothstep gates for attained rounded maxima. Distinguish this scan from the continuous bound. No claims for differing coverage, new sites or unseen phases.
