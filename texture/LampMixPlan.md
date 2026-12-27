# When does changing the lamp frequencies reverse the comparison?

This is a retrospective sensitivity check of [the nine-lamp result](DefrostLightResults.md). We know the 144 entries and the failed all-lamp decision. The check leaves that decision intact. Use only the clamped losses in [the saved rows](defrost_light.txt) and exact arithmetic on the printed decimals. No new nights, lights, training or image scores.

## One random lamp at a time

At each of the 16 origins compute the nine differences in squared response error, compact minus full. Let the probability of each lamp be the same for both predictors and independent of site, night, weather order and action. Compute expected squared error under a draw of one lamp for a complete comparison. This averages the nine losses. It does not describe turning on several lamps at once, averaging their intensities before squaring, or drawing a continuous direction.

Take equal frequencies as a transparent starting point. They have no claim to model a natural sky. Report all 16 mean differences. For each origin find the smallest total variation distance from equal frequencies that raises its mean difference to at least −10⁻¹². This is the boundary of strict preference under the original margin. Use zero if already outside the strict region. Report unattainable if the largest gap is below the boundary. Also calculate the boundary at zero to distinguish a loss of strict preference from equal error. The smallest distance across origins suffices to challenge a claim that compact wins at every origin under the same distribution. It does not establish simultaneous reversal everywhere.

Total variation is half the sum of absolute probability changes. Transfer available mass from the smallest gaps first to a largest gap. Break ties by lamp name. Prove this is optimal by bounding gains separately for probability received and probability removed. At each boundary provide the attaining distribution, list all minimizing origins and verify the expected gap and distance directly. Independently verify the worst attainable expectation using every subset of donors at the neighboring points k/9 and linear interpolation between them. Check strict margins on each side of an interior boundary.

Before reading the actual aggregate values, test invented cases with a tie, flat losses, no possible reversal, a reversal requiring several donors and a boundary at the last possible transfer. Reject repeated or missing lamps and mismatched origins. Report negatives and restrict claims to these nine stored directions.
