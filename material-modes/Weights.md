# Which frost codes reach the endpoint average?

The [fixed comparison](Plan.md) weights each allowed quadruple equally. That gives **more weight to some individual codes than others**. The weights even change when we keep only one-code shifts. This note derives the counts without evaluating either material.

## The same four endpoint positions

Start with n codes numbered 0 through n − 1. The quadruple (x, y, u, v) satisfies x + v = y + u. In the first position, fix x = i. Choosing y and u determines v. Of the n² choices, exclude the two triangles where y + u is below i or above i + n − 1. This leaves

    m(i) = n(n + 1)/2 + i(n − 1 − i).

For shifts of exactly one code, u is a neighbor of i. Each allowed neighbor leaves n − 1 choices of y. End codes have one neighbor and interior codes have two. Swapping the two histories or the two schedules maps the quadruples onto themselves in either case set. Thus every endpoint position has the same marginal counts.

| Count at one position | Code 0 | Code 1 | Code 108 | Code 217 | Total |
|---|---:|---:|---:|---:|---:|
| All | 23,871 | 24,087 | 35,643 | 23,871 | 6,906,894 |
| One-code | 217 | 434 | 434 | 217 | 94,178 |

Each code supplies the same 16 registered sites wherever it occurs. First average the squared error across sites for that code. Then weight these code losses by the counts divided by their total. The four endpoint positions have already been averaged in this expression.

## A change of weights can reverse a ranking

Take an invented roughness target of 0.5 at every site. Predictor A adds 0.05 only at code 0. Predictor B adds 0.04 only at code 108. Both predict the target elsewhere. These examples illustrate weighting alone and impose no shader architecture.

| Mean squared error in millionths | A | B | Smaller |
|---|---:|---:|---|
| Uniform over codes | 11.4679 | 7.3394 | B |
| All quadruples | 8.6403 | 8.2568 | B |
| One-code shifts | 5.7604 | 7.3733 | A |

There is also a limit on how far the ratio of two positive endpoint losses can move. Write p and q for the two normalized code distributions. For a nonnegative error profile e, the new loss divided by the original is a weighted average of q(i)/p(i), with weights proportional to p(i)e(i). Consequently the ratio between two predictors can change by a factor of at most

    max(q/p) / min(q/p).

The factor is sharp for unrestricted profiles concentrated on the two extremal codes. From all quadruples to one-code shifts, it is 15,914/8,029, about 1.9821. The smallest relative weight is at code 0 or 217 and the largest at 1 or 216. A margin larger than this factor in squared endpoint error cannot reverse through this reweighting alone. Zero error stays zero since both distributions cover every code.

## Why this stops at endpoints

A drift error depends on which four codes occur together. Even identical endpoint distributions can hide different drift scores. Consider the same four allowed codes 0, 1, 2, 3. Give equal weight to the quadruple (0, 1, 2, 3) and its history and schedule swaps. Alternatively give equal weight to (i, i, i, i) for all four codes. Every endpoint position is uniform in both ensembles. With a scalar error i²/100, the squared drift error is 0.0016 in the first and zero in the second.

The [earlier windshield comparison](../lookup/README.md) averaged angular error only at the idling endpoint, across two weather orders and 64 sites per night. The [code comparison](../penalties/Choice.md) measured RMS error in a signed change of contrasts on 16 sites. The current design compares endpoints and drift within each case set using squared Euclidean distance throughout. It cannot attribute the earlier difference between studies to one cause. In particular, a mean angle and a mean squared chord length need not rank predictors alike.

To see why, take two equally weighted unit normals with vertical targets. Give A angular errors 0 and 3θ, and B errors 2θ and 2θ, with 0 < θ < 30°. A has the smaller mean angle. But a rotation by φ gives squared chord length 2 − 2 cos φ. Subtracting B’s mean squared chord from A’s gives (1 − cos θ)(4 cos² θ − 3), strictly positive. This reversal is possible even for arbitrarily small rotations.

Run `python -B material-modes/test_weights.py` from the repository root to check the counts, examples and exact factors.
