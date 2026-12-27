# Does a known cold branch close the heat-gap interval?

This is a follow-up to the [free-pulse calculation](../heat-gap/README.md) after seeing its examples. No changes to that design or to existing material comparisons. Use constructed inputs only.

Assume two ordered heats and discrete updates under the same additive pulse and nonnegative damping at each step. First fix the colder initial heat and all pulses. Then ask which part of that information is sufficient. Use a closed starting interval of heat differences, and closed intervals or missing observations of signed thickness contrasts at the end of each step. Include phase crossings and exact endpoints. Exclude the rime, coverage and material channels.

* Derive forward and inverse heat-gap maps using only end-of-step ice thickness in the colder branch and damping. Characterize when an exact contrast determines the entire gap history. Check whether saturated readings supply a lower bound or an equality.
* Compute all per-visit feasible gap intervals conditional on the full record. Test whether the endpoints come from the same two initial gaps across visits. State the input and observation assumptions under which the intervals are exact.
* Independently split possible warmer trajectories at freezing boundaries and clip by measurement intervals, using exact rational arithmetic. Compare all visits and forward witnesses. Check containment in the free-pulse intervals, missing and inconsistent cases, zero damping and zero duration, and a repeated freeze and thaw. Use at least one constructed example with a strict improvement. Keep failures and report any observation that is insufficient.
* Separate a fixed sequence of weather pulses from a measured cold trace under unspecified common pulses. Verify a counterexample to using only the final cold reading with intermediate readings missing. Do not interpret mathematical identifiability as numerical conditioning, shader fidelity, or a property of natural ponds.
