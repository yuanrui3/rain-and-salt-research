# How often can we inspect a surface and still save its whole sequence in two bytes?

The [full input trace](TraceCapacityResults.md) cannot fit a fixed two-byte record at ten-second intervals for all initial liquid heats in the synthetic cooling block. The number of required records also depends on which observations must survive. Test fewer observation times while keeping the continuous simulation, horizon, initial domain and material fixed. No changes to update timing, quantization, neural weights or weather. Freeze before computing any subsampled counts. This comparison reuses the ten-second baseline.

## Schedules and decision

Use the original 721 observations at indices 0 through 720, inclusive. For each stride m in 1, 2, 3, 6, 12, 30, 60, 120, 360 and 720, retain the two endpoints and all interior indices congruent to p modulo m. Evaluate every integer phase p from 0 to m−1 separately. The decoder knows the schedule. The endpoints remain even if they are off phase.

For each stride report the smallest and largest exact record counts over phases, the first zero-based phase attaining each extreme and the number of phases fitting 45,247 liquid records. Do this separately for both raw bytes and the [canonical material symbols](EffectiveTracePlan.md). The primary decision is the smallest tested stride for which **every phase separately** fits the liquid reservation for canonical symbols. Report the same decision for raw pairs. Preserve a missing result and any nonmonotonicity. A choice among phases revealed after encoding is a separate control. If one record must work for every phase, their union recovers all observations and therefore the full count.

## Method and controls

Use certified cut groups from the [trace protocol](TraceCapacityPlan.md). At each cut record which timestamps change raw pair and which change canonical symbol, treating simultaneous events as one group. Because every coordinate is nonincreasing with initial heat, a cut contributes exactly once if any retained timestamp changes. The count is one plus the number of contributing cuts. Validate the complete raw and canonical counts against the prior reports. For every stride, check the union of phase schedules and both endpoints, and that the phase-zero count never increases when one stride divides another.

Independently count using direct packed traces from the [gate audit](EffectiveTracePlan.md), comparing adjacent representatives by timestamp. Compare changes after applying support ranks and the zero-product rule without calling the canonical symbol function. Check every timestamp set, then use a second counting method that explicitly unions sets of cut IDs at retained indices for each schedule. Require exact equality for all counts and phase summaries. Stop on unexplained disagreement. Run `python normal-geometry/test_cadence.py` for invented schedules, ties across times, endpoints, and invalid strides.

This is a minimum number of distinct forecast records. It is not a runtime measurement. It does not test interpolation, recovering skipped states, changes of forecast, visible quality or a player's tolerance for lower sampling rates.
