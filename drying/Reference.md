# One reference scan enters every forecast error

In a conditional three-light example, treating 15 changes as independent understates the **variance of their mean by a factor of eight**. The effect comes from reusing the same noisy reference. It says nothing about the actual noise of any material sample. This derivation uses invented directions only.

## Isolating the highlight exponent

Take a normal view, fixed normal and the [published diagnostic lobe](Plan.md). Divide each signal by its known incidence cosine. In these normalized units the local derivatives for diffuse amplitude, specular amplitude and log exponent at amplitude 1/2 and exponent 16 are

    d = (1, 1, 1)
    a = (1/8, 1/4, 1/2)
    g = (ln 2) (−3/16, −1/4, −1/4).

These three specular factors can occur at positive elevation. For factor aᵢ choose the incidence cosine 2aᵢ^(1/8) − 1. Its half-angle cosine raised to power 16 is aᵢ. Dividing out incidence also scales noise, so any covariance assumption below applies **after** that division.

For q = (2,−3,1), q·d = q·a = 0 and q·g = (ln 2)/8. A small normalized signal perturbation y estimates the local log-exponent perturbation as 8 q·y / ln 2. With exactly three independent columns this is the unique linear contrast removing both amplitude effects and having unit response to the chosen parameter. A first-order sensitivity is not an exact inversion of a finite change.

If errors have covariance C the variance is 64 qᵀCq / (ln 2)². Independent equal variance σ² gives 896 σ² / (ln 2)². The reciprocal of the squared width derivative left after projecting out both amplitude columns gives the same multiplier, because det[d,a,g]² divided by the two-column Gram determinant is (ln 2)²/896. For the example C = diag(1,2,3) + 4ddᵀ the numerator instead becomes 1600. A uniform additive offset in these units cancels. A fixed direction-dependent error may survive the contrast and then cancel only when comparing identical geometry across times.

With extra rows and known positive definite C, first whiten the columns with a factor of C, then remove the span of the two whitened amplitudes from the whitened g. The inverse squared residual norm gives the variance under that linear model. The original geometry rank check still applies separately. Unknown tilts would introduce further nuisance columns. Three scalar rows cannot estimate all five quantities.

## One quiet error can affect every later time

Condition on sealed predictions. Let eᵢ be the signed level error at scan i for a fixed query. The error in its change since scan 15 is bᵢ = eᵢ − e₁₅. For independent equal-variance level errors with variance V,

    Cov(bᵢ,bⱼ) = V (1 + 𝟙[i=j]),     i,j = 16,…,30.

Each diagonal is 2V. Every off-diagonal is V. The variance of the mean is V + V/15 = 16V/15. Keeping only the diagonal would give 2V/15. The factor eight is a variance ratio, not a standard-error ratio. The same shortcut goes the other way for a difference between two later horizons. The reference cancels and the true variance is 2V, half of the diagonal-only value.

In general, subtracting the reference is a linear map D. Use D Cov(e) Dᵀ. The factor eight need not hold with different uncertainties, model errors correlated through time or an independently measured reference. A fixed additive bias can disappear in change errors while remaining in absolute levels. Keep scoring both. One drying sequence is still one sequence.

## Two checks of a scoring record

| Query | Predicted start → end | Observed start → end | Predicted change | Observed change | Change error |
| --- | --- | --- | --- | --- | --- |
| First | 11 → 9 | 8 → 12 | −2 | 4 | −6 |
| Second | 17 → 21 | 20 → 19 | 4 | −1 | 5 |

For the second query, substituting the first query's reference error gives −1 instead of 5. Adding two units to both reported changes leaves the error unchanged. Thus checking only the difference misses a failure detected by checking the signed changes individually. Keep every camera, light, channel, model and advancement convention attached to the correct reference. Horizons use elapsed time.

[Exact arithmetic](reference_hand.py) verified the two projection calculations, covariance multipliers and signed controls. No scans were opened. The earlier clay metadata rejection and the unopened cement holdout remain in force. This example does not clear any multi-exponent, angular, time, calibration or registration gate.

Run `python3 -B drying/reference_hand.py` from the repository root.
