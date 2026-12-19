# How tightly do intermittent observations locate the loss of a trace?

The [contact fixture](Witness.md) requires complete observations. The [estuary example](../SUPPLEMENT.md#551-a-footprint-can-lose-its-rim-before-its-hollow-fills) motivates a separate question for irregular surveys. Which conclusions about the last resolved sample would remain possible if the planned visits could all be observed?

## Scope

This is a discrete observation rule. Preserve the original contact, release, storage and response tests unchanged. No trajectory interpolation, fitted survival model, new study subjects or durations inferred from tide counts. Freeze these choices before enumerating the test cases. Use exact integer ticks, illustrative levels and no field or engine outcomes.

## Inputs and decision

Use a strictly increasing schedule starting at zero. Retain a slot for every planned observation. At each slot classify the magnitude of one signed response as resolved (R) if strictly above the stated resolution, or quiet (Q) otherwise. A question mark allows either state. Use it for missing evidence, obscuration or a measurement interval crossing the decision threshold. If both hit and miss levels have independent interval bounds, form the lowest hit minus highest miss and highest hit minus lowest miss. Classify the entire resulting interval. Unknown observations are never zeros.

For each completed schedule apply three mutually exclusive rules.

1. If no visit resolves the response, label it never resolved on this schedule.
2. If the last resolved visit has at least three subsequent quiet visits and the time from the first of those quiet visits to the end is at least two ticks, report the bracket between the last resolved visit and the next planned visit. Keep the duration of subsequent observation from that next visit.
3. Otherwise label it censored at the scheduled end. This is a statement about insufficient terminal evidence. It does not certify persistence through the last tick.

Return the exact set of distinct possible labels and brackets over all completions. A unique bracket is identified only if it is the sole possible result. Never treat the proportion of completions as a probability. A bracket describes the sampled sequence only. It cannot exclude an intervening rebound or establish permanent loss. Track rim and hollow separately. Do not infer submergence time or a shading measurement from these states.

## Checks

Compare a direct algorithm with exhaustive completion for every sequence of R, Q and ? of lengths 1 through 8 on both a unit clock and a clock with alternating gaps of one and three ticks. On complete unit-clock sequences compare with the original contact loss function. For every single replacement of ? by R or Q require that the possible set cannot grow and that the two refined sets together reproduce the original. Verify interval classification by enumeration of all integer hit and miss intervals with endpoints −3 through 3 at resolution one. Include touching thresholds, sign reversals, irregular clocks, an obscured middle visit, a missing last visit, a rebound, a long gap and rejected malformed records. Inspect results only after these rules are fixed. Record failures before changing code.
