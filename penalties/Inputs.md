# Audit of the realized inputs to the timing comparison

This retrospective audit concerns the published [164 training pairs](README.md). The results of the comparison are already known. Freeze these checks before instrumenting the run. Do not refit a new model, change the score or use any other partition.

## Question

Did the early and late schedules process the same weather from the same starting state at the solver boundary? Did the material receive the correct reference coverage and each prediction's own frost? A shared seed, matching duration totals or correctly labeled output tables cannot establish this.

## Fixed checks

1. Record copies of the actual arguments and returns at the physical update boundary of the released study, including its prefix and its unsplit reference calls. Compare against the original training generator filtered independently to 24, 32, 40, 48 and 56 minutes. Require identical paired initial states, common leading blocks, wet and dry blocks exactly exchanged, and identical common weather. Check that the prefix stops before the common block.
2. For each branch and each of the coarse, 60-second and continuous controls, require two committed calls per schedule. The early schedule starts with 480 seconds and the late schedule ends with 480 seconds. Require identical non-duration fields at both calls, exact elapsed time, exact branch-specific starting state, and exact transfer of the returned first state. Require that both unsplit references begin at the same prefix endpoint. Check the coarse feature rows and the order of the control predictions at the scoring boundary.
3. Record the inputs to material evaluation. Independently reconstruct the cover gate from the ten-second reference and the frost code from each scored state. Check the reference and all nine scored methods at both schedules, retaining dry sites. Require exact frost codes and gate agreement to an absolute tolerance of 1e−12. Verify that the instrumented run still emits the released report.
4. Check rejection of a changed weather value, swapped early and late schedules despite equal total duration, an incorrect restart, a broken state handoff, swapped feature or control cells, a changed reference gate and a changed frost code. Apply faults to copies of recorded inputs only. Report branch and cell counts, any failed check and all negative controls.

A discrepancy invalidates the affected comparison until explained. Keep the original report available. Passing demonstrates agreement at these interfaces for this release. It cannot validate the physical equations, prove other histories were observed, establish stochastic equivalence, or measure rendered fidelity.
