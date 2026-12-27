# How many observations can certify an input interval?

This follow-up uses the [invented execution histories](Dispatch.md) only. Keep the same integer pairs 0 ≤ press < lift < 12. Sample the Boolean input after command application at a fixed subset of times 0 through 11. The known final unpressed value at 12 is free. There is exactly one nonempty interval. Compare three cases for each observation design.

1. A plan with press at 2 and lift at 4 must be distinguished from every other candidate.
2. Any candidate must be distinguished from every other candidate using a single common sampling schedule.
3. As a check on the role of prior information, allow either one or two disjoint pressed intervals with at least one unpressed tick between them. Distinguish the same planned pair from every alternative in this enlarged class.

In each case run with and without a separate exact measurement of total pressed duration. In the common schedule case, two candidates with different durations need no separating observation when duration is measured. In the two-interval case duration is the sum of both lengths. Do not treat a planned duration as an independent measurement.

Enumerate all 4096 masks. Report minimum sample count, number of optimal masks and lexicographically first optimal tuple. Repeat requiring tolerance of any one missing sample whose position is known. Report impossibility with all samples when applicable and exhibit a conflicting pair for that case. Verify by direct grouping of projected observations and independently by minimum distance on symmetric differences. Check that adding an observation never removes a valid mask. Exclude sensing errors and within-tick variation. This measures command ambiguity only. Inferring physical deformation requires a separate test.
