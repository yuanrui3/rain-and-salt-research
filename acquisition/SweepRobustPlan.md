# Choosing timing weights when the noise ratio is unknown

Use the one-parameter family in SweepJoint with 0 ≤ λ ≤ 1/3. Keep total noise variance fixed at 10⁻⁸ and allow any fraction t in [0,1] of that variance to be shared. First derive a single minimax-regret choice for variance alone, with regret measured against the minimum achievable variance for each true t. Compare with the equal-component setting. Prove whether endpoint checks suffice. Select this weight without consulting response data.

Then use all 12 existing conditions. For each report the λ minimizing average expected squared error at each endpoint including deterministic response error, and the retrospective minimax-regret λ when the latter is included. Report worst regret for the variance-only rule, the equal-component rule and retrospective minimax, all against the best λ in the family for the true t. Average over the original 1248 positions. Do not claim generalization for the retrospective fit.

Verify with per-loss direct quadratic reconstruction at three weights, one unused interior weight, bounded scalar minimization on each noise endpoint and numerical maximum-regret checks over interior t. Retain ties and boundary optima. Use the existing synthetic observations and no new captures.
