# How much does a cold-night guarantee depend on the weather?

The [local decoder](PatchLocal.md) with five auxiliary bits kept the frost-code error within one level on the 184-minute continuation. That result extends between sampled minutes for this event. On the same initial grid families, **six bits suffice without a forecast** for a one-level guarantee under the continuous cell law. Five bits cannot give that unrestricted guarantee for this decoder.

| Initial values and index | Observed cold night | Bound for that night | Cooling at most 2 mm/h | Unrestricted bound |
|---|---:|---:|---:|---:|
| Admitted grid, conditioned | 5 | 5 | 6 | 6 |
| Original starts, conditioned | 5 | 5 | 5 | 5 |
| Admitted grid, unconditional | 7 | 7 | 7 | 7 |
| Original starts, unconditional | 7 | 7 | 7 | 7 |

Entries give the first width meeting the one-level criterion. Bound columns are sufficient widths. The speed-limited column assumes relaxation at least 0.23 per hour on ice. The unconditional method can change the initial packing. Widths here concern future frost only.

## From rime distance to an integer bound

Both restarts retain exact heat and receive the same weather. Until melting, a rime difference δ evolves as δ exp(−∫k dt) because both branches have the same deposition and relaxation rate k. A melt clears both values. A later freeze starts both clean. Liquid starts already agree.

With depth d in millimetres and S(x) = 3x² − 2x³ on [0,1], extended constantly beyond the endpoints, the unrounded code difference on ice is

    216.75 |δ| exp(−∫k dt) S(d/1.6).

Rounding both values to the nearest integer with ties up increases the distance to at most its ceiling. Nonnegative relaxation and S ≤ 1 give the unrestricted bound. Within each occupied bin, the largest initial distance occurs at one of its admitted endpoints. We also evaluate the off-grid original separately.

If d(t) ≤ d₀ + Vt and k ≥ k₀, maximize S((d₀+Vt)/1.6) exp(−k₀t). In the rising part of the smoothstep, let x = (d₀+Vt)/1.6 and w = 1.6k₀/V. The interior maximum solves

    6(1−x) = w x (3−2x).

Clamp the smaller root to the reachable interval. If depth starts saturated the maximum occurs immediately. The fixed cold event has constant speed and relaxation. The [independent check](test_patch_envelope.py) uses scalar numerical maximization and full-grid assignment instead of stationary points and bin ends.

For exact grid replay, the bounds first reach zero at 15 conditioned and 16 unconditional bits. They never certify zero for all original starts through 16 bits. A positive continuous bound can round up to one even when all sampled bytes match.

## A formal stress case

The [predeclared test](PatchEnvelopePlan.md) deliberately uses an impossible −1000 °C forcing to stress the equations outside the climate model. One grid family exceeded a level at five bits. On branch 22, initial grid index 13,574 decoded to 13,972. After one minute the codes were 45 and 47. This counterexample rules out an unrestricted one-level guarantee for that index. It says nothing about occurrence in a plausible climate. The speed-limited bound alone does not prove necessity. A [bounded cooling test](PatchSpeed.md) subsequently attained the two-level gap on one grid family.

[Computation](patch_envelope.py) · [Results](patch-envelope.txt). Bound rows give index scheme and width, then unrestricted, fixed-event and speed-limited bounds for the grid and original starts. First-width rows give one-level and zero-level thresholds in the same order. A dash means no certificate through 16 bits.
