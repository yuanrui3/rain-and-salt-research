# Can one timing rule help all four fits?

[Plan](ScheduleCrossFitPlan.md) · [Bounds and exact weights](schedule-cross.txt) · [Search](schedule_cross.py) · [Independent check](test_schedule_cross.py)

No. Four corrections could each improve both shading errors with [separate hindsight choices](ScheduleAliasException.md). Even allowing a different timing for every storm pair, no shared schedule can do this for endpoint and history, or for endpoint and both. The same exclusion applies to the four fits together.

Take endpoint roughness error minus coarse roughness error and the corresponding normal error gap for the fit called both. Give the first gap about 10.33% weight and the second the rest. For each of 164 pairs, take the smaller weighted gap over early and late. Averaging those minima still gives **+2.517 millionths**. Any common schedule must do at least that badly on this weighted average. If both gaps improved, the average would be negative. Randomizing the common timing cannot help in expectation.

We maximized this bound for each two-channel comparison by checking all breakpoints of a sum of minima of affine functions. We checked the reported certificates directly using rational arithmetic on the recorded binary64 errors. The endpoint and history exclusion used endpoint roughness and history normal error, with a lower bound of +0.766 millionths.

The four remaining fit pairs are **unresolved** by this test. A negative bound does not supply a witness. The data are synthetic, with the same reference coverage and fitted parameters throughout. Allowing schedules to differ between corrections changes the question.
