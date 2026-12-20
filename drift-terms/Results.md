# Weaker cancellation changed the direction of the result

**The higher penalty reduced one component of frost drift. It also weakened the cancellation between components.** In the original 164 synthetic storm pairs, ignoring that cancellation would predict a decrease in mean squared drift before coverage. Including it gives the small increase we actually observed.

![Changes in the two squared terms and their cross term add to an increase of 8.58 billionths. Omitting pair 30 from scoring gives a decrease of 17.49 billionths.](allocation.svg)

[Design fixed before the decomposition](https://github.com/yuanrui3/rain-and-salt-research/blob/6f82e8125d3f9dd86394fae8e7ffb061b4b376ea/drift-terms/Plan.md) · [All scores and decisions](results.txt) · [Earlier material results](../penalties/Path.md)

## What can change when the game skips time?

Take two histories with the same wet and dry weather in opposite orders. Change when the solver makes an intermediate update. For each history, record the shift in thickness and rime between those schedules. A shift common to the two histories cancels when we subtract their physical states. It can still change the contrast in frost because the frost calculation can have different slopes at the two states.

We broke each signed change in frost contrast into two quantities.

- **C** measures the difference between the two physical shifts, weighted by the average sensitivity of frost to state.
- **S** measures the average physical shift, weighted by the difference between the two sensitivities.

The total drift is C + S. Squaring gives C² + S² + 2CS. A negative mean cross term means the two contributions partly cancel. We used the average gradient along each history's straight path between the early and late predictions. This is a calculation on existing predictions. It does not require that the simulator actually followed the straight path.

## The cross term matters

Before applying coverage, the mean cross term was −112.78 with the lower weight and −94.95 with the higher one, in units of 10⁻⁹. Both are negative. The change is positive because the cancellation became weaker. The two squares alone give a change of −9.25. Adding the cross term gives +8.58. The [earlier 0.82% increase](../penalties/Path.md) is for the square root of the mean square.

All entries below are changes in means, higher penalty minus lower, in the same units of 10⁻⁹. The two fits have identical observations, folds and physical update times. Each row uses its own pair count as the denominator.

| Coverage | Pairs | C² | S² | 2CS | Total |
|---|---|---:|---:|---:|---:|
| Open | All 164 | −16.19 | +6.94 | +17.82 | +8.58 |
| Open | Omit 30 | −17.25 | −9.00 | +8.76 | −17.49 |
| Open | Only 30 | +155.99 | +2,605.91 | +1,496.03 | +4,257.93 |
| Reference | All 164 | −15.20 | +34.35 | +14.17 | +33.33 |
| Reference | Omit 30 | −16.03 | +1.12 | +2.91 | −12.00 |
| Reference | Only 30 | +119.63 | +5,451.76 | +1,850.35 | +7,421.74 |

With reference coverage the two squares already imply an increase. The coverage weights stay fixed across schedules, but they can differ across histories. Their effect enters the sensitivities. Under both coverage settings, the terms involving S are needed for the all-pair increase because C² alone falls. Averaging the two possible orders of changing the state coordinates gave the same decisions as the straight paths.

The [previously identified pair 30](../penalties/Concentration.md) changes the interpretation. In that pair alone C² also rose. Removing it from scoring reversed the overall increase under both coverage settings. We kept it in the primary result. The omission leaves all fits unchanged.

These are retrospective identities on previously inspected synthetic predictions. They cannot identify the effect of intervening on just one component. They concern continuous frost before byte conversion and do not establish a benefit for the higher penalty or a difference a player could see.

[When is this decomposition unique?](Identification.md) The total drift is fixed. The minimum conditions on a symmetric discrete gradient determine both terms for a single pair exactly when its two physical shifts are collinear. Agreement between our two sensitivity rules is a narrower check.

[A bound over all coordinatewise monotone paths](../path-bounds/Results.md) shows that the decrease in the sum of squares before coverage and the weaker cancellation both survive this wider class of rules.

## Verification

Run the following from the repository root.

```sh
python -B drift-terms/test_terms.py
python -B drift-terms/integral.py
python -B drift-terms/measure.py
python -B drift-terms/audit.py
python -B drift-terms/figure.py
```

The [scorer](measure.py) reproduces the fixed [cross-fit](../penalties/study.py). It checks the earlier RMS scores to 10⁻¹⁰ and the mean-square identities to 10⁻¹⁴. It retains every pair, including clear surfaces. The [independent integral](integral.py) uses polynomial antiderivatives and exchanges the sensitivities between histories to recover both terms. Direct subtraction, both swaps and both gradient calculations agree within 10⁻¹². The [table audit](audit.py) verifies 36 rows and 12 decisions, including reconstructing each full mean from the two disjoint subsets.
