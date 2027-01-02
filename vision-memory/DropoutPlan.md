# O1ah · Does missing history conceal slow recovery?

January 1, 2027. Design before implementation or outcome calculations. An independent synthetic extension of the [memory comparison](README.md) motivated by [camera opportunity accounting](../vision-replay/Opportunities.md). Keep all earlier results and rules intact. This study does not select a model for the real-data protocol.

## Question

A camera can miss a sample near a wipe. A comparison restricted to full histories may then lose precisely the instant when the old view would be most misleading. How much does the apparent recovery cost of using history change with the timing of a single missing observation? Can a declared fallback retain useful coverage? Compare the observation available to a predictor with the independent glass reference, which remains intact in this diagnostic.

## Lock the comparison

Reuse the six scoring anchors 3 through 8 seconds, observations every half second from 1.5 through 8 seconds inclusive, and the four-observation input ending at each anchor. Preserve the clearance at 5.75 s, missed obstruction at 3–5 s and post-clear false alarms at 6 and 7 s. Include the clear control and the single 6 s artifact control on clear glass. The artifact changes the input bit before noise. It never changes the independent label. For the latter two controls report false alarms over the six anchors and no recovery rate.

Primary independent bit flip probability 1/4. Repeat at 0, 1/8 and 1/2. Full data first, then delete exactly one of the 14 sample times in each of 14 separate schedules. Use the same deletion for all algorithms, arms and controls of a given comparison. Test all positions without favoring a selected gap. No interpolation, shift of anchor, repeated image, borrowing a later sample or access to the cause of missingness. Preserve timestamps even for an absent input. This is a missing predictor observation, never a missing reference or timestamp.

1. Current-only reports p for a zero, 1−p for a one. Fix this mapping across schedules, without assuming it remains calibrated on a selected subset.
2. Persistence uses the identical mapping on the immediately preceding half-second observation. No older substitute.
3. History uses the original four-bit weighted mean with weights (8,12,18,27)/65 in time order. Require all four inputs.
4. History with fallback uses rule 3 on complete histories and rule 1 otherwise. The rule is fixed before any results. Track substitutions separately. An absent current observation cannot be replaced.

All arms require the current camera pair for a scored opportunity. Thus even if persistence could carry a value after an image loss, it has no scored current observation then. All arms use the same recorded clock. Positive means at least 1/2, including exact ties.

## Denominators and endpoints

For every gap position and the complete case, report counts by opportunity, current available, persistence eligible, strict history eligible, fallback used and each endpoint's eligible anchors. Report each arm's native coverage. Keep two paired contrasts separate.

* **Common histories.** Compare rules 1–3 on the intersection of their available anchors. Report paired differences in mean Brier loss. Only report the missed-obstruction rate for a complete three-anchor obstruction interval and the recovery rate for a complete two-anchor interval. Show the individual surviving anchor expectations separately to expose any apparent improvement that would result from dropping a hard example. Mark incomplete interval rates unresolved for both arms. A zero denominator never earns a zero error.
* **Fallback comparison.** Compare rules 4 and 1 on all current-ready anchors. Keep the same interval requirements. Show the difference in ready anchor counts versus the common-history comparison. Current-only predictions coincide on fallback rows by construction. Changes in the average gap across these two comparisons can therefore result solely from weighting.

Use the complete six-anchor case as the reference for each contrast. Preserve ties, sign changes, increased false persistence, and any no-effect results. For the two negative controls keep the six-anchor interval requirement for a rate. Report the range across the 14 single deletions with positions attaining each extreme and the number of defined comparisons. Never average over schedules as though their frequencies were known.

## Independent checks

Use exact rational expectations. Compute per-anchor results by enumerating the four input bits, marginalizing unavailable bits without reading them in a predictor. Independently verify ready masks by deleting the specified time from a set of observation times and testing required subsets. Cross-check all losses using squared bias plus variance. For the threshold probabilities, use an independent weighted-sum probability recurrence or exhaustive marginal enumeration with a different representation. Compare complete support against the original weighted-history numbers including 13/32 recovery false alarms at p=1/4. The p=1/2 calibrated value is exactly 1/2 and counts as positive for either bit. Assert identical predictions after changing any unavailable bit or future suffix. Confirm that gaps outside an input window leave it unchanged. Do not treat overlapping windows as independent replications. No confidence interval, camera failure frequency, model effect on a real road or safety claim.
