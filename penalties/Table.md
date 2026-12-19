# Can a fitted table reproduce a change that the base material erases?

## Prior evidence and boundary

The [code test](Conditional.md) found a smaller signed drift error for the neural material than for two simple controls. The [earlier table study](../lookup/README.md) favored a fitted lookup on different tasks. Both results are known. This is a prospective extension of the code test on the same synthetic grid. No new storm observations, evaluation groups, images or tuning. Do not use the aggregate weather comparisons to select a method.

## Design

Use [the identical codes, phase, sites, masks, counts and normal convention](Codes.md). Add the fixed [24-knot lookup](../lookup/Plan.md) to the base, neural and internal-state-frozen methods. Rebuild the table from its original synthetic calibration design only using `trial.fit(*trial.training())`. Do not change its projection, regularization, resolution or inputs. Retain the analytic material as the target. Score all shifts and absolute one-code shifts separately. Keep all errors including zero and failures.

Report pooled RMS and maximum patch RMS for the table's own drift and signed drift error against the analytic response, separately for roughness and normals. Use the same two groupings and one-code control as in [codes.py](codes.py). Compare the scalar interpolated correction at every site and code with the dense training basis times its fitted coefficients. Independently apply gating, clipping, normal formation and normalization. Check predictions and previously reported summary values to 1e−10 absolute tolerance. Withhold a ranking if checks fail.

## Two evaluation questions

For a method with signed drift Z and a supplied-input analytic target with drift T, define S as mean squared length of Z, and E as mean squared length of Z−T, over cases and sites. At a given site a normal uses three components together. Do not pool normals with roughness or combine the two case sets.

* **Material fidelity:** rank by E. A claim that the neural material beats the table across both case sets and channels requires smaller E in all four comparisons. A tie or reversal in any one rules out that blanket claim. Report the direction in every comparison. A small value of S alone earns no credit for fidelity.
* **Sensitivity to the scoring rule:** for each candidate consider the score (1−λ) S + λ E on 0 ≤ λ ≤ 1. Find the lowest score among the four candidates at every weight. Report the intervals of optimality and any ties at their endpoints. The analytic target is excluded from the candidates. Use full precision internally. Treat absolute differences up to 1e−14 in squared score as ties at a tested weight. Keep coincident lines. Verify by checking every pairwise intersection and every open interval midpoint, and separately by intersecting linear half-intervals for each candidate. If rounding obscures a boundary, print more digits. No fitting to this weight or recommendation of a particular value.

The weight interpolates two objectives. It is not a forecast probability. S measures sensitivity at the output of an isolated material under supplied changes in input level. It is not the error of a physical replay. The synthetic target has a structure that motivated the table design, and each branch shares a code over the entire patch. No conclusion about real frost, new surface families, execution speed, perceptibility or a complete world model follows.
