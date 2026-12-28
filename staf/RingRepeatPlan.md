# Can a second sweep reveal information the first one missed?

After the [single-sweep comparison](RingSweep.md), revisit exactly the same histories and the same four-lamp panels. Give the decoder both the forward and reverse readings of each candidate, indexed by lamp and sweep. These are synchronized replays from the same saved endpoint, as if two instruments observed the same site. Do not concatenate two sweeps at different physical times. No choice of which sweep to retain.

For every training instance and each of the 36 AB/BA candidate pairs, keep one weather schedule and material source per hypothesis fixed across both sweeps. Compare the following minimum relative allowances for a collision.

1. Separate forward and reverse thresholds, each with free panel gain. Report the larger of the two separate minima over candidates. This permits a different minimizing pair per sweep.
2. Keep the pair fixed across sweeps but allow a separate gain ratio per sweep. For each pair the threshold is the larger of its two thresholds. Minimize that quantity.
3. Additionally require the same gain ratio on the combined readings. Compute the threshold on the full two-sweep vector and minimize over the common pair.

For all three give thresholds by instance and strict separation counts at 1%. Report any increases from 1 to 2 and from 2 to 3 above 1e-11, largest increases with first instance, gains and losses in 1% decisions, and all minimizing candidate pairs for 2 and 3 within 1e-11. Check which pairs, if any, have a larger pooled threshold than separate gain thresholds regardless of whether they minimize. Include the number of such pairs by instance. Do not interpret extra readings as independent replications.

Independently check all thresholds from log ranges against direct intersection of permitted gain intervals by bisection to 1e-11. Classify 1% overlap by integer comparisons on exact binary64 ratios, checking both separate and pooled conditions. Require the inequalities implied by the nested constraints and agreement with the prior printed FF and RR rows within 1e-11. Check that duplicating an identical sweep cannot increase its threshold. Preserve null results. The previous choice of training phase and the 1% synthetic allowance remain exploratory.
