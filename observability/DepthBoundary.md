# Two ways to reject the same depth sample

A visibility check can reject the correct points yet give a different reason for the rejection. In this [synthetic check](test_depth_boundary.py) the distinction matters because the [matched comparison](MatchedViews.md) requires both renderers to agree with the reason specified by an independent reference.

## A one-metre example

Let z be an anchor's projected axial depth and d the recorded sample depth, both stored as binary64 metres. The [reader](validate.py) uses the binary64 value e of 0.000001 m. For a correctly registered in-frame point on the same surface, it first tests whether d is less than the rounded result of z−e. If so, it returns `occluded`. Otherwise it tests whether the absolute value of the computed difference d−z exceeds e. If so, it returns `depth_mismatch`.

Set z=1 and d to the rounded result of 1−e, printed as 0.999999. The first strict test fails at equality. But the exact distance between the stored inputs exceeds e by about 2.88 × 10⁻¹⁷ m. The second test rejects the sample. An independent reference using the exact signed residual would call it occluded.

| Sample at z=1 m | Exact signed rule | Reader |
|---|---|---|
| Immediate predecessor of the rounded lower threshold | occluded | occluded |
| Rounded lower threshold | occluded | depth_mismatch |
| Immediate successor | visible | visible |

## Where this can happen

Assume ordinary correctly rounded binary64 arithmetic, 1 ≤ z ≤ 64 m, finite positive d, identical surface and positive support. Within a factor of two, subtraction of the two stored depths is exact by Sterbenz's lemma. Outside that range, the gap is far larger than e and rounding cannot make it acceptable.

Let b be the rounded value of z−e. Every stored d below b is strictly below the exact z−e, and every stored d above b is strictly above it. Otherwise a closer representable number would have been available. Thus only d=b can change the cause. It does so exactly when b is below the exact z−e. In that case the first test does not fire, and the second rejects the point as a depth mismatch. Rounding the boundary upward instead leaves the sample within tolerance. The upper threshold has no analogous separate cause test. Eligibility agrees with exact comparison throughout this domain.

For integer z from 1 through 64, the spacing h immediately below z also applies at z−e. The lower threshold rounds downward if the fractional part of e/h exceeds one half. There are no midpoint ties here. This picks out 1, 3–8 and 17–32 m, or **23 depths**. We checked both nominal thresholds and the immediately neighboring values for every integer depth. Out of 384 constructed samples, 23 changed reason relative to the exact signed rule. None changed eligibility. This count says nothing about the frequency of such inputs in a camera.

## What the comparison accepts

For the one-metre case, place the affected sample in one of four history and update combinations for each renderer. Keep the other three readings exact. A predeclared reference of `occluded` for the affected sample yields an invalid comparison. A reference of `depth_mismatch` yields matched inputs with a gap and no common complete site. Neither produces a measurement at that site. Changing only one renderer to the rejected reading also fails the comparison.

Preserve the original samples, comparison convention and the independently specified reference. Do not relabel a rejected result after seeing the outputs. The example checks how the original reader treats stored numbers. It does not justify a different physical tolerance.
