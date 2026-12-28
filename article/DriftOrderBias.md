# How large can the error from averaging codes be?

The nonlinear [filter comparison](DriftOrderFilter.md) uses a normalized three-dimensional target. Here we isolate a simpler question about **one transverse component before normalization**. There is no integer rounding. Even with exact arithmetic, averaging signed square-root coordinates can change the decoded component by up to **0.0428932** over the allowed input range ±1/8, rounded to seven decimal places. This is a sharp worst case for arbitrary nonnegative weights summing to one. It does not describe the observed maximum or require equal weights.

Write t for the signed encoded coordinate in [−1,1], f(t) = t |t| and m for the weighted mean of t. The two decoded scalar values are the mean of f(t) divided by 8 and f(m) divided by 8. With only nonnegative coordinates their difference is the variance of t divided by 8. With mixed signs the difference can be larger in magnitude.

## A sharp bound

Put a = √2 − 1, so a² + 2a = 1. To bound the mean of f(t) minus f(m) from above use a line L(t) = 2ct + c² with c = max(a, −m). This line dominates f everywhere.

* For t ≤ 0 the slack is (t + c)².
* For t ≥ 0 the slack is (1 − t)(t + a²) + (c − a)(2t + c + a).

Averaging the line gives L(m). When m ≤ −a its slack at m is zero. For −a ≤ m ≤ 0 the slack is at most a². For m ≥ 0 the slack is 2a² − (m − a)². Therefore the gap is at most 2a². Negating every input reverses its sign, so the absolute gap after division by 8 is at most **(3 − 2√2)/4**.

This bound is attained. Put weight 2 − √2 on t = 1 and the remaining weight on t = −a. The mean is a and both samples touch the line. The gap is exactly 2a² before scaling.

## A sign change with equal weights

Use four codes 1, −1/2, −1/2, −1/2. Their mean is −1/8. Decoding that mean gives −1/512, whereas decoding first gives an average of +1/128. Such inputs are valid transverse components of unit normals with y = 0 and positive z. Normalizing the average direction retains the positive x sign. This example is constructed and makes no visibility claim.

[Exact algebra and finite checks](test_drift_order_bias.py)
