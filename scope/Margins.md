# Can eight correct error summaries still miss the interaction?

Yes. Suppose we save the RMS error in each of four images and the RMS error of each of the four comparisons that change one factor. Even these eight numbers can miss the entire range of possible errors in a difference of differences. The missing information is how the signed errors in the two comparisons align across channels.

## A small example

The four rows below are ordered by update schedule (one, four) and within each schedule by weather order (AB, BA). Entries within a row are signed prediction errors in two equally weighted channels. The two channels could also represent two registered locations under one light. We can add all errors to a reference intensity of 0.5 without leaving [0,1].

| Image | Example A | Example B |
|---|---|---|
| One AB | (+0.1, −0.1) | (+0.1, −0.1) |
| One BA | (−0.1, −0.1) | (+0.1, +0.1) |
| Four AB | (+0.1, +0.1) | (+0.1, +0.1) |
| Four BA | (−0.1, +0.1) | (+0.1, −0.1) |

Every image has RMS error 0.1. Every comparison that changes only schedule or only order has mean squared error 0.02. In A the two weather comparisons make the same signed error. In B the errors point in opposite directions. Subtracting one weather comparison from the other gives zero RMS error in A and √0.08 in B.

For an audit of a renderer, compute the difference of signed residuals **before** taking norms. If retaining the four error maps is too expensive, accumulate the squared interaction per registered channel during evaluation. Another option, given the two weather comparison mean squares, is to save their mean signed product. Subtract twice that product from the sum of the two mean squares. The identity requires exactly matched channels and weights.

**Prefer the direct calculation in floating point.** For one channel, suppose the two weather errors are 1/4 and 1/4 + 2⁻²⁹. Both are exactly representable in binary64. Squaring their difference gives 2⁻⁵⁸. Evaluating the sum of their squares minus twice their product with ordinary binary64 operations gives zero. The identity is exact over the reals, but its last subtraction can erase a small interaction. This example says nothing about whether the published measurement errors are perceptible.

Use one accumulator per unit that will enter the uncertainty analysis, such as a storm. Save the sum of weights and the support identifier too. This recovers a squared error only. Keep the signed contrasts for direction, the coverage record for exclusions and the original channels if spatial localization matters. Two arrays with the same RMS can disagree everywhere about the sign.

## What can be recovered from three averages?

Use mean squares throughout. Let Q be the average of the four image errors, H the average of the two weather comparison errors and S the average of the two schedule comparison errors. For a comparison subtract the corresponding reference contrast as well, even if the references vary across schedules. Let D be the mean square of the error in the raw difference of differences. Then

**max(0, 4H + 4S − 16Q) ≤ D ≤ 4 min(H, S).**

An empty interval or a negative input signals incompatible exact summaries. Check rounding and support before attributing a discrepancy to the solver. The formula applies to means of squares over the same channels. Averaging RMS values first changes the problem.

**Derivation.** Write the four error fields as b + xh + ys + xyi, with x coding weather order and y coding schedule, each ±1. Denote the mean squares of b, h, s and i by B, U, V and I. The [balanced contrast decomposition](README.md) gives

* Q = B + U + V + I,
* H = 4(U + I),
* S = 4(V + I),
* D = 16I.

Nonnegative U and V give the upper bound. Nonnegative B and I give the lower bound. Conversely, choose any D inside the interval. Set I = D/16, U = H/4 − I, V = S/4 − I and B = Q − U − V − I. Choose fields with those mean squares. This realizes the requested averages. One scalar per field suffices if only the three averages are fixed.

With four equally weighted channels, put each field on a different coordinate with value twice the square root of its assigned mean square. The fields are orthogonal, so every individual image has mean square Q, every weather comparison has H and every schedule comparison has S, for every admissible D. This proves sharpness even with all eight summaries fixed **when they are balanced within each type**. Unequal individual summaries, additional correlations and constraints imposed by physical models can narrow the range. The example above attains both extrema with two channels.

## Relation to existing work

The coefficients use the usual two-level factorial contrasts. [Dasgupta, Pillai and Rubin, p. 6](https://arxiv.org/pdf/1211.2481#page=6) divide a signed sum by two for a two-factor effect. Our raw difference is twice that effect with corresponding sign choices. Our coefficient i is one quarter of the raw difference. [Shalit, Johansson and Sontag, definitions 4–6](https://proceedings.mlr.press/v70/shalit17a/shalit17a.pdf#page=4) distinguish error in a predicted difference from losses on outcomes. Here all four simulated branches are observed. We make no inference about unobserved treatments.

The observation operator has separate precedents. [Sun et al., DyBluRF, equations 4–5](https://openaccess.thecvf.com/content/CVPR2024/papers/Sun_DyBluRF_Dynamic_Neural_Radiance_Fields_from_Blurry_Monocular_Video_CVPR_2024_paper.pdf#page=3) approximate an exposure integral by combining sharp images at several times to model motion blur. In our exposure check the camera and geometry stay fixed. Frost changes the response during the exposure. Each of the four branches requires the same temporal weights for a matched comparison.

The [exposure study](../acquisition/WindowResults.md) illustrates why image scores and interactions need separate reporting. The equal-error examples on this page use invented residuals. They do not count as additional exposures. Run `python -B scope/test_margins.py` for [exact checks and constructive witnesses](test_margins.py). These checks include 6,561 exact two-channel error patterns, 1,695 balanced constructions and a rational reference for the rounding example.
