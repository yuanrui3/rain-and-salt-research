# Lamp timing changes which correction looks more accurate

On the 164 previously inspected synthetic pairs, the higher weight correction (both) beat main on light response error when all four lamps were read at 120 seconds with packed frost. **Every delayed schedule reversed that comparison**, even when both visits used identical lamp order. Opposite sweeps averaged together removed drift from the copied endpoint control but still reversed the error comparison. They cost twice as many readings.

The [protocol](CrossFittedClockPlan.md) was published before these scores. Each prediction excluded its own pair from fitting. The two scores answer different questions. Drift measures how much the estimated weather order effect changes when the visit moves. Error measures distance from the simultaneous analytic reference. The table gives both minus main in millionths of linear light for packed frost. Negative favors both. F reads lamps forward and R reads them backward, with early visit order listed first.

| Schedule | Drift difference | Error difference |
|---|---:|---:|
| Fixed | -6.6550 | -36.8367 |
| FF | -5.1219 | 7.0405 |
| RR | -1.7739 | 6.1455 |
| FR | 45.3996 | 6.4356 |
| RF | 44.9643 | 6.7503 |
| Average | -12.2718 | 2.4801 |

A reversal concerns relative rank. For example, main itself improved from 396.700 to 365.782 millionths of error between fixed and FF. Its improvement was large enough to pass both.

Against scaled, packed error also reversed on all five delays. Packed drift was higher throughout. Against coarse, both had higher error and drift throughout. With raw predicted frost, both had higher error and drift than all three alternatives under all six schedules. The target still uses packed frost. None of these raw comparisons reversed.

When the early endpoint was copied to both visits, all fixed, matched and averaged drift values were zero to tolerance. Opposite orders alone gave positive drift in every arm and precision. Thus measurement timing can generate apparent visit sensitivity even without an endpoint difference. A zero in this control cannot certify accuracy.

The [full table](cross-clock.txt) includes all scores, signs, ties and reversals. Run `python -B observations/cross_clock_study.py` at the repository root to regenerate it and `python -B observations/test_cross_clock_results.py` to check the summary. These comparisons share trajectories and a fixed material phase. They do not estimate reversal rates on new storms or demonstrate visible or hardware effects.

[Why can order affect drift?](SweepGeometry.md) · [What if each order gets 41 pairs?](BalancedSweep.md) · [Can the same assignment reverse all comparisons?](SweepWitness.md)
