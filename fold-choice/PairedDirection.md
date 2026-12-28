# When did steadier ice coincide with less stable shading?

The [feature sweep](FeatureDraw.md) compared two weights on a training penalty across 16 draws of model features and four training partitions. Moving an update earlier or later changed the estimated effect of reversing wet and dry weather. We call that change drift. The higher weight reduced thickness drift in all 64 comparisons. What happened to roughness and normal drift depended on the fit and the precision used to store frost.

On the complete score, **10 of 64 comparisons** showed higher drift in both shading channels with both continuous and eight-bit frost. **Four** still did so after every single-pair omission from scoring. In the opposite direction, 20 comparisons showed lower drift in all four measurements and 11 retained that result after every omission.

## Which conclusions survive a change in precision?

Each cell counts combinations of one feature draw and one training partition. All use the same 164 synthetic storm pairs. In each combination we compare the higher penalty to the lower one. The rows and columns describe roughness and normal drift together. Mixed means the two moved in opposite directions. No full-score changes tied within 10⁻⁹.

| Eight-bit frost | Both rose with continuous frost | Both fell | Mixed | Total |
|---|---:|---:|---:|---:|
| Both rose | 10 | 18 | 4 | 32 |
| Both fell | 5 | 20 | 3 | 28 |
| Mixed | 1 | 3 | 0 | 4 |
| Total | 16 | 41 | 7 | 64 |

Of the 32 comparisons in which both shading drifts rose with eight-bit frost, 18 had **both fall** with continuous frost. In five other comparisons the change went the other way. All of these comparisons used the same predicted states at both precisions.

## Which conclusions survive changing the set of scored storms?

We used the existing [omission records](feature-omit.txt). Each omission removes a wet-first and dry-first pair together, keeping the fits fixed. A comparison qualifies only if the complete score and each of its 164 reduced scores agree on the direction for every required channel. A tie or reversal in any required channel disqualifies it.

| Required direction with lower thickness drift | Full score | Full score and every omission |
|---|---:|---:|
| Both shading drifts rose with eight-bit frost | 32 | 24 |
| Both rose with continuous frost | 16 | 8 |
| Both rose at both precisions | 10 | 4 |
| Both shading drifts fell with eight-bit frost | 28 | 20 |
| Both fell with continuous frost | 41 | 27 |
| Both fell at both precisions | 20 | 11 |

The four persistent increases came from four different draws. The eleven persistent decreases came from seven draws. No draw gave either joint direction across all four partitions, even on the full score. Among these four and eleven comparisons, increasing the penalty also reduced the full-score mean absolute error in the thickness contrast. Both learned fits still had larger error than the uncorrected solver in every comparison. We did not test the error ranking after omissions.

This [retrospective check](PairedDirectionPlan.md) uses the [full scores](feature-draw.txt) and their matching omission records. The counts give no probabilities for new storms, no test of refitting after removing a storm and no evidence about how visible any change would be. The original counterexample establishes that steadier ice can yield less stable shading. The same histories also support the opposite outcome.

Run `python -B paired_direction.py` in this directory to reproduce the [paired counts](paired-direction.txt). Run `python -B check_paired_direction.py` for an independent check using set intersections and integer arithmetic. The last five columns of the paired counts give the number of draws meeting each condition in zero, one, two, three or four partitions. The lower-error column always refers to the complete score.
