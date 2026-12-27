# Stride two already attains the worst case

Consider a sensor whose additive error may change by one code per reading. Even if the underlying responses come entirely from clipped unit shifts, T readings can require T+1 candidates to exhibit a conflict. This attains the [general bound](GapCertificate.md). A test that eliminates only incompatible pairs can miss the conflict entirely.

For T ≥ 2 take cap N = 4T, radius R = T and middle M = 2T. Probe x = 2i for i from zero through T−1. Use two constant responses M+R and M−R+T−2. For each k from 1 through T−1 add a ramp

    M + clamp(x − 2(k−1), 0, 2).

Subtract 2(k−1) with clipping, add N−2 with clipping, then subtract N−2−M. This implements the ramp with repeated unit shifts. The constants follow by subtracting N and adding the desired value.

The constants keep the reading offset from M between zero and T−2. Each ramp goes up by two on its own step, forcing the reading to increase by at least one there. A total rise of T−1 cannot fit.

* Omit the high constant and use offset i−1.
* Omit the low constant and use i.
* Omit ramp k and use i before k and i−1 thereafter.

These offsets respect each remaining constant. They range from −1 to T−1. After a retained ramp jumps they are at least zero, so the error relative to either ramp level is at most T. Each reading step is one except when a deleted ramp allows a zero step. The error changes by at most one. Every deletion therefore restores compatibility.

## Controls

On inserting the intermediate inputs, a constant reading M works. Ramp heights differ from M by at most two and now change by at most one. Keeping stride two and increasing the allowed error change to two also permits M. The conflict depends on how drift is modeled between readings.

[Checks](gap_reach.py) passed for lengths 2–64, including all single deletions and both controls. We independently enumerated clipped-shift closure through length four and reachable readings through length five. The first implementation stored table entries in bytes and failed to represent cap 256. The [complete run](gap-reach-full.txt) uses integer tuples throughout. These are constructed responses under the [specified error model](GapReachPlan.md). No measured sensor behavior is assumed. A [sharper construction](GapRadius.md) reduces the required error radius.
