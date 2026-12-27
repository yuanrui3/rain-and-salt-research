# Calibration order helped on the original examples only

With a limit of one code of error change per reading, moving calibration level 8 to the end separated all three [earlier cases](AnchorBias.md). **The next 128 phases per material yielded no unrestricted ambiguous pairs.** Both orders passed trivially there. That comparison gives no evidence for an advantage on new conflicts.

On the earlier examples, level 8 had a gap of two codes in the opposite direction to the target. The required gap jump of four exceeds the maximum combined error change of two. Ending at level 2 or any level from 4 through 13 also separated all three cases by the final transition alone. Ascending order left 96 and 256 feasible transcripts for the two analytic examples. Reverse order admitted 48, 48 and 128 transcripts for the neural and two analytic examples respectively.

Changing the order cannot change the intersection under unrestricted independent errors or the constant-bias condition. An [exact two-signal criterion](GapPath.md) handles the step limit. [Three candidates](GapFamily.md) can disagree jointly, and [intermediate probes](GapSpacing.md) can restore ambiguity. A step limit only removes transcripts. Thus only the three cases surviving unrestricted errors needed a path check on the original phases. We checked reachable error pairs against enumeration of every common transcript.

The second sweep fixed the two orders before examining phases 261–388. All 128 comparisons per material were ties. Every known site remained identifiable. This is a negative result for evaluating the order advantage, with no sensor timing model. See the [plan](AnchorOrderPlan.md), [calculation](anchor_order.py) and [complete counts](anchor-order.txt).
