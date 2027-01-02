# O1am · Two apparently equal recovery rates can describe different events

January 2, 2027. Development-only secondary analysis planned after the [single-deletion results](Dropout.md). The primary [protocol](../vision-replay/Protocol.md), all earlier results and all proposed field endpoints stay fixed. No recordings, model outputs or observed clearance events enter this calculation.

## Motivation and question

The mean false alarm rate across the two recovery observations need not equal the probability of at least one alarm, the probability of two alarms or a duration. For example, a hypothetical population split evenly between the two words 00 and 11 has the same time-specific marginal rates as a population split evenly between 01 and 10. Only the first population ever alarms twice. Which event patterns are supported by the existing synthetic filters? In particular, do the previously observed ties under fallback also agree on both alarms and at least one alarm?

## Fixed inputs and comparisons

Reuse the score at 6 and 7 s in the original [memory example](README.md), with clearance at 5.75 s. Reuse all four rules and thresholds from the deletion test. Primary noise is 1/4, with sensitivity settings 0, 1/8 and 1/2. Use independent flips per **distinct half-second observation**, shared between all methods and reused wherever their windows overlap. Preserve exact ties as positive. Report complete input first and then all fourteen single deletions separately. Preserve the 8 strict and 12 fallback comparisons on the original pairing rules. An absent required observation leaves the entire two-time comparison unresolved. Never drop the missing case from the schedule inventory.

For each eligible rule and schedule report the exact probabilities of 00, 01, 10 and 11 in chronological order. Derive the mean rate, both, either, the joint probability minus the product of its marginals, and the probability of an alarm at 7 s conditional on one at 6 s. Leave conditional probability undefined when the first alarm has zero mass. Do not interpret 11 as continuous obstruction between observations or 01 as physical recurrence.

Compare history to current and previous on strict support and fallback to current on current-ready support. Record ties and sign changes in the differences for both and either relative to the mean-rate ranking. Separately retain the schedule positions where marginal rates agree but joint patterns differ. Report per-schedule differences, never an inferred frequency of deletions. Keep the prior calibrated control's discontinuity at p = 1/2.

## Independent check

Enumerate the six distinct input ticks at 4.5 through 7 s with integer masses. Independently condition on the two shared bits at 5.5 and 6 s and convolve each anchor's private contributions to its weighted threshold. Integrate unused bits out, never supply a missing bit to prediction. Require both constructions to agree, all masses to sum to one and both marginals to reproduce the original single-anchor results for every eligible case. Check that either plus both equals twice the mean. Check the independent-product prediction deliberately obtained by redrawing the overlap. Identify where that shortcut differs and retain genuine equality cases. Keep illustrative observations distinct from any on-road claim.
