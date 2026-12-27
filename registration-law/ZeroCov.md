# Zero correlation still allows both zero and 48% joint wins

**Checking the two shift histograms and their correlation can miss the full difference between the two published examples.** We constructed two registration error distributions with the same uniform marginals and exactly zero correlation. In one, the neural material never beats the table on all four comparisons. In the other it does so with probability 123/256, about 48.05%.

The event is a strict win in mean squared response error for both shading normals and roughness at both 8 and 12 seconds after a stamp. The same reference translation applies to all 165 interior sites, both branches and both times. We reused the [original synthetic error fields](Results.md). Only the distribution of the translation changed.

## Constructing the two distributions

Normalize each offset by 2.5 mm. Divide each axis from −1 through 1 into 256 equal bins. A permutation assigns one vertical bin to each horizontal bin. Choose a row uniformly and draw the two coordinates independently and uniformly within its selected rectangle. Each axis is uniform and has mean zero. For permutation π, the covariance is

    M(π) / 256³, where M(π) = Σᵢ (2i − 255)(2π(i) − 255).

Both original permutations had positive covariance. We [specified a search](ZeroCovPlan.md) for swaps preserving the exact win count. At each step exchange the two columns giving the largest decrease in M among swaps that keep every selected rectangle classified and leave the number of winning rectangles unchanged. Break ties by the first pair in row order. Stop when M crosses zero.

| Target | Swaps | M before final swap | M after | Probability of using the permutation before the final swap |
|---|---:|---:|---:|---:|
| Zero wins | 41 | 16,664 | −27,016 | 3377/5460 |
| 123 wins | 17 | 8,328 | −161,132 | 40283/42365 |

Mix the last two permutations using the stated probability. Their expected M is exactly zero. Both give the same win probability, so the mixture retains it. The columns below are target, swaps, search outcome, initial M, final two values of M, mixture weight and the lower and upper probability bounds.

```
low 41 bracket 3604408 16664 -27016 3377/5460 0 0
high 17 bracket 3030884 8328 -161132 40283/42365 123/256 123/256
```

## Interpretation and checks

All intermediate assignments use only rectangles with a certified decision in the interior. Boundaries have zero probability under these laws. The [independent check](test_zero_cov.py) rebuilds the certificates by tent interpolation, integrates the signed coordinate product over the selected cells and rejects the original correlated laws and incorrect mixture weights. Run `python -B registration-law/test_zero_cov.py`.

The [earlier fair-sign restriction](Results.md) also forces zero correlation but places additional constraints on the signs. Its narrower range cannot be inferred from zero correlation alone. The lower example attains the minimum possible probability. The upper example is feasible and does not prove optimality. Neither distribution estimates an actual camera’s registration errors. A [bounded density example](BoundedCov.md) spreads probability across at least half of the grid. This retrospective comparison concerns simultaneous wins, which can differ from [average error](Means.md).
