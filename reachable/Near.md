# A vanishing physical drift can leave one code of drift with the opposite sign

For the [reflected steps](Reflection.md), exact conservation of the thickness and rime contrasts implies exact conservation of the frost contrast. **Near conservation is different.** At fixed rates, continuous frost drift is bounded by a weighted sum of the two physical drifts. After rounding to eight bits, the drift can remain one code and have the opposite sign as both physical drifts approach zero.

This is an analytic construction for the uncorrected discrete cell. It uses two chosen starting heats, without asserting they arose by reversing two storms. No training examples were selected. The result concerns the frost value before masking and does not imply visible flicker.

A [follow-up design](Origin.md) asks whether a common initial state and reversed weather events can produce the same effect, and how small a change in initial heat or rounding threshold could remove it. The [results](OriginResults.md) include the two finer replay controls.

## A bound before rounding

Use the [same assumptions and intervals](Reflection.md). Keep x < y, b > 0 and u = kx < 1. Put v = min(ky,1) and w = v + u(1−v). All times are in hours. Write Δ for the difference between the two histories at schedule (x,y) minus that difference at schedule (y,x). Let P denote thickness, R rime and F = 0.85 R s(P) frost. The function s is the cubic smoothstep applied to P/1.6, clipped at both ends. Its Lipschitz constant in mm is L = 15/16.

    |ΔF| ≤ 0.85 L max(1, J, M) |ΔP| + [2.55 / (1−u)] |ΔR|

    J = d [v + (1+bx)w] / (bx)
    M = d [v(1+by) + u(1+bx)] / [b(y−x)]

The constants need not be sharp. They are finite for the specified cell and step lengths. We compare two histories under the same forcing, so these constants are common.

* If one history keeps the same thickness and rime under both schedules, its contribution to drift vanishes. The bound follows from the Lipschitz property and 0 ≤ R,s ≤ 1 on the other history. This includes the case where both histories stay unchanged in these coordinates.
* In the first cooling interval, the two schedules have rime dv and dw. The absolute slopes of thickness against starting heat are 1/(1+bx) and 1. If both histories lie here, divide the sum of the rime-weighted slopes by the difference of the thickness slopes to get J. This uses the triangle inequality across schedules after bounding each within-schedule frost contrast.
* In the second interval the rime values are dv and du, with slopes 1/(1+bx) and 1/(1+by) in magnitude. The same argument gives M.
* If the histories are in different cooling intervals, |ΔR| = dv(1−u). Since frost is nonnegative, the shift within one history is bounded by the larger of its two frost ceilings. Adding the two bounds gives 0.85 d(w+v) ≤ 2.55 dv. This proves the last case, including zero deposition.

These cases exhaust the possibilities because freezing or melting outside the two intervals leaves the terminal thickness and rime invariant under step reversal. The bound does not assert a uniform constant as the step lengths or rate parameters approach excluded limits.

## A fixed threshold inside just one schedule

Use the [same cold forcing](Plan.md#fixed-histories) for 8 + 24 minutes or 24 + 8 minutes. Thus c = 5243/8500, b = 1157 × 144/418600, d = 4/5 and k = 23/100. Both histories start liquid with zero rime. For starting heat h between 0.16 and 0.17 mm ice equivalent, both schedules are in the first cooling interval. Their thicknesses and rime values are

    P₁ = cy − (h−cx)/(1+bx)       R₁ = dv
    P₂ = c(x+y) − h              R₂ = dw.

Both frost values strictly decrease with h. Multiplying by 255, the first falls from about 0.519 to 0.465 while the second falls from 0.646 to 0.575. Only the first crosses the half-code threshold. The [rational check](nearby.py) verifies the strict inequalities before formatting.

![Only the short-first schedule crosses the rounding boundary. Lines for equal codes are offset slightly so both remain visible.](threshold.svg)

The two lines at code 1 are offset vertically for clarity.

Bisect this interval, retaining a left heat with first reading at least half a code and a right heat strictly below. Assign exact halves upward. In every bracket, rounding gives **(1, 0)** at the first schedule and **(1, 1)** at the second. Thus Δcode = +1. Meanwhile ΔR = 0 and ΔP equals the signed difference of the heats times bx/(1+bx). The continuous bound forces ΔF toward zero.

The sign is also determined. Throughout the bracket 0.15 < P₂ < P₁ < 0.20. The ratio s′(P₁)/s′(P₂) is smaller than P₁/P₂ and hence below 4/3. But (1+bx)w/v exceeds 4/3. Consequently the second frost value falls faster than the first. For left minus right, ΔF is strictly negative. Reversing the history labels reverses both signs. At exactly equal inputs the two contrasts are zero on both schedules.

| Bisections | Heat gap (mm) | ΔP (mm) | ΔF | Δcode |
|---:|---:|---:|---:|---:|
| 0 | 1.00000e-02 | -5.03940e-04 | -7.15805e-05 | +1 |
| 4 | 6.25000e-04 | -3.14962e-05 | -4.52024e-06 | +1 |
| 12 | 2.44141e-06 | -1.23032e-07 | -1.76596e-08 | +1 |
| 20 | 9.53674e-09 | -4.80595e-10 | -6.89828e-11 | +1 |
| 40 | 9.09495e-15 | -4.58331e-16 | -6.57871e-17 | +1 |
| 80 | 8.27181e-27 | -4.16849e-28 | -5.98330e-29 | +1 |
| 160 | 6.84228e-51 | -3.44810e-52 | -4.94927e-53 | +1 |

The last rows concern rational arithmetic. Fixed precision eventually collapses the two starting heats. The released floating-point solver independently checks rates, states and codes through 20 bisections. It supplies no evidence of arbitrarily fine numerical resolution. A nearby pair at 0.160 and 0.161 crosses no threshold and has zero drift after rounding.

## Reproduction

Run `python -B reachable/test_nearby.py` from the repository root. The [checks](test_nearby.py) compare 63,180 rational pairs with the bound, include saturated longer steps, reject saturation of the shorter step, check all half-code ties and reproduce the displayed rows. The bisections provide examples of the proof and give no estimate of how often typical observations straddle a threshold.
