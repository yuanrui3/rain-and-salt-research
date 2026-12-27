# Why the error model changes the action bound

The [three ambiguous cases](AnchorAction.md) admit a shared transcript if each reading can move independently by one code. With one unknown constant offset per world, **none of the three cases remains ambiguous**. If each world's offset can change by one step between readings, both analytic cases remain possible and the neural case separates.

We read calibration levels 0 through 16 in ascending order and the target last. For each reading let g be the second world's true code minus the first's. A common observation requires the first error minus the second error to equal g. A constant pair of offsets works exactly when g is constant and in [−2, 2]. In the neural case, calibration levels 0 and 2 already give unequal gaps. In both analytic cases levels 0 and 1 suffice. No single reading separates the cases.

| Material and phase | One-step changes allowed | Unrestricted changes | Shared transcripts out of 3¹⁸ per world |
|---|---|---|---:|
| Neural 251 | Infeasible | 6 changes, 8 steps | 432 |
| Analytic 142 | 6 changes, 6 steps | 6 changes, 6 steps | 288 |
| Analytic 251 | 5 changes, 6 steps | 5 changes, 6 steps | 768 |

A change counts a transition where either error changes. Among paths minimizing that count we minimize absolute steps summed over both errors. At neural phase 251 the final calibration gap is +1 and the target gap is −2. A jump of three exceeds the maximum combined movement of two under the one-step restriction.

## Independent uniform errors give a different prediction question

Under equal prior probabilities and independent uniform errors in {−1, 0, 1}, each length-n transcript in either world's support has probability 3⁻ⁿ in that world. Exactly 3−|g| readings are common at a step. Multiplying over steps gives the shared count H. Outside the overlap classification is exact. Inside it the posterior probabilities are equal. The optimal classification error is H/(2 × 3ⁿ). Multiplying this error by the distance between action effects gives optimal expected absolute or Euclidean prediction loss, by the triangle inequality with equality at the midpoint.

The target alone gave classification error 1/6 in each case. After all calibrations the errors fell to 8/14,348,907, 16/43,046,721 and 128/129,140,163 in table order. A possible worst-case error can coexist with a small average under this specific probability model. Neither the prior nor the noise law was measured.

See the [protocol](AnchorBiasPlan.md), [path minimization](anchor_bias.py), [exhaustive check](test_anchor_bias.py) and [transcripts and action losses](anchor-bias.txt).
