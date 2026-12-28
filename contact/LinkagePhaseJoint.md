# Two separate reversals cannot share a single assignment

[Plan](LinkagePhaseJointPlan.md) · [Orders and bounds](linkage-phase-joint.txt) · [Calculation](linkage_phase_joint.py) · [Independent certificates](test_linkage_phase_joint.py)

At phase 101, maximizing the gap at seven seconds also reversed the ranking at three seconds. The table minus neural normal gaps were +18.908 and +25.623 millionths at three and seven seconds. Phase 100 already had its own [joint example](LinkageSwap.md).

**One fixed join cannot reverse both phases at seven seconds.** Even the largest possible average gap over phases 100 and 101 was −8.980 millionths. Two positive gaps would have a positive average. This certificate also excludes a simultaneous reversal across both phases and all three times.

For phases 102 and 103, the [separate bounds](LinkagePhase.md) already excluded a reversal at seven seconds. These findings apply to one grid, fixed depths and a one-step displacement limit. The repeated seven- and eight-second observations supply only one distinct state.
