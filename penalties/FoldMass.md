# The original fold sizes do not explain the pooled directions

Giving each of four folds a quarter of the weight preserves all five [published directions](Concentration.md). It moves 5/164 of the total weight, about 3.05%. The nearest tie across the five comparisons needs about 19.30%, for continuous normal drift. [Moving weight within folds](PairMass.md) instead can erase the continuous normal ranking with about 0.356% of total weight. This calculation holds the predictions and relative weights within each fold fixed. [Refitting on other folds](../fold-choice/Results.md) can change predictions.

## How far is a tie?

Within fold i let dᵢ be squared RMS drift under the higher interaction weight minus squared RMS drift under the lower weight. Squaring undoes the root before pooling. With fold masses q, the sign of the pooled RMS difference equals the sign of Σ qᵢ dᵢ because the square root is increasing. The original masses p are 45, 42, 39 and 38 divided by 164. The amount moved is half the sum of |pᵢ − qᵢ|.

The first letter uses p and the second uses equal weights. L means the higher interaction weight reduced drift. H means it increased drift. Each final number is the smallest amount moved to reach equality in that channel alone, rounded to eight decimal places.

```
uniform 5/164
ice L L 0.73478908
byte_rough H H 0.24510480
byte_normal H H 0.40971783
continuous_rough H H 0.22642825
continuous_normal H H 0.19297533
```

## Why the transfer is minimal

Reverse every sign if necessary so the initial gap is positive. For a fixed amount moved, the greatest decrease comes from taking weight from the largest dᵢ first and giving it to a smallest dᵢ. Exchanging any less effective donor or recipient for a more effective available one cannot reduce the improvement. The recipient has room for all other original mass. Stop at the first zero. If even the smallest coefficient is positive, no tie is possible.

As an independent check, split the simplex at each qᵢ = pᵢ. Within each piece the distance is linear, so a feasible minimum occurs at a vertex. Alongside unit sum and the tie constraint, fix two coordinates to zero or their original mass and solve for the other two. Enumerating independent choices covers the vertices. If all coefficients vanish the original weights already tie.

The [calculation](fold_mass.py) uses exact fractions of the printed decimal RMS values in [the table](influence.txt). The [test](test_fold_mass.py) checks the vertices and synthetic controls. Run `python -B penalties/test_fold_mass.py`. The [retrospective plan](FoldMassPlan.md) gives no sampling probabilities. The bounds concern four fixed groups of previously inspected synthetic storms. They do not cover changes to individual storm weights within a fold, new training or perceived visibility.
