# Do repeated reloads preserve the first coverage time?

The [liquid heat bound](HeatReserve.md) concerns one reload. Replacing a live state by its decoded value at every update can introduce correlated rounding errors. Test the same fixed continuous cooling block with three policies. Freeze before running any repeated trajectory. This is a numerical study of a constructed cell. The aligned policy assumes known constant cooling.

## Policies

Keep the same 20,289 frozen ranks and at most 45,247 liquid levels. All methods begin with heat H in [0,1] and zero rime. Use a = −5243/8500 and b = 41652/104650 per hour from the [restart study](RestartPlan.md). In seconds, the remaining time to zero heat is

    T(H) = 3600 log(1 + b H / |a|) / b.

For the first nonzero coverage byte add the same delay D = 3600 d / |a|, where d is the positive solution of 510 s(d/1.25) = 1 and s is the clipped smoothstep. The full-state reference is T(H)+D. Record its first observation on the ten-second grid by rounding upward.

* Once uses the existing midpoint heat code at time zero. Subsequent writes are read-only snapshots and leave the simulation state intact.
* Repeat reloads that same midpoint code at time zero and after each complete interval that ends strictly before zero heat. Advance with the exact continuous solution during each interval. If zero heat is reached at or before the next boundary, stop quantizing and add the exact remaining delay to coverage. This isolates liquid memory and avoids claiming a frozen restart.
* Clock encodes T(H) in bins of 0.1 seconds, using the previous two-byte liquid range. Use bin index floor(10T) and reconstruct at its midpoint. Repeatedly reload after each full interval strictly before the decoded crossing. Subtract the elapsed integer number of tenths exactly. The final partial bin at the domain maximum may decode to a time slightly greater than T(1). This policy saves a countdown specific to the cooling block. With changed forcing its guarantee expires.

A full interval of an integer number of tenths translates each Clock bin midpoint to another midpoint. Reloading after that interval is idempotent in the translated coordinates. Thus Clock should retain its initial error bound of 0.05 seconds throughout, even with repeated commits. Check capacity with T(1) before use. The original heat layout assumes no knowledge of future forcing.

## Fixed inputs and decision

Use all 45,247 heat midpoints H = (i+1/2)/45247, both endpoints 0 and 1, and the two original continuous save heats in mild-first then strong-first order. Recompute both analytically at the reference precision with the exact coefficients in the restart study, without using rounded report values. Keep all 45,251 entries, including any duplicate representations. Use 10, 60 and 600 second intervals separately. No discrete solver, new storm groups, fitted data, phase shifts or adaptive intervals.

For each interval and policy report minimum and maximum signed error, maximum absolute error and RMS error in seconds to nine decimals, plus the count of changed ten-second observations and maximum absolute shift in ticks. Error means predicted minus full-state first coverage time. For the largest absolute error retain the first zero-based input index among exact ties in the high precision calculation. Report the two original saves separately. The primary question is whether Repeat at ten seconds exceeds the previous single-reload ceiling of 0.065 seconds for at least one input. Compare before rounding. Preserve misses. Report Clock and Once as controls. Verify Once stays below 0.065 seconds and Clock at most 0.05 seconds. Neither bound implies identical sampled times for every input.

## Independent checks

Build the Repeat transition graph over liquid bins using a high precision affine heat step with one constant exponential per interval. Each edge must decrease the index or reach zero heat. Reject a stall or cycle and report its first index. Compute each remaining crossing time by the recurrence over lower indices. Independently simulate all inputs with binary64 updates and check every transition, first observed tick and continuous time within 10⁻⁷ seconds. Recheck threshold bracketing, capacity and interval translation. Use at least 50 decimal digits for the reference, bins, metrics and verdict. Stop on any unexplained mismatch. Verify controls on invented small grids before scoring.

Run `python normal-geometry/test_repeat_save.py` for graph and countdown controls.
