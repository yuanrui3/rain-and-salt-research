# Choosing weights without knowing how much noise is shared

For variance alone, setting the [joint correction](SweepJoint.md) to **λ = 1/(3 + √3) ≈ 0.2113** minimizes worst-case regret over all mixtures of private and shared noise at a fixed total variance. Regret means the extra expected squared error compared with the best setting for the actual mixture. This choice uses no measured responses.

With the synthetic lighting response included, the same choice can lose to λ = 0.25. At full offsets and byte frost the neural material gives worst regret of 4.016 × 10⁻¹⁰ at 0.2113 and 2.241 × 10⁻¹⁰ at 0.25. The best retrospective choice is about 0.3127. We computed it on the same responses used to score it. A [transfer check](SweepTransfer.md) applies this choice to other durations. This comparison illustrates the cost of ignoring deterministic error and does not validate a new setting on unseen data.

## Why the extremes suffice

Let t be the shared fraction of total variance 10⁻⁸. For each fixed λ, the expected squared error is affine in t. Subtract the error at a competing fixed setting. The difference is still affine. Regret is the pointwise maximum of those differences over all competitors, hence convex in t. Its maximum on the closed interval is attained at one or both endpoints.

Ignoring deterministic error, the private and shared endpoint regrets are proportional to 3λ² and (1 − 3λ)². Both use the same factor, the total variance times the mean squared norm of the affected weight correction. Equating the increasing and decreasing terms gives the stated solution within [0, 1/3].

For the full comparison the deterministic error vector is affine in λ, so its mean square is quadratic. Add the relevant variance term at each endpoint. Minimize both quadratics on the allowed interval, retaining boundary solutions. Between their minimizers the two regrets move in opposite directions, so bisection finds their intersection. If the minimizers coincide, that common choice has zero regret.

## Results

The first line gives the variance-only choice and its worst variance regret followed by the worst variance regret at 0.25. Each subsequent row gives material, precision, offset scale, the private and shared endpoint optima, retrospective minimax choice, then worst full regrets for the variance-only choice, 0.25 and the retrospective choice. We average uniformly over all 1,248 positions in the [isolated loss test](SweepMissing.md). Units for regret are squared lighting response.

```
fixed 0.2113248654 1.821907284e-10 2.549793956e-10
reference continuous 1.0 0.0006883381485 0.3332707887 0.2114695171 1.821637755e-10 2.542451164e-10 1.817318681e-10
reference continuous 0.5 4.311541476e-05 0.3333294217 0.2113339246 1.821890403e-10 2.549334035e-10 1.821619852e-10
reference continuous 0.25 2.694942706e-06 0.3333330889 0.2113254316 1.821906228e-10 2.549765209e-10 1.821889318e-10
reference byte 1.0 0.2445290504 0.3333333333 0.3129969789 4.028161957e-10 2.24848321e-10 3.488450462e-11
reference byte 0.5 0.006734817528 0.3313042402 0.2115355399 1.785011891e-10 2.509640639e-10 1.778748708e-10
reference byte 0.25 0 0.3333333333 0.2113248654 1.821907284e-10 2.549793956e-10 1.821907284e-10
neural continuous 1.0 0.0006872848279 0.3332707952 0.2114692184 1.821635987e-10 2.542464446e-10 1.817325832e-10
neural continuous 0.5 4.304927026e-05 0.3333294221 0.2113339059 1.821890292e-10 2.549334868e-10 1.821620301e-10
neural continuous 0.25 2.690807227e-06 0.3333330889 0.2113254305 1.821906222e-10 2.549765261e-10 1.821889346e-10
neural byte 1.0 0.24384207 0.3333333333 0.3127272745 4.01644987e-10 2.240837184e-10 3.525896245e-11
neural byte 0.5 0.006684977359 0.3313196437 0.2115341375 1.785291788e-10 2.509935312e-10 1.779070084e-10
neural byte 0.25 0 0.3333333333 0.2113248654 1.821907284e-10 2.549793956e-10 1.821907284e-10
```

Run `python -B acquisition/test_sweep_robust.py` for the [planned checks](SweepRobustPlan.md). The independent calculation reconstructs every loss at three settings and checks a fourth, then minimizes numerically across 101 noise mixtures. The endpoint argument covers the intervening mixtures. These are hypothetical noise regimes on one simulated weather pair.
