# When 256 readings are only 32 independent draws

Suppose each registration draw is copied eight times. Applying the [256-draw decision](PairedShift.md) to these copies raises the probability of a false decrease at the expanded lower boundary to **30.86%**. The false increase probability at the expanded upper boundary is **18.68%**. The intended allowance is 2.5% in each direction. The two numbers concern different hypothetical laws and should not be added.

For this grouped design a simple option is to draw one reading uniformly at random from each group, independently of the readings and of the other selections. Use the 32-draw test, with ambiguity counted against each claim. This directly targets the win probability of a uniformly selected reading from a random group.

## A second option using every reading

Assume 32 independent groups with the same distribution, each containing eight readings. Permit arbitrary dependence inside a group. For an increase count definite wins. For a decrease count definite non-wins, meaning readings outside the possible set. Let Xᵢ be the fraction counted in group i. Under the expanded null, its expectation is at most p, the appropriate upper bound on the success probability. For an increase use the upper independent benchmark plus 0.10. For a decrease use one minus the lower benchmark plus 0.10.

For any fixed integer k below 32, the positive part of Σ Xᵢ − k is convex in each coordinate and nondecreasing. Replace each coordinate in turn by a zero-or-one draw with the same mean. The chord from zero to one bounds the convex function from above, so this cannot decrease its expectation. Independence between groups allows each replacement, and increasing each mean to p preserves the upper bound. If B is binomial with 32 trials and probability p, then for t > k,

    Pr(Σ Xᵢ ≥ t) ≤ E[max(B − k, 0)] / (t − k).

Choose the k minimizing k + 40 E[max(B − k, 0)] before seeing any observations. Round that threshold upward to the next multiple of 1/8. The resulting rule needs at least **246 definite non-wins** for a decrease or **150 definite wins** for an increase. Otherwise leave the decision open. Choose a method in advance. These controls do not authorize choosing the more favorable result after seeing the data.

## Operating characteristics

We used unambiguous indicators. Boundary rows use the conservative endpoints of the expanded null, which account for uncertainty in the benchmark. The alternative win probabilities are 0.12 for a decrease and 0.44 for an increase. The first three columns use eight copies of each independent draw. The last two use fully independent readings.

| Column | Rule |
|---|---|
| 1 | Count all copies as independent, an invalid control |
| 2 | Randomly retain one per group |
| 3 | Use all copies with the convex bound |
| 4 | Apply the ordinary 256-draw test to independent readings |
| 5 | Apply the convex bound to independent readings |

The header for each direction gives k, the grouped success cutoff, the ordinary 256-reading cutoff and the 32-reading cutoff. For the decrease all cutoffs count non-wins.

```
below 30 246 223 31
boundary 0.30861174 0.01549974 0.01549974 0.023406704 1.6154362e-11
alternative 0.66239554 0.089723217 0.089723217 0.7095113 5.3179058e-06
above 18 150 113 19
boundary 0.18683028 0.010509941 0.010509941 0.02056961 1.0867248e-11
alternative 0.43792535 0.05825493 0.05825493 0.50602364 1.9136788e-06
```

In the copy case the two valid methods give identical decisions because counts come in multiples of eight. Under fully independent sampling the conservative rule loses substantial power. For example, at a true win probability of 0.44 its chance of declaring an increase falls below 0.000002, versus about 0.506 for the ordinary test. Using all readings does not guarantee a better decision.

Run `python -B registration-law/test_shift_clusters.py`. The [planned tests](ShiftClustersPlan.md) check rational binomial sums, ambiguity at both cutoffs and tiny examples with different patterns of dependence inside groups. This example does not estimate dependence in camera data. A [separate calculation](VisitShift.md) varies the pairing of offsets between the two stamp visits.
