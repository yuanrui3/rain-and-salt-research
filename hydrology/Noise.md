# A fourth reading identifies the storm. A fifth can protect all three estimates.

For the [two-store model](Plan.md), adding any one distinct sampling time to the beginning, midpoint and end of the day identifies an arbitrary cubic input in the absence of error. When every reading can err by up to η with 0 < η < 1/2 mm/h, that fourth time cannot simultaneously minimize the worst-case errors of terminal soil, groundwater and cumulative release. **Adding both quarter times can.** The conflict comes from the different value of early and late water to each store.

This is a [separate analytical comparison](NoisePlan.md) for net inputs in [0,1] mm/h, exact starting states and a fixed schedule. Errors can take any signs. No integrated input measurement is supplied. All timing and weights below concern these particular equations, with no inference about fitted networks, actual rainfall sampling or engine performance.

## What each output needs

Let z be the elapsed fraction of a day and s = 1−z. By linearity, subtract the response from the known initial conditions. For a rate u the three remaining terminal outputs in mm are Lⱼ(u) = 24 times the integral from 0 to 1 of u(z) times the corresponding kernel below.

    Kₓ = exp(−s/2)
    Kɢ = (35/33) [exp(−s/35) − exp(−s/2)]
    Kq = 1 − Kₓ − Kɢ.

These follow by solving for a unit pulse of water with recharge and release constants 1/48 and 1/840 per hour. All kernels are nonnegative. Soil weights rise with elapsed time z. Groundwater weights fall because exp(−s/2)/2 exceeds exp(−s/35)/35 throughout the day. The release kernel increases with remaining time s at rate Kɢ/35.

Write Hⱼ = Lⱼ(1), in hours. Every estimator has worst-case absolute error at least η Hⱼ for each component, for 0 < η ≤ 1/2. Indeed, constant true rates 1/2 ± η can both produce all readings equal to 1/2. The two output values differ by 2η Hⱼ. A rule that integrates every cubic exactly with nonnegative weights summing to Hⱼ attains this lower bound by the triangle inequality.

## Why a single new time cannot suffice

Let g(z) = z(1−z)(2z−1). It is invisible to the original three readings, antisymmetric about noon and positive after noon. Pairing each time with its reflection gives

    Lₓ(g) > 0,   Lɢ(g) < 0,   Lq(g) < 0.

For a new time t, the unique exact cubic integration rule on the four nodes must assign weight Lⱼ(g)/g(t) to the new reading. At least one component therefore has a negative weight, whichever half of the day contains t.

Even a nonlinear estimator cannot avoid the consequence for each fixed t and sufficiently small positive η. For the affected output, interpolate the signs of **all four** of its integration weights by a polynomial v of degree at most three, assigning zero to any zero weight. Both true rates 1/2 ± ηv stay admissible for η ≤ 1/(2 max |v|) and produce identical readings of 1/2 with suitable errors. Their outputs are separated by twice η times the sum of absolute weights, strictly more than 2η Hⱼ. This argument makes no assumption about how a decoder uses those readings. The size of the admissible neighborhood may depend on the schedule.

## A construction attaining all three lower bounds

Use the added 18:00 reading for terminal soil and the 06:00 reading for groundwater and release, on a day beginning at midnight. Integrate each output's four Lagrange cardinal polynomials against its kernel. The exact weights are defined by those integrals. The table rounds hours to eight decimal places.

| Output | 00:00 | 06:00 | 12:00 | 18:00 | 24:00 |
|---|---:|---:|---:|---:|---:|
| Soil | 2.59876064 | 0 | 11.28721287 | 1.66887171 | 3.33168312 |
| Groundwater | 0.97179013 | 1.64255457 | 2.19862363 | 0 | 0.25021294 |
| Release | 0.01223130 | 0.02631714 | 0.01085594 | 0 | 0.00088601 |

The [rational calculation](check_noise.py) integrates each monomial in remaining time against the exponential expansion through degree 12. For a term sᵏ and exponential rate λ, the omitted magnitude is bounded by λ¹³/(13! (k+14)). Summing absolute allowances through each polynomial and kernel gives less than 4 × 10⁻¹² hours uncertainty per nonzero weight before rounding. Every retained weight is strictly positive. Summing the three rows yields a symmetric five-reading integration rule, exact on cubics because the kernels sum to one. This establishes simultaneous optimal component errors with the given five readings. It does not establish a unique design.

For example, if each sampled rate can be off by **0.01 mm/h**, the smallest attainable worst-case errors are **0.18886528 mm** for soil, **0.05063181 mm** for groundwater and **0.00050290 mm** for release. These are error limits under the stated input class. They are not empirical estimates of instrument noise. An independent calculation uses J(k) = k[1−exp(−24/k)]. The three kernel integrals in hours are J(48), (35/33)[J(840)−J(48)] and the remainder to 24.

## Different objectives give different times

For a separate task, recover the coefficient d in u = quadratic + d g using the four-node interpolant. Subtract the quadratic interpolating the original three values from the new reading and divide by g(t). If only the new reading is noisy, maximize |g(t)|. This gives |2t−1| = 1/√3.

When all four readings may err, write h = |2t−1|. The absolute amplification of a common error bound is the sum of absolute interpolation coefficients. The three quadratic cardinal values at t are (1−t)(1−2t), 4t(1−t) and t(2t−1). They sum to one and the single negative entry has magnitude h(1−h)/2. Including the new sample and dividing by |g(t)| gives

    [2+h(1−h)] × 4 / [h(1−h²)] = 4(2−h) / [h(1−h)].

Differentiating gives a derivative with sign −2+4h−h². The minimum is at h = 2−√2, with amplification 4(3+2√2). This criterion measures coefficient recovery, not any single terminal output.

## What happens if the total must match the three old sensors?

This additional check arose after the weight calculation. For noise-free cubics, Simpson's rule with weights (4,16,4) hours gives exactly the same total as the sum of the output estimates. For noisy readings the two totals can differ. Forcing the predicted sum to equal that particular three-reading estimate can prevent simultaneous optimality.

To see this, let the original three reports equal 1/2 + η and the two new reports equal 1/2. The true constant rate 1/2 is compatible. Relative to that truth, the required excess sum of 24η forces every component to its upper error limit η Hⱼ if all bounds are to hold. But the same reports are compatible with the true rate 1/2 − η g for 0 < η ≤ 1/2. Its terminal soil is lower by η Lₓ(g) > 0. The forced estimate now exceeds the soil error limit. This is a conflict with a particular noisy proxy for total input. It does not argue against physical conservation.

## A bound uniform over the fourth time

A simpler pair strengthens the four-reading obstruction after the initial calculation. Fix any 0 < η < 1/2 and let b = min(η,1/2−η). Define v = η+b g if the added time is before noon and v = η−b g otherwise. At all four sampled times |v| ≤ η. Everywhere on the day |v| ≤ η+b ≤ 1/2 since |g| ≤ 1. The rates 1/2 ± v therefore give identical reports of 1/2 at every sampled time and both belong to the allowed class.

For an early sample the resulting worst-case soil error is at least η Hₓ + b Lₓ(g). For a late sample the groundwater error is at least η Hɢ − b Lɢ(g). In either case some component must exceed its constant-input lower bound by at least b times the smaller of Lₓ(g) and −Lɢ(g), independently of the exact time. Repeating an original time cannot help. At η = 1/2 the obstruction disappears because predicting the constant-rate midpoint is already optimal given the allowed range.

## Consequence for a physics-informed operator

Adding two sensor channels to the affine branch in [the pilot](Structure.md) would leave six branch features including the intercept. The four quadratic training histories span just four feature directions. Their physics residuals cannot determine the dependence on the missing cubic coefficient. A single additional cubic history with a nonzero cubic coefficient would span a fifth direction. This exhausts the possible clean cubic inputs. One direction would still remain unspecified for noisy samples.

For five equally spaced readings the fourth difference

    u₀ − 4u₁ + 6u₂ − 4u₃ + u₄

vanishes for every cubic. Adding an arbitrary multiple of this difference to any coefficient in the time network leaves every clean cubic trajectory and its time derivatives unchanged. With bounded noise the difference can have magnitude 16η, attained by alternating signs. Training on more clean cubics alone cannot fix that sensitivity. The positive quadratures above prescribe stable terminal readouts directly. They do not determine the intermediate trajectory of an operator. A comparison using extra sensors would need to hold the input information fixed across methods and declare how the decoder extends to noisy observations.
