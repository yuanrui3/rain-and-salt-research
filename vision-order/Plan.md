# O1l · What does chronological order add beyond a count?

Mathematical diagnostic with no recordings or training. The [earlier timing example](../vision-memory/Phase.md) showed that reversing the old bits could preserve all threshold decisions. A reversal alone is a weak ablation because it still carries the sequence. Before implementation, an independent hand calculation suggested that histories 0011, 0101 and 1001 have different current posteriors at switch probability 1/4 but retain the same decision. The null at 1/2 follows from independence. Treat these as known checks.

## Distribution and contrasts

Use a stationary binary Markov state with equal initial chances and a probability q of switching every half second. Each bit is independently observed incorrectly with probability 1/4. Use q in {0, 1/16, 1/8, 1/4, 1/2, 3/4}. The final value is an alternating stress control. All rules know the law. At a single anchor compare three exact conditional expectations of the current state given

1. the current observation,
2. the current observation and the number of ones in the previous three observations,
3. the full four observations, oldest first.

The second comparison preserves the current bit and the multiset of preceding bits. Pool by probability mass. A uniform average over distinct permutations would generally be a different forecast. Also score a control that feeds the three past observations in reverse order to the ordered rule without changing the present. This is a deliberate misuse of a fixed rule. It cannot establish the value of order by itself.

## Scoring

Enumerate all sixteen latent paths and sixteen observed words. Report stationary mean Brier loss, misses conditional on the actual state being positive, and fraction of words where the ordered 1/2-threshold vote differs from the count rule. Count 1/2 as positive and report the probability of ties. Compare risk reduction with the squared distance between adjacent nested forecasts under the same distribution. Cross-check the full posterior independently by sequential prediction and Bayes updating. Require the count predictor to be invariant under every past permutation, the ordered predictor to exhibit at least one same-count difference at q=1/4, all three optimal predictions to agree at q=1/2 and the ordered and count rules to agree at q=0.

Separately evaluate recovery conditional on a sustained obstructed run followed by sustained clearance. Within each scenario hold forecasts fixed from the stationary model. Use the two post-clear anchors in the first two seconds, one second apart. The last four true bits at the two anchors are (1100,0000) for earlier clearance and (1110,1000) for later clearance as in the phase test. Marginalize the independent noise only. Do not inform the forecasts about the event or select the better phase. At q=0 this event has zero probability and must remain unscored. Include an always-clear four-bit control and a single spurious positive at the present instant on a clear surface. Report their false-positive probabilities separately.

An ordered benefit in mean probability loss requires a strict reduction against the count rule. A stronger joint benefit also requires no increase in misses or in either recovery rate. If the event cannot occur mark the joint comparison unresolved. Retain all failures and any identical decisions. Report exact rational values with no confidence intervals. These conditional toy probabilities do not estimate event prevalence or the performance of an actual driving system.
