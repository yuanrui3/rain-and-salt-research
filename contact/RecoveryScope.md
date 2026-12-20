# How accurate must a shader be to preserve a memory comparison?

The [exact material](ContinuationResults.md) preferred averaging two possible histories in every primary case. The [fitted network](TransferResults.md) preferred saving one history in the same cases. This note was written **after** those outcomes were known. It gives a sufficient condition and an example of a reversal. It does not identify which feature of the trained network caused its errors.

## An error budget for the decision

Keep the measurements, next event and target F fixed. Call the worst error of any predicted response P

    W(P) = sup over feasible t of ‖P − F(t)‖.

Let A and B be the predictions made by the one-history and two-history rules using the exact material. Suppose B wins by g = W(A) − W(B) > 0. When the material is replaced, let A′ and B′ be the predictions of the same two rules. The triangle inequality at each t, followed by taking the supremum in both directions, gives

    |W(P′) − W(P)| ≤ ‖P′ − P‖.

It follows that B′ still wins if ‖A′−A‖ + ‖B′−B‖ < g. To guarantee a win by more than a decision tolerance, subtract that tolerance from the right side. A failed inequality leaves the ordering open.

Only three signed response maps need error bounds. They are the map at the single selected history and those at the two extremes. If each is accurate within ε, the average of the two extreme maps also moves by at most ε. Thus **2ε < g** suffices. Here the unit is RMS error of a signed action response, after subtracting the two branches. If only per-branch bounds δ are available, 4δ < g suffices by another triangle inequality.

This argument does not require a monotone path. It does require that the decoder change leaves the feasible set, chosen histories and score fixed. A bound on average error over a training distribution does not supply the three required errors.

In the 13 primary [analytic comparisons](continuation.txt), the smallest g was about 1.427 × 10⁻⁸ RMS, at positions +3 through +6 cm. A uniform signed error of **at most 6.63 × 10⁻⁹ RMS** at each required history would therefore preserve every win by more than the 10⁻⁹ tolerance. We rounded this sufficient limit down. It describes robustness of these numerical comparisons. It has no calibrated relation to visibility.

## A common error can attain the threshold

Take a single signed response F(t) = t² for 0 ≤ t ≤ 1. Saving the middle history predicts 1/4. Averaging the endpoints predicts 1/2. The two worst errors are 3/4 and 1/2, so g = 1/4.

Suppose the fitted **signed response** is t² + b. This offset comes after branch subtraction. An equal offset on both branches before subtraction would cancel. For 0 ≤ b ≤ 1/4, the worst errors become 3/4 − b and 1/2 + b. At b = 1/8 they tie. At b = 3/20, the one-history prediction wins by 1/20. Both rules used exactly the same biased function. The factor two is therefore sharp without further assumptions. The scalar example can be rescaled into a smaller interval without changing the conclusion.

Run `python -B contact/test_recovery_scope.py` for [exact arithmetic checks](test_recovery_scope.py) of the tie, reversal and tolerance boundary.

## What is established in prior work?

* [Ettehad and Foucart, pp. 2–3](https://foucart.github.io/publi/OR_Uncertainty_v2.pdf#page=3) describe local optimal recovery with bounded observation error. For fixed observations, the centre of the smallest ball containing the possible outputs minimizes worst-case error. Our maps use this established principle. Identifying which histories determine that ball requires a separate argument.
* [Casini, Garulli and Vicino, Section II](https://www3.diism.unisi.it/~casini/pdf/TAC_2003.pdf#page=2) study worst-case identification when the estimate must belong to a chosen model class. Our [physical prediction constraints](Admissible.md) use the same distinction between the set to cover and the allowed predictions. We constrain the output to a drying path or to its measurement-compatible part.
* [Bonichon and colleagues, pp. 2–3](https://arxiv.org/pdf/1608.08892#page=3) study planar paths whose edges point into a common right-angle wedge. Their increasing-chord property helps explain why moving farther along a path can increase distance from an earlier point. Our [derivative test](Continuation.md) checks pairwise inner products directly in a 663-component response space. We do not infer a planar wedge or a coordinatewise order for the normals.

We claim no priority for optimal recovery, constrained centres, the triangle inequality or monotone path geometry. The narrower evidence here follows a known action through a time skip, bounds its signed response at fixed sites and checks the same memory choice after replacing the material. Its explanatory value depends on how large the original decision margin was.
