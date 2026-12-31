# How much rain history does a soil predictor need?

## A limitation before fitting

Consider a 24-hour forecast with time fraction z. Two net infiltration rates in millimetres per hour are

    u±(z) = 1/2 ± 2 z(1−z)(2z−1).

Both give 0.5 at the beginning, middle and end. Each contributes 12 mm in total. The positive sign concentrates more water late in the day. Fix the same initial state and let excess soil water X obey dX/dt = u − X/48, with t measured in hours. Recharge has less time to remove the late rain.

Any deterministic operator using only the three samples, even with the total as an extra input, gives one terminal estimate for these two forcings. Its larger absolute soil error is at least half the terminal separation. With the integrating factor for X this lower bound, in millimetres, is

    48 ∫₀¹ exp(−(1−z)/2) z(1−z)(2z−1) dz
    = 12 ∫₀¹ exp(−(1−z)/2) z²(1−z)² dz
    ≈ 0.312913446.

The equality follows by integrating the derivative of z²(1−z)² by parts. Both boundary terms vanish. The integral is positive. To check the numerical value, expand the exponential, start at 12/30 and multiply successive terms by −(n+2)/(2n(n+5)) for n starting at one. The alternating-series remainder after term 14 is below 3 × 10⁻¹⁸ mm before floating-point rounding. Independently, Jensen's inequality under density 30z²(1−z)² gives at least 0.4 exp(−1/4) mm.

This is a bound on a restricted observation scheme for a manufactured catchment. It does not estimate real prediction error. A model can conserve total water while allocating it incorrectly between soil, groundwater and discharge. An additional sample at a quarter day separates this pair. Whether it helps a fitted operator on different storms is an open question.

## Physics-informed models

[H1 protocol](Plan.md) specifies a residual-trained neural network for an individual forcing and a branch/trunk neural operator shared across forcing functions. In both, a fixed bank of nonlinear time features permits solving for output coefficients by linear least squares. We constrain initial conditions by construction and penalize the governing equations at intermediate times without using state labels. For the shared model the branch sees only three forcing samples. The individual fit sees the forcing at all collocation times. An exact solution based on the same three samples separates input limitations from neural approximation error.

The operator design draws on [Wang, Wang and Perdikaris](https://arxiv.org/abs/2103.10974). Soil physics has also been studied using [monotonicity-constrained networks for the Richardson–Richards equation](https://doi.org/10.1029/2020WR027642). Our two-store model has no spatial gradients or calibrated soil constitutive law. The contribution under investigation is the relationship between forcing observability, water conservation and prediction quality across a skipped interval.

**Status.** The [numerical comparison](Results.md) passed the ordinary screen and failed the prefix requirement. No learned model is deployed.
