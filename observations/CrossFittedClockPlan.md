# Does measurement timing change the ranking of the fitted corrections?

Publish this protocol before calculating the new light scores. The [single-sweep comparison](PondPairing.md) used a correction fitted on all training trajectories. The [short paper](../article/ShortPaper.md) instead compares terminal corrections with whole pairs excluded from each fit. Similar case counts do not make these methods interchangeable.

## Frozen inputs

Recover the original 164 inspected training pairs, four fold assignments and four predicted endpoints per pair for main, both, scaled and coarse. Use the [existing audit](../penalties/trace.py) to check the archived outputs and [packing controls](../penalties/packing.txt) before computing the new responses. Preserve wet early, dry early, wet late and dry late order. Use the original ten-second reference gate for each branch across schedules and read times. No tuning, new examples, refit choices or changes to prior decisions.

From each saved endpoint continue the identical final weather with the continuous solver to 15, 85, 120, 155 and 225 seconds on independent copies. Do the same with the ten-second reference endpoint. Verify continuation against scalar evolution within 10⁻¹⁰ on every branch and retain zeros. Keep the neural material at phase 100, 16 registered coordinates, four side lamps and vertical view. Compare packed and raw frost input for the predicted materials. Use a single reference for both, the analytic material driven by packed frost at 120 seconds. No final image rounding.

## Decisions and controls

For each schedule subtract dry-first light from wet-first light at each site and lamp. Measure drift by the RMS of late minus early response. Separately measure response error by the mean absolute distance to the simultaneous reference response, equally weighting both schedules. Weight pairs, sites and lamps equally. Do not combine these scores. Use the simultaneous measurement at 120 seconds, FF, RR, FR, RF and the signed average over opposite sweeps. Forward reads at 15, 85, 155 and 225 seconds in lamp order and reverse reads those times in reverse. For the average, average readings separately within each schedule before scoring. It uses twice the readings.

For both metrics report higher weight (both) minus each of main, scaled and coarse. Use an absolute tie tolerance of 10⁻¹² in linear light units. Call a reversal only when both the simultaneous and delayed comparisons exceed tolerance and have opposite signs. Report ties, every adverse outcome and zero cases. Repeat the drift calculation with the early endpoint copied to both schedules to isolate the measurement artifact. Require zero simultaneous and matched drift in this control and verify cancellation of opposing sweeps to 10⁻¹². Independently recompute the scores by lamp and pair within 10⁻¹⁰ and withhold direction claims if signs disagree. No inference about uninspected storms, hardware or human perception.
