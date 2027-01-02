# Smoothing can win on loss while staying wrong after the glass clears

In a six-anchor example, the recent-history rule had **lower mean error and fewer missed obstructions**, yet it was more likely to report obstruction during the first two clear seconds. This is an exact result about a constructed binary signal. No model, glass measurement or openpilot recording was used.

The [original control](Plan.md) fixed a clearance at 5.75 seconds. Every half second an imaginary sensor reports the true binary state with an independent probability of flipping the bit. At each integer second from 3 through 8 we score a forecast using up to four observations ending at that instant. One rule weights the four bits by 8, 12, 18 and 27 from oldest to newest, then divides by 65. It has no access to the transition time. A score of 1/2 or greater counts as obstructed.

| Rule at a flip probability of 1/4 | Mean Brier loss ↓ | Miss rate while obstructed ↓ | False positives in first two clear seconds ↓ |
|---|---:|---:|---:|
| Raw current bit | 0.2500 | 25% | 25% |
| Current bit calibrated to this noise and prior, follow-up | 0.1875 | 25% | 25% |
| Equal four-point mean | 0.1771 | 5.08% | 67.58% |
| Recent history | 0.1628 | 15.625% | 40.625% |
| Reverse the past, retain current | 0.1718 | 15.625% | 40.625% |

At 6 seconds the recent-history rule still uses three observations from before clearance. Its probability of a false positive is 9/16. At 7 seconds only one stale input remains and the probability falls to 1/4. Their mean is 13/32. Reversing the older samples changes the numerical prediction but never changes the threshold vote for these weights. At zero noise, current alone is perfect and each history rule still makes a positive call on one of the first two clear observations.

## Does calibration alone explain it?

We added this [follow-up](MemoryAuditPlan.md) after seeing the [full original table](MemoryTable.md). For a uniformly selected anchor the reference is balanced. With known flip probability p, a current-only forecast can report p for a zero and 1−p for a one. Its expected Brier loss is p(1−p). The recent rule's loss minus this calibrated loss is

    (1431 p² − 686 p + 58) / 975.

The quadratic is negative between roots in (0.1096, 0.1097) and (0.3697, 0.3698). Yet for every 0 ≤ p < 1/2 the recent rule increases the expected post-clear positive rate by ((1−p)⁴ − p⁴)/2. Indeed, a positive current bit needs any one earlier positive. A negative current bit needs all three. At p = 1/2 the calibrated score always ties, so its threshold rate jumps to one. This dependence on the tie convention is another reason to report loss separately.

The rule fails the proposed recovery requirement in the entire range of lower loss. This counterexample motivates reporting both endpoints. It cannot tell us how often real obstruction clears, how noisy a camera is, or which method wins on independent drives. In particular, the signal here is unrelated to logged lane probabilities.

See the [single-deletion comparison](Dropout.md) to test which recovery estimates survive a missing input and which use a fallback.

The [joint recovery check](JointRecovery.md) shows which apparent ties hide a difference in repeated alarms.

## Reproduction

Run [memory_control.py](memory_control.py) and [memory_audit.py](memory_audit.py) here with Python and `-IB`. The first enumerates 16 possible flip masks for each marginal expectation, checks the result against bias and variance and includes always-clear and one-artifact controls. Shared observations across anchors preclude treating these as independent samples. The second checks every threshold vote, both recovery instants, 33 noise levels and both root brackets. The event comparisons use exact fractions. Rounding is for display only.

Run `python3 -IB verify_table.py` in this directory to compare all 60 rows with the saved table.
