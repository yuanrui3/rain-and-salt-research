# One site controls the one-percent result

The [weather-order separation at 1%](RingJoint.md) depends on the particular sites. **With four lamps a subset succeeds exactly when it contains sites 1 and 9. With five lamps it succeeds exactly when it contains site 9.** Removing site 9 defeats both panels even if the other 15 sites remain.

A subset succeeds when no AB candidate can share a measurement with any BA candidate. Every candidate uses one free positive gain across its retained readings. Within each history a common observation still exists for all six candidates, since restricting an existing common observation preserves agreement.

| Lamps | Smallest successful subset | Successful subsets out of 65,535 | Single-site removals that lose separation |
|---|---|---:|---|
| Four | {1, 9} | 16,384 | 1 or 9 |
| Five | {9} | 32,768 | 9 |

Indices start at zero. In the [original grid order](../acquisition/study.py) site 1 is (0.125, 0.375) and site 9 is (0.625, 0.375). Each retained site contributes all its lamps. These are combinatorial counts on a fixed grid, not estimates of success at randomly sampled surface locations.

## How the test works

For a given pair of histories and candidate panels, form each reference-to-alternative brightness ratio. Let M and m be the largest and smallest ratios on the retained subset. The two panels cannot agree when M/m exceeds (101/99)². Equality permits a match. The two extreme readings for an incompatible pair use at most two sites. Different pairs can require different witnesses.

For each of the 36 cross-history pairs we enumerated every single site and site pair witnessing incompatibility. We marked all supersets of these witnesses, then intersected the marks across panel pairs. Success is monotone under adding sites, so a successful subset containing only the indispensable sites gives the complete rule above.

## Checks and limits

The [code](ring_subset.py) treats the binary64 brightness values as exact rationals. It constructs a common observation for each full history and checks every relative error. It independently reconstructs the extreme log ratios for every subset. All classifications agreed. The closest distances to the log decision boundary were 2.33 × 10⁻⁶ with four lamps and 3.92 × 10⁻⁷ with five. No subset lost separation upon adding the vertical lamp.

This retrospective check uses a single training phase. It does not show that a nearby location works, that site 9 identifies a schedule or that these sites were selected independently of the signals.

[Plan](RingSubsetPlan.md) · [Counts by subset size](ring-subset.txt)

[Repeating the grid on the other training instances](RingPhase.md) tests dependence on the surface phase.
