# What has to survive a stop at noon?

A forecast that works for two times when read from the beginning can fail after saving a physical state and resuming from it. In the [two-store model](Plan.md), **seven fixed rate readings suffice for a restart at the halfway point**. Six suffice for a single global cubic when the predictor can retain earlier readings and access them again. The extra reading becomes necessary under either of two distinct restrictions.

| Allowed inputs and decoder | Minimum total readings |
|---|---:|
| One cubic for the full day, arbitrary decoder with prefix restriction | [6](Clock.md) |
| One cubic, physical propagation plus a new-input response after the stop | 7 |
| Continuous input, a separate cubic on either half, arbitrary decoder with prefix restriction | 7 |

These are [analytical results](RestartPlan.md). As in the [sampling analysis](Noise.md), fix readings at hours 0, 12 and 24. An issued forecast supplies the rate samples. The noon estimate uses only times through noon. Net input is in [0,1] mm/h. Each reading can err by at most η, with 0 < η < 1/2 mm/h, and only one report is supplied at noon. The target is to attain every component's smallest possible worst-case absolute error at both times. Starting stocks are known exactly. No measured total, boundary-state correction or forecast update is available.

## A consequence of attaining the error limits

Write Lₜ for the vector of responses to forcing alone through time t. In each component j, let Hₜⱼ be the response to a constant unit rate. The constant-input lower bound is η Hₜⱼ. Consider any allowable reported history f whose values throughout the day are between η and 1−η. Two possible true inputs are f+η and f−η, both compatible with these reports. Their component values differ by exactly twice the lower bound. To meet the bound, the estimate on these reports must be the exact response to f, the midpoint. If a component is allowed excess error εₜⱼ above its bound, the estimate must be within εₜⱼ of the midpoint.

This argument forces local exactness around the constant history for **any** decoder meeting the bounds. It does not assume linearity, or that the observations are actually free of error on other histories.

## Why the three afternoon readings matter

The [morning lower bound](Clock.md) already requires two interior morning readings in addition to start and noon. Suppose there is at most one interior afternoon reading. In coordinates z = (t−12)/12 let its location be a in (0,1), choosing a = 1/2 if the reading is absent. On the afternoon use

    p(z) = z(1−z)(z−a).

This polynomial is zero at every afternoon sample, including both endpoints. Yet its afternoon response cannot vanish in both soil and groundwater. For soil the kernel-weighted mean of z with base weight z(1−z) is above 1/2. For groundwater it is below 1/2. A zero response would require a to equal the corresponding mean. The strict inequalities follow by pairing z with 1−z as in the morning argument.

**Separate cubics.** Extend p by zero on the morning. This gives a continuous piecewise cubic. The histories 1/2 ± δp for sufficiently small δ > 0 have identical readings everywhere and different end states. Both lie in the interior range above. Exactness on both is impossible, even if the predictor remembers the entire packet. For the six times in the earlier construction, take a = 1/2. The two distinct inputs then agree at all six times without any measurement error.

**One global cubic with a physical restart.** Instead extend p as the same polynomial through the morning, where z is negative. The two histories now differ in their morning readings. Let the restart rule be

    predicted day end = E times predicted noon state + F(afternoon readings).

E is the exact homogeneous twelve-hour physical transition. F may be nonlinear but is the same function for both histories. The first estimate is forced to be exact near the constant input. Subtracting its exact propagation from the required end estimate leaves the true afternoon response. That response differs for the two histories while the afternoon readings coincide, a contradiction. This lower bound concerns the displayed additive rule. It does not cover arbitrary state-dependent decoders, hidden state or memory of earlier weather.

## One construction for both cases

Sample at hours **0, 4, 8, 12, 16, 20 and 24**. Use the [positive half-day weights](Clock.md) on each half with relative times 0, 4, 8 and 12. Keep only soil excess, groundwater and cumulative release at the stop, together with access to the shared boundary reading as the first input of the next interval.

For r = exp(−12/48), s = exp(−12/840) and b = 35(s−r)/33, the columns of E in the three-state order above are

    (r,b,1−r−b),   (0,s,1−s),   (0,0,1).

Each entry is nonnegative and each column sums to one. Advance over each half by applying E to the entering state and adding that half's weighted rate readings. This is exact for noiseless cubic pieces by integration of the four cardinal polynomials. All final observation weights are nonnegative, including the sum of the two contributions from the shared noon reading. Their row sums are exactly the unit-rate responses. An error of at most η in each reading therefore gives errors no greater than the componentwise lower bounds. A common bias attains them. The construction is a three-state physical update, with no learned coefficients.

## A quantitative cost of using the six-time schedule after restart

For a single global cubic use g(z) = z(1−z)(2z−1) and the two central histories 1/2 ± 0.08g on −1 ≤ z ≤ 1. Since |g| ≤ 6, both stay inside [0.01,0.99] for η = 0.01. They agree at hours 12, 18 and 24. Their true afternoon contributions to final soil differ by twice

    D = 12 × 0.08 × integral from 0 to 1 of exp(−(1−z)/4) g(z) dz.

Let ε₁₂ and ε₂₄ denote the worst-case soil errors above their respective constant-rate lower bounds. The soil row of E depends only on noon soil with multiplier r. The restart contribution F is identical on this pair. Subtract the two restart equations and apply the midpoint inequalities to obtain

    ε₂₄ + r ε₁₂ ≥ D > 0.0035339 mm.

At least one of the excesses is greater than 0.0019866 mm. [Rational checks](check_restart.py) enclose the signed integral independently by integration by parts and verify positivity of the half-day coefficients. The gap is small. It establishes a restriction on exact worst-case optimality, without showing a visible difference, a performance benefit or a gain from a learned forecast.
