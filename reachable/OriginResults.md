# One initial state can give the reversal, but only in a narrow range

In the [fixed design](Origin.md), all five ten-second replays gave negative drift in the continuous frost contrast and **+1 code after rounding**. The two histories began with exactly the same heat and rime. Only the order of the two weather events differed. The construction centres the ten-second solution on a rounding boundary. With this same initial heat, **four of the five reversals disappeared** under both finer controls.

## Why the order matters

Each eight-minute block has the same liquid retention factor ρ. Applying the dry event second gives its equilibrium weight 1−ρ and the wet equilibrium weight ρ(1−ρ). Swapping the events exchanges the weights. The resulting displacement about the midpoint is m = (1−ρ)²gε in each direction. A perturbation δ to the initial heat moves both entries by exactly ρ³δ. Event order changes their separation. Initial heat changes their midpoint.

## How far can the inputs move?

For the exact centre h★ and positive ε the two entries to C are h★ − m and h★ + m. Within [0.16, 0.17], the short-first reading rounds to one up to and including h★, then to zero. The long-first reading always rounds to one. Thus the initial perturbations that preserve all four readings satisfy

    −m < ρ³δ ≤ m
    0.16 ≤ h★ − m + ρ³δ  and  h★ + m + ρ³δ ≤ 0.17.

The lower limit is open because the dry-first reading would round up at equality. This also explains why a supremum for symmetric errors need not be attained. Replacing h★ with the rational midpoint introduces a common displacement e, bounded by 0.005 × 2⁻⁸⁰ mm. In the inequalities replace ρ³δ by e + ρ³δ. When the outer limits are inactive, the supremum changes by at most |e|/ρ³.

For each of the four readings write zᵢ = 255Fᵢ and kᵢ for the required integer. All zᵢ decrease with starting heat. Over |δ| ≤ r, let zᵢ⁺ be the value at −r and zᵢ⁻ the value at +r. A single shared shift τ preserves all codes for all those initial heats exactly when

    L(r) = maxᵢ(zᵢ⁺ − kᵢ − 1/2) < τ ≤ minᵢ(zᵢ⁻ − kᵢ + 1/2) = U(r).

For threshold uncertainty |τ| ≤ t this requires L(r) < −t and t ≤ U(r). With r = 0 and the nominal readings correct, the threshold supremum is min(−L(0), U(0)). The smoothstep derivative bound of 15/16 per mm, thickness slopes at most one in magnitude and rime fixed per schedule give a midpoint error below 255 × 0.85 × (15/16) × 0.005 × 2⁻⁸⁰ code units on this supremum.

## Checks and size of the effect

The eight-minute retention was 0.948343. We chose H₀ ≈ 0.234579393 mm ice equivalent to centre the two entries at 0.163416811 mm. Even at ε = 1/8 the warmer equilibrium E₀ + gε is negative. The largest m is below 0.000109 mm. Both entries therefore stay between 0.16 and 0.17 mm even with the midpoint error and a further displacement of 2m. All previous steps cool monotonically while liquid since even the final heat is positive. No rime survives this liquid phase. Rime drift over C was zero in every comparison.

For the ideal initial state and any positive ε up to 1/8, the two entries straddle h★. The [slope inequality](Near.md) makes continuous frost drift strictly negative. As ε falls towards zero, thickness and continuous frost drifts both approach zero while the integer drift stays +1. Both tolerance suprema approach zero too. The finite rational midpoint approximates this family at the five tested settings. It cannot keep straddling the threshold for arbitrarily small ε.

| ε (°C) | Entry gap (mm) | Thickness drift (mm) | Frost drift | Initial heat radius (mm) | Threshold radius (code) |
|---|---:|---:|---:|---:|---:|
| 1/8 | 2.169e-4 | -1.093e-5 | -1.569e-6 | 1.272e-4 | 5.838e-4 |
| 1/128 | 1.356e-5 | -6.832e-7 | -9.806e-8 | 7.947e-6 | 3.650e-5 |
| 1/2048 | 8.473e-7 | -4.270e-8 | -6.129e-9 | 4.967e-7 | 2.281e-6 |
| 1/32768 | 5.296e-8 | -2.669e-9 | -3.831e-10 | 3.104e-8 | 1.426e-7 |
| 1/524288 | 3.310e-9 | -1.668e-10 | -2.394e-11 | 1.940e-9 | 8.911e-9 |

All five cases tolerated one quarter of both radii simultaneously. Twice either radius alone broke the guarantee in every case. Reversing the sign of ε negated the drifts. At ε = 0, the exact contrasts and the vector code drift were zero. Both rational midpoint readings on the first schedule rounded down, whereas the ideal threshold rounds both up. The vector run here gave the same codes as the midpoint. At a tie, the individual floating-point readings are less informative than whether the two branches agree.

With two-second or continuous replay before C, the four smaller ε values gave four ones and zero code drift. At ε = 1/8 both controls retained the original code pattern. Every control retained the negative continuous sign. Finer replay changes how much of the starting heat remains at C. Its effect on the midpoint can exceed the separation created by the event order. This is a sensitivity of a constructed example. It gives no frequency estimate, physical calibration or evidence of a visible rendering error.

## Reproduce

Run `python -B reachable/test_threshold_band.py` and `python -B reachable/origin.py` from the repository root. Compare the latter with [the full report](origin.txt). Seconds equal to zero denotes continuous integration of the three preceding events only. Each four-digit string gives wet-first then dry-first for the short-first schedule, then the same order for the long-first schedule. The [implementation](origin.py) checks the closed form against direct rational stepping at both finite steps, vector replay to absolute tolerance 10⁻¹², and code equality away from the tie. Continuous replay uses a floating-point exponential, with the final two steps evaluated on the resulting binary values. The printed heat radius is for the ideal midpoint, with the approximation error bounded above.

Run `python -B reachable/rescore_origin.py` for a [separate 70-digit decimal reconstruction](rescore_origin.py). It solves directly for the initial heat at each rounding boundary. It checks the 15 scored cases, 60 codes, ten radii and all 25 numerical table entries after the ε labels.
