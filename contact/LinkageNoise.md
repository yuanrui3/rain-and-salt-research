# A one-level readout error can matter

[Plan](LinkageNoisePlan.md) · [All cases](linkage-noise.txt) · [Calculation](linkage_noise.py) · [Checks](test_linkage_noise.py)

We perturbed only the two eight-bit pre-stamp codes used to check each site. Predictions and scoring stayed fixed. With an error of at most one level in each reading, accepting every correctly matched pair requires allowing a difference of **two levels**. Opposite errors can also bring two wrong readings closer. The check can therefore admit an original gap of **four levels**.

On the one-centimetre grid this is enough for a wrong join to reverse the three-second comparison. The seven- and eight-second comparisons are still protected. Once diagonal moves are possible, one assignment can reverse all three. One such construction changes 26 scalar readings by one level. It uses the same altered codes at every evaluation.

| Error bound per reading | Required tolerance | Largest original gap that can pass | Joint reversal within 1 cm | Joint reversal including diagonals |
| --- | ---: | ---: | --- | --- |
| 0 | 0 | 0 | Excluded | Excluded |
| 1 | 2 | 4 | Excluded | Possible |
| 2 | 4 | 8 | Possible | Possible |

For a bound b, two clipped code intervals can approach to within max(0, original difference − 2b). The fixture has interior codes, so correctly linked readings can differ by the full 2b. With that tolerance, the worst-case feasible links are exactly those within 4b before perturbation. Because a permutation uses each row once per branch, the required changes on different links never compete for a reading. We verified the [earlier reversal thresholds](LinkageJointCode.md) against these link sets and reconstructed the altered readings for each positive case.

This is a bounded-error calculation. It does not estimate how often a wrong join passes or how real sensor errors are distributed.

[Does the same mismatch transfer across material phases?](LinkagePhase.md)
