# How much can a composition check say about a history contrast?

[Deep-OSG, equation 14](https://arxiv.org/pdf/2302.03358#page=8) compares a direct model prediction with two successive updates in both time-step orders. Consider the squared Euclidean version at two starting states. What does a small loss imply about preservation of the difference between the states?

With equal weights, the RMS change in the contrast is at most **four times** the RMS discrepancy from the direct predictions. The factor is sharp for unrestricted outputs. A small contrast change alone gives no bound in the other direction.

## Derivation for unequal weights

At one registered site let the four outputs be wet early, dry early, wet late and dry late. From each subtract its own history’s direct prediction, held fixed across schedules. Call these residual vectors eᵢ. With signs s = (−1, +1, +1, −1), the change in the wet-minus-dry contrast is Δ = Σ sᵢeᵢ. The direct predictions cancel even if they are inaccurate.

For positive weights wᵢ summing to one, define L = Σ wᵢ‖eᵢ‖². Weighted Cauchy–Schwarz gives

    ‖Δ‖² ≤ (Σ 1/wᵢ) L.

Indeed, write each summand as (sᵢ/√wᵢ)(√wᵢ eᵢ). Equality holds for eᵢ = sᵢv/wᵢ with any common vector v. With equal weights the reciprocal sum is 16. The scalar pattern (−1, 1, 1, −1) has L = 1 and Δ = 4. The pattern (−1, −1, 1, 1) has the same loss and Δ = 0. Multiplying the latter by any constant preserves zero contrast drift.

If histories are weighted equally and the early schedule has weight p within each history, the RMS factor is 2/√(p(1−p)). At p = 0.8 this is 5. If one cell has zero weight, varying that output alone changes Δ without changing L. A score that drops sites can therefore lose the guarantee altogether.

With fixed weights the same inequality holds after averaging both squares over the same sites and storms. For varying positive weights, use the largest reciprocal sum across those units. A residual confined to a unit attaining that maximum shows why an average reciprocal sum need not suffice.

## Scope

This is a weighted form of the [balanced error decomposition](Margins.md), using only the endpoint mean square. It applies to matched evaluations in the same output coordinates. A state loss alone gives no such factor for the material after quantization. A [threshold calculation](Quantized.md) gives a bound for a fixed decoder and specified direct inputs. A direct prediction serves as an algebraic anchor here. The [pond experiment](../article/ShortPaper.md) instead measures accuracy against a separate numerical replay and fits a terminal correction. The bound is elementary and makes no claim about the training distribution of another model.

Run `python scope/test_composition.py` for exact rational checks on invented residuals.
