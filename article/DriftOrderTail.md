# A reversal is possible but tightly bounded under one draw law

[Plan](DriftOrderTailPlan.md) · [All 15 bounds](drift-order-tail.txt) · [Calculation](drift_order_tail.py) · [Integer verification](test_drift_order_tail.py)

Under the [independent table draw](DriftOrderHalf.md) the probability of a nonpositive pooled normal drift difference is **at most 2.025 × 10⁻⁴⁵**. This is a conservative upper bound for a mathematical model. The worst-case negative assignment still exists, and the bound does not apply to correlated rounding policies or estimate how often a renderer fails.

The calculation depends on the inspected keys and the assumption that each key's table entry is drawn independently at each site. The 164 pairs share keys. Treating those pairs as independent observations would invalidate this argument.

## Derivation

Measure the signed score in integer units of 1/(164 × 16 × 2⁴⁸). After cancellation of signed quadratic terms, join keys that interact. At each of 16 sites, 18 disjoint components remain. The resulting 288 independent contributions need not have identical laws. We compute the mean m, variance v and minimum of each contribution X. Component minima add to the previously checked table minimum. Means and variances add to the earlier exact moments.

For one component put Y = m − X and b = m − min X. If b is zero, Y is identically zero. Otherwise for t ≥ 0,

    E exp(tY) ≤ 1 + v (exp(tb) − 1 − tb) / b².

Indeed, the identity

    exp(ty) = 1 + ty + t²y² ∫₀¹ (1 − s) exp(sty) ds

shows that the integral increases with y. Replace y by b inside the integral and use E Y = 0 and E Y² = v. For the sum to be nonpositive the sum of the centered shortfalls must reach the sum of the means. Markov's inequality therefore bounds its probability by the product of these moment bounds times exp(−t Σm), capped at one.

Every tested t gives a valid bound on the same event, so taking the smallest preserves validity. The tightest tested value was t = 2⁻²² in the integer units above. We used upward decimal arithmetic and enlarged each nearest-rounded exponential by one representable step. A second calculation enclosed all 15 bounds using integer Taylor intervals and repeated squaring. An exhaustive small example includes negative and constant contributions. No rare events were simulated.
