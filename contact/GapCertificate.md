# A conflict can require one more candidate than readings

For T ≥ 2 readings, an incompatible family of arbitrary integer signals always contains an incompatible subfamily of at most T+1 signals. That many can be necessary. This gives a bound on the evidence needed to explain a rejection when a sensor has bounded error and bounded changes in error.

## Extracting the evidence

Use the integer intervals in the [joint check](GapFamily.md). Empty point or increment intervals need only two signals attaining opposite extremes. Otherwise a rejection occurs when the accumulated lower bound exceeds an upper bound, or conversely. Trace that bound back to its last point constraint at time i. For a conflict at j, keep a signal attaining each endpoint constraint and one attaining the relevant extreme increment on each intervening edge. Fixed domain constraints need no signal. These at most j−i+2 signals still imply the contradiction. Exact integer interval propagation leaves no other failure case. This extraction need not search for a smallest subfamily.

## Why the first attempt failed

In the [initial plan](GapCertificatePlan.md), two constant signals pin every reading to the same middle value. One compulsory upward step suffices to contradict them. At every tested length from 3 to 64 only two single deletions restored feasibility. The [revised construction](GapCertificateRevision.md) relaxes those constraints away from the endpoints.

Set the error radius R = 2T, step limit D = T, domain 0…8T and middle M = 2R. The high signal starts at 3R and then stays at 3R−(T−2). The low signal stays at R+(T−2) until it ends at R. For each k from 1 to T−1 include a signal that starts at M and steps up by T+1 into time k. Time starts at zero.

Any common reading must begin at or above M and end at or below M. Each step must increase by at least one. Removing any one signal restores feasibility. Use the following readings relative to M.

| Omitted signal | Reading offset at t |
|---|---|
| High | t−(T−1) |
| Low | t |
| Jump into k | t before k, then t−(T−1) |

When retained, the high signal requires an offset at least zero initially and at least −(T−2) later. The low requires at most T−2 before the end and at most zero at the end. The witnesses satisfy these bounds. For any retained jump, the offset after the jump is at least −(T−1), enough for error at most 2T. All other amplitude bounds follow from the range of the offsets. On an ordinary +1 step the largest discrepancy from a retained increment is T. On a reset step the offset falls by T−2 and the corresponding jump signal is absent, so the discrepancy is at most T−2.

## Checks and scope

Explicit transcript intersections agreed with extraction on 511 families for each of nine radius and step settings at length two. The largest minimum conflict was three at R = D = 1. All revised deletions passed at lengths 2 through 64. A separate enumeration of reachable readings checked both constructions at lengths two and three. See [code](gap_certificate.py) and [counts](gap-certificate.txt).

These arbitrary signals can jump by more than one code. Consecutive ascending probes of a monotone response with increments zero or one admit a simpler check. With D ≥ 1 use the floor of the midpoint between the smallest and largest signals at each time. Overlapping point intervals imply a spread of at most 2R, so this works and its increments also belong to {0,1}. With D = 0 all increments must match, and the same midpoint then has those exact increments. Thus two signals suffice to witness failure in that setting. The larger bound does not establish that a particular wash process attains it. A [separate construction](GapReach.md) attains it with clipped shifts and stride-two inputs.
