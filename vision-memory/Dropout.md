# When can a replay still measure recovery after a dropped image?

An alarm at the first clear frame is easy to miss in an analysis that requires a complete history. A gap just before the wipe can remove the first clear frame from that analysis even though both the current camera observation and the independent glass label are intact.

The [design](DropoutPlan.md) uses the existing [synthetic signal](README.md). It varies one missing input at a time. The predictor never learns why that input is absent. The reference clock and glass state stay fixed. A [missing camera record](../vision-replay/Opportunities.md), an uncertain glass label and a missing reference timestamp require different treatment.

## Which rates can be defined?

The constructed signal has 14 half-second samples between 1.5 and 8 seconds inclusive. Compare each possible single deletion with the complete record. A strict history at second t needs observations from t−1.5 to t every half second. The fallback uses the current observation whenever older inputs are missing. Both require a current observation. The calculated observation sets matched the hand counts below.

| Rate | Required anchors in seconds | Single deletions preserving strict history | Single deletions preserving fallback |
|---|---|---:|---:|
| Missed obstruction | 3, 4, 5 | 6 of 14 | 11 of 14 |
| Alarms after clearance | 6, 7 | 8 of 14 | 12 of 14 |
| Alarms on either clear control | 3 through 8 | 0 of 14 | 8 of 14 |

At 6 seconds the four samples are 4.5, 5, 5.5 and 6. At 7 they are 5.5, 6, 6.5 and 7. Losing any of the six distinct times defeats the strict recovery comparison. The fallback blocks only if the camera observation at 6 or 7 is missing. A deletion at 5.5 seconds forces fallback at **both** clear anchors. The two rules then give the same alarms there because both use the current observation. Such agreement tells us nothing about how quickly the history estimate would have cleared.

The strict six-anchor control interval needs every sample. Every single deletion therefore leaves that rate undefined. Retain the individual anchor scores. A missing interval cannot establish zero false alarms. No probabilities of real dropped frames are implied by these counts.

## Separate substitution from prediction quality

Let H be the set of anchors with complete histories and C the set with a current observation. For each anchor in H write d for history Brier loss minus current-only Brier loss. On C outside H the fallback exactly replicates the current-only rule. Its mean difference over C must equal

    (number in H / number in C) × mean of d over H.

For the same deletion the two differences therefore have the same sign whenever both sets are nonempty. A smaller difference can follow entirely from replacing history with current-only predictions. Across **different** deletions, which anchors remain in H also changes. Keep the full-record reference, deletion positions and every unresolved endpoint visible.

## What changed when an image went missing?

The glass clears at 5.75 s. At the primary independent bit flip probability of 1/4, the complete history had lower mean Brier loss than the current observation alone (127/780 versus 3/16). It also missed fewer obstructed observations (5/32 versus 1/4). Yet on the first two clear anchors its false alarm rate was **13/32 versus 1/4**. The previous half-second observation alone gave a rate of 1/2.

All 14 single deletions still favored history on Brier loss for the surviving common anchors. Only eight allowed a strict recovery comparison. Every one of the eight retained the same excess false alarm rate of 5/32. Allowing fallback gave the following results. The intervals in the table cover half-second steps only.

| Missing observation in seconds | Number of deletions | Excess recovery alarms with fallback versus current | Explanation |
|---|---:|---:|---|
| 1.5 to 4, 6.5, 7.5 or 8 | 9 | +5/32 | History still contributes at 6 s |
| 4.5, 5 or 5.5 | 3 | 0 | The estimate at 6 s uses only current evidence |
| 6 or 7 | 2 | Unresolved | A required current observation is absent |

The 6 s anchor accounts for the entire excess. Its alarm probability rises from 1/4 to 9/16 with history. At 7 s both rules alarm with probability 1/4 even though their predictions can differ. For example, losing the 5 s input makes the two recovery rates equal while only the first of the two clear anchors uses fallback. Recording the source of each estimate distinguishes that case from losing the 5.5 s input.

On clear glass the complete history reduced false alarms by 3/32. With a single spurious positive input at 6 s on otherwise clear glass, the reduction was 11/96. Neither control has a clearance event. No single deletion preserved the strict six-anchor comparison. In the eight eligible fallback cases the respective reductions ranged from 1/16 to 5/64 and from 3/64 to 19/192.

## A reversal at lower noise

In the prespecified 1/8 sensitivity check, history won on the complete record by 23/4160 in mean Brier loss. Deleting **any one of ten samples** reversed the ranking for both comparisons. These deletions are at 1.5 through 4 s or 6.5 through 8 s. Each retained the first clear anchor in the strict comparison. Deleting a sample at 4.5, 5, 5.5 or 6 s removed that anchor and left history ahead. These are counts of designed cases. No sampling frequency for real gaps is assumed.

An additional calculation explains why. For an anchor let s be the fraction of the history weight on clean input bits that disagree with the current truth before noise. For weights (8, 12, 18, 27)/65 the sum of squared weights is 1261/4225. Subtracting the current-only loss p(1−p) from the squared bias plus variance of the weighted estimate gives

    d(s) = [p + (1−2p)s]² + (1261/4225 − 1)p(1−p).

At 3, 4, 5 and 8 s the fraction s is zero. At 6 and 7 s it is 38/65 and 8/65 respectively. At p = 1/8, the sum of all six differences is −69/2080. Removing just one steady anchor subtracts −1271/20800 from that sum and leaves +581/20800. For instance, a gap at 1.5 s removes the 3 s history. The mean difference on the five surviving histories is then +581/104000. No retained prediction changed.

The other reversals were confined to noise-free cases. A gap at 4.5 or 5 s reversed the event loss ranking of history against the previous observation. Those gaps also reversed history versus current on the spurious-input control, including the fallback comparison. At flip probability 1/2, current and previous always report 1/2 and count as positive. The history loss exceeded current by 97/1300 on every strict comparison across all three scenarios.

## Reproduction

The [implementation](dropout.py) computes exact expectations over the sixteen possible input flip masks per anchor. The [independent calculation](dropout_oracle.py) uses the mean and variance of an affine score and accumulates its discrete distribution for alarm probabilities. All 180 combinations of three signals, four noise levels and fifteen observation schedules agreed. The [checks](test_dropout.py) recovered the twelve complete history rows of the original [table](MemoryTable.md), varied unseen bits and compared the required observation sets.

Run `python3 -IB test_dropout.py` in this directory. For the full report run `python3 -IB dropout.py`. Each JSON line corresponds to one scenario and noise level. Gap positions are half-second ticks. A null gap denotes the complete record. Anchor keys are seconds, point pairs are expected loss and alarm probability, and a null score indicates insufficient support. Differences are first method minus second, with positive values indicating higher loss or error rate. No drive, openpilot model or safety conclusion is represented.
